package dev.nighttales.maa.antcolony;

import dev.nighttales.maa.antcolony.algorithm.AntColonyOptimizer;
import dev.nighttales.maa.antcolony.algorithm.GeneticEvolution;
import dev.nighttales.maa.antcolony.entity.AntEntity;

import java.util.*;
import java.util.concurrent.ConcurrentHashMap;
import java.util.logging.Logger;
import java.util.stream.Collectors;

/**
 * Gestionnaire central de la colonie de fourmis.
 *
 * <p>Orchestre tous les systèmes :
 * <ul>
 *   <li>Cycle de vie des entités (naissance → mort)</li>
 *   <li>Tick ECS : chaque fourmi reçoit une décision ACO à chaque appel</li>
 *   <li>Cycle génétique : toutes les GENERATION_TICKS ticks, la colonie évolue</li>
 *   <li>Gestion de la reine : ponte d'œufs à intervalle régulier</li>
 * </ul>
 *
 * <p>Pattern utilisé : <b>Singleton par colonie</b>. Une colonie = un UUID =
 * un ColonyManager. Plusieurs colonies peuvent coexister sur le même serveur.
 */
public class ColonyManager {

    private static final Logger LOG = Logger.getLogger(ColonyManager.class.getName());

    // ──────────────────────────────────────────────
    // Configuration de la colonie
    // ──────────────────────────────────────────────

    /** Identifiant unique de cette colonie. */
    public final UUID colonyId;

    /** Taille maximale de la colonie (toutes castes confondues). */
    public static final int MAX_COLONY_SIZE = 200;

    /** La reine pond un œuf toutes ces ticks (~30s à 20tps). */
    public static final long QUEEN_EGG_INTERVAL_TICKS = 600L;

    /** Tous ces ticks, on déclenche un cycle génétique (~1h de jeu à 20tps). */
    public static final long GENERATION_CYCLE_TICKS = 72_000L;

    /** Distribution des castes à la naissance (doit sommer à 1.0). */
    private static final Map<AntEntity.Caste, Double> CASTE_RATIO = Map.of(
        AntEntity.Caste.WORKER,  0.60,
        AntEntity.Caste.SOLDIER, 0.25,
        AntEntity.Caste.NURSE,   0.15
    );

    // ──────────────────────────────────────────────
    // État de la colonie
    // ──────────────────────────────────────────────

    /** Toutes les fourmis vivantes, indexées par leur UUID. */
    private final Map<UUID, AntEntity> ants = new ConcurrentHashMap<>();

    /** La reine — point névralgique de la colonie. */
    private AntEntity queen;

    /** Numéro de génération actuel (incrémenté à chaque cycle génétique). */
    private int currentGeneration = 0;

    /** Historique des fitness par génération (pour logs et CV). */
    private final List<Double> generationFitnessHistory = new ArrayList<>();

    /** Pool des génotypes "élites" conservés d'une génération à l'autre. */
    private final List<double[]> eliteGenotypes = new ArrayList<>();

    // ──────────────────────────────────────────────
    // Algorithmes
    // ──────────────────────────────────────────────

    private final AntColonyOptimizer acoOptimizer;
    private final GeneticEvolution geneticEngine;
    private final Random random = new Random();

    // ──────────────────────────────────────────────
    // Constructeur
    // ──────────────────────────────────────────────

    public ColonyManager() {
        this.colonyId = UUID.randomUUID();
        this.acoOptimizer = new AntColonyOptimizer(50); // grille 50×50
        this.geneticEngine = new GeneticEvolution();
        LOG.info(String.format("[ColonyManager] Colonie %s initialisée.", colonyId));
    }

    // ──────────────────────────────────────────────
    // Initialisation
    // ──────────────────────────────────────────────

    /**
     * Initialise la colonie : place la reine et spawn les premières fourmis.
     * Appelé une seule fois par {@link AntColonyPlugin#onEnable()}.
     */
    public void initialize() {
        // Créer la reine
        queen = new AntEntity(colonyId, AntEntity.Caste.QUEEN);
        queen.gridX = 25; queen.gridY = 64; queen.gridZ = 25; // centre du monde
        ants.put(queen.id, queen);
        LOG.info("[ColonyManager] 👑 Reine placée : " + queen);

        // Spawn de la population initiale (20 fourmis)
        spawnInitialPopulation(20);

        LOG.info(String.format("[ColonyManager] ✅ Colonie prête : %d fourmis, génération %d",
            ants.size(), currentGeneration));
    }

    private void spawnInitialPopulation(int count) {
        for (int i = 0; i < count; i++) {
            AntEntity.Caste caste = pickCasteByRatio();
            AntEntity ant = new AntEntity(colonyId, caste);
            // Spawn autour du nid (position de la reine ± 5 blocs)
            ant.gridX = queen.gridX + random.nextInt(11) - 5;
            ant.gridY = queen.gridY;
            ant.gridZ = queen.gridZ + random.nextInt(11) - 5;
            ants.put(ant.id, ant);
        }
        LOG.info(String.format("[ColonyManager] %d fourmis initiales spawnées.", count));
    }

    // ──────────────────────────────────────────────
    // Tick principal (appelé à chaque tick serveur Hytale)
    // ──────────────────────────────────────────────

    /**
     * Point d'entrée du système ECS. Appelé à chaque tick (20×/seconde).
     *
     * <p>Ordre d'exécution :
     * <ol>
     *   <li>Vieillir toutes les fourmis et retirer les mortes</li>
     *   <li>Ponte de la reine si intervalle atteint</li>
     *   <li>Évaporation des phéromones ACO</li>
     *   <li>Décision et déplacement de chaque fourmi</li>
     *   <li>Cycle génétique si intervalle atteint</li>
     * </ol>
     *
     * @param currentTick tick serveur courant (fourni par Hytale)
     */
    public void tick(long currentTick) {

        // 1. Vieillir et nettoyer les morts
        agingAndCleanup();

        // 2. Ponte de la reine
        if (currentTick % QUEEN_EGG_INTERVAL_TICKS == 0 && ants.size() < MAX_COLONY_SIZE) {
            layEgg();
        }

        // 3. Évaporation des phéromones (ACO)
        acoOptimizer.evaporatePheromones();

        // 4. Comportement de chaque fourmi
        for (AntEntity ant : ants.values()) {
            if (ant.caste != AntEntity.Caste.QUEEN) {
                tickAnt(ant);
            }
        }

        // 5. Cycle génétique
        if (currentTick % GENERATION_CYCLE_TICKS == 0 && currentTick > 0) {
            runGeneticCycle();
        }
    }

    // ──────────────────────────────────────────────
    // Comportement individuel d'une fourmi (ACO)
    // ──────────────────────────────────────────────

    /**
     * Calcule et applique la décision de déplacement d'une fourmi.
     *
     * <p>La fourmi utilise son génotype ({@code alpha}, {@code beta})
     * pour pondérer sa décision ACO :
     * <ul>
     *   <li>Si elle n'a pas de nourriture → exploration vers la nourriture</li>
     *   <li>Si elle a de la nourriture → retour au nid + dépôt phéromones</li>
     * </ul>
     */
    private void tickAnt(AntEntity ant) {
        // Diminuer l'énergie
        ant.energy -= 0.05;
        ant.ageTicks++;

        if (!ant.isAlive()) return;

        // Générer les voisins accessibles (ici simulé — en vrai : requête Hytale World)
        int[] neighbors = getAccessibleNeighbors(ant.gridX, ant.gridZ);

        if (neighbors.length == 0) return;

        // Construire la matrice de distances (simplifiée : distance euclidienne 2D)
        double[][] distances = buildDistanceMatrix(ant.gridX, ant.gridZ, neighbors);

        // Sélection ACO du prochain nœud
        int nextNodeIndex = acoOptimizer.selectNextNode(
            toGridIndex(ant.gridX, ant.gridZ), neighbors, distances
        );

        if (nextNodeIndex < 0) return;

        // Déplacer la fourmi
        int[] newPos = fromGridIndex(nextNodeIndex);
        ant.gridX = newPos[0];
        ant.gridZ = newPos[1];

        // Si la fourmi est sur de la nourriture → ramasser
        if (!ant.carryingFood && isFoodAt(ant.gridX, ant.gridZ)) {
            ant.carryingFood = true;
            ant.foodAmount = 1.0;
        }

        // Si la fourmi revient au nid avec nourriture → déposer phéromones
        if (ant.carryingFood && isNestAt(ant.gridX, ant.gridZ)) {
            ant.carryingFood = false;
            ant.foodAmount = 0.0;
            // Dépôt de phéromones sur le chemin (simplifié : nœud actuel)
            if (ant.currentPath != null && ant.currentPath.length > 0) {
                double pathLength = Math.max(1.0, ant.currentPath.length);
                acoOptimizer.depositPheromones(ant.currentPath, pathLength);
            }
        }
    }

    // ──────────────────────────────────────────────
    // Système génétique
    // ──────────────────────────────────────────────

    /**
     * Déclenche un cycle évolutionnaire sur la colonie.
     *
     * <p>Algorithme :
     * <ol>
     *   <li>Calcule la fitness de chaque fourmi vivante</li>
     *   <li>Conserve les 20% meilleurs (élites)</li>
     *   <li>Remplace les 30% moins bons par des enfants BLX-α des élites</li>
     *   <li>Applique une mutation à tous les non-élites</li>
     *   <li>Incrémente la génération</li>
     * </ol>
     */
    private void runGeneticCycle() {
        currentGeneration++;
        LOG.info(String.format("[Génétique] 🧬 Cycle génération %d — %d fourmis",
            currentGeneration, ants.size()));

        // Ne touche pas à la reine
        List<AntEntity> population = ants.values().stream()
            .filter(a -> a.caste != AntEntity.Caste.QUEEN)
            .sorted(Comparator.comparingDouble(this::computeAntFitness).reversed())
            .collect(Collectors.toList());

        if (population.size() < 4) return;

        int eliteCount = Math.max(2, population.size() / 5);   // 20% élites
        int cullCount  = population.size() / 3;                // 30% remplacés

        // Sauvegarder les génotypes élites
        eliteGenotypes.clear();
        for (int i = 0; i < eliteCount; i++) {
            eliteGenotypes.add(population.get(i).toGenotypeArray());
        }

        double avgFitness = population.stream()
            .mapToDouble(this::computeAntFitness).average().orElse(0);
        generationFitnessHistory.add(avgFitness);
        LOG.info(String.format("[Génétique] Fitness moyenne : %.2f", avgFitness));

        // Remplacer les moins bons
        List<AntEntity> toRemove = population.subList(population.size() - cullCount, population.size());
        for (AntEntity old : toRemove) {
            ants.remove(old.id);

            // Créer un enfant par crossover de deux élites aléatoires
            double[] parent1 = eliteGenotypes.get(random.nextInt(eliteGenotypes.size()));
            double[] parent2 = eliteGenotypes.get(random.nextInt(eliteGenotypes.size()));
            double[] childGenotype = geneticEngine.blxCrossover(parent1, parent2);
            geneticEngine.mutate(childGenotype);

            AntEntity child = new AntEntity(colonyId, pickCasteByRatio(), childGenotype, currentGeneration);
            child.gridX = queen.gridX + random.nextInt(11) - 5;
            child.gridY = queen.gridY;
            child.gridZ = queen.gridZ + random.nextInt(11) - 5;
            ants.put(child.id, child);
        }

        LOG.info(String.format("[Génétique] ✅ Génération %d terminée. %d remplacés.",
            currentGeneration, cullCount));
    }

    /**
     * Calcule la fitness d'une fourmi (nourriture collectée × efficacité × survie).
     */
    private double computeAntFitness(AntEntity ant) {
        double survivalRatio = Math.min(1.0, (double) ant.ageTicks / ant.getMaxLifespanTicks());
        boolean diedEarly = ant.ageTicks < ant.getMaxLifespanTicks() * 0.2;
        return geneticEngine.computeFitness(ant.foodAmount, 0.8, survivalRatio, diedEarly);
    }

    // ──────────────────────────────────────────────
    // Vieillissement & ménage
    // ──────────────────────────────────────────────

    private void agingAndCleanup() {
        Iterator<Map.Entry<UUID, AntEntity>> it = ants.entrySet().iterator();
        while (it.hasNext()) {
            AntEntity ant = it.next().getValue();
            if (!ant.isAlive() || ant.ageTicks > ant.getMaxLifespanTicks()) {
                it.remove(); // mort naturelle
            }
        }
    }

    // ──────────────────────────────────────────────
    // Ponte de la reine
    // ──────────────────────────────────────────────

    private void layEgg() {
        AntEntity.Caste caste = pickCasteByRatio();
        double[] childGenotype;

        if (!eliteGenotypes.isEmpty()) {
            // Enfant issu des élites + mutation légère
            double[] parent = eliteGenotypes.get(random.nextInt(eliteGenotypes.size()));
            childGenotype = parent.clone();
            geneticEngine.mutate(childGenotype);
        } else {
            childGenotype = null; // génotype aléatoire (génération 0)
        }

        AntEntity newAnt = (childGenotype != null)
            ? new AntEntity(colonyId, caste, childGenotype, currentGeneration)
            : new AntEntity(colonyId, caste);

        newAnt.gridX = queen.gridX + random.nextInt(7) - 3;
        newAnt.gridY = queen.gridY;
        newAnt.gridZ = queen.gridZ + random.nextInt(7) - 3;
        ants.put(newAnt.id, newAnt);
    }

    // ──────────────────────────────────────────────
    // Persistance
    // ──────────────────────────────────────────────

    /**
     * Sauvegarde l'état génétique de la colonie (appelé à onDisable).
     * TODO: sérialiser vers JSON dans le dossier data/ du serveur Hytale.
     */
    public void saveColonyState() {
        LOG.info(String.format("[ColonyManager] 💾 Sauvegarde — %d fourmis, génération %d, fitness history: %s",
            ants.size(), currentGeneration, generationFitnessHistory));
    }

    public void shutdown() {
        ants.clear();
        LOG.info("[ColonyManager] 🛑 Colonie arrêtée.");
    }

    // ──────────────────────────────────────────────
    // Helpers (à connecter à l'API Hytale World)
    // ──────────────────────────────────────────────

    private AntEntity.Caste pickCasteByRatio() {
        double r = random.nextDouble();
        double cumul = 0.0;
        for (Map.Entry<AntEntity.Caste, Double> entry : CASTE_RATIO.entrySet()) {
            cumul += entry.getValue();
            if (r <= cumul) return entry.getKey();
        }
        return AntEntity.Caste.WORKER;
    }

    /** Retourne les indices de grille des 8 voisins accessibles. */
    private int[] getAccessibleNeighbors(int x, int z) {
        List<Integer> result = new ArrayList<>();
        for (int dx = -1; dx <= 1; dx++) {
            for (int dz = -1; dz <= 1; dz++) {
                if (dx == 0 && dz == 0) continue;
                int nx = x + dx, nz = z + dz;
                if (nx >= 0 && nx < 50 && nz >= 0 && nz < 50) {
                    result.add(toGridIndex(nx, nz));
                }
            }
        }
        return result.stream().mapToInt(i -> i).toArray();
    }

    private double[][] buildDistanceMatrix(int x, int z, int[] neighbors) {
        double[][] dist = new double[50 * 50][50 * 50];
        for (int n : neighbors) {
            int[] pos = fromGridIndex(n);
            double d = Math.sqrt(Math.pow(x - pos[0], 2) + Math.pow(z - pos[1], 2));
            dist[toGridIndex(x, z)][n] = Math.max(0.001, d);
        }
        return dist;
    }

    private int toGridIndex(int x, int z) { return x * 50 + z; }
    private int[] fromGridIndex(int idx)  { return new int[]{idx / 50, idx % 50}; }

    /** TODO: connecter à Hytale World API pour détecter les blocs nourriture. */
    private boolean isFoodAt(int x, int z) { return random.nextDouble() < 0.01; }

    /** TODO: connecter à la position réelle du nid dans le monde Hytale. */
    private boolean isNestAt(int x, int z) {
        return x == queen.gridX && z == queen.gridZ;
    }

    // ──────────────────────────────────────────────
    // Getters
    // ──────────────────────────────────────────────

    public int getAntCount()         { return ants.size(); }
    public int getCurrentGeneration(){ return currentGeneration; }
    public AntEntity getQueen()      { return queen; }
    public Map<UUID, AntEntity> getAnts() { return Collections.unmodifiableMap(ants); }
    public List<Double> getFitnessHistory() { return Collections.unmodifiableList(generationFitnessHistory); }
}
