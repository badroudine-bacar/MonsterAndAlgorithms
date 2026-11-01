package dev.nighttales.maa.antcolony.algorithm;

import java.util.Random;

/**
 * Moteur d'évolution génétique de la colonie.
 *
 * <p>Implémente les opérateurs génétiques classiques (Holland, 1975) appliqués
 * au génotype des fourmis pour permettre l'adaptation darwinienne de la colonie
 * à son environnement.
 *
 * <h2>Opérateurs implémentés</h2>
 * <ul>
 *   <li><b>Sélection</b> : par tournoi (k=3) — plus robuste que la roulette pour
 *       les populations petites</li>
 *   <li><b>Crossover</b> : BLX-α (Blend Crossover) — adapté aux génotypes réels</li>
 *   <li><b>Mutation</b> : bruit gaussien avec taux et amplitude configurables</li>
 * </ul>
 *
 * <h2>Références</h2>
 * <ul>
 *   <li>Holland, J. H. (1975). Adaptation in Natural and Artificial Systems.</li>
 *   <li>Deb, K. (2001). Multi-Objective Optimization Using Evolutionary Algorithms.</li>
 * </ul>
 */
public class GeneticEvolution {

    /** Taux de mutation par gène (probabilité qu'un gène soit muté). Typique : 0.05–0.2 */
    private final double mutationRate;

    /** Amplitude de la mutation gaussienne (écart-type). Typique : 0.1–0.3 */
    private final double mutationStrength;

    /** Paramètre α du BLX-α crossover (exploration autour des parents). Typique : 0.3 */
    private final double blxAlpha;

    private final Random random;

    // Bornes des gènes pour le clipping après mutation
    private static final double[] GENE_MIN = {0.5, 1.0, 0.1, 0.5, 1.0, 0.5, 0.3};
    private static final double[] GENE_MAX = {3.0, 6.0, 2.0, 3.0, 10.0, 2.0, 2.5};
    public static final int GENE_COUNT = 7;

    // ──────────────────────────────────────────────
    // Constructeur
    // ──────────────────────────────────────────────

    public GeneticEvolution(double mutationRate, double mutationStrength, double blxAlpha) {
        this.mutationRate = mutationRate;
        this.mutationStrength = mutationStrength;
        this.blxAlpha = blxAlpha;
        this.random = new Random();
    }

    /** Paramètres par défaut. */
    public GeneticEvolution() {
        this(0.1, 0.15, 0.3);
    }

    // ──────────────────────────────────────────────
    // Mutation
    // ──────────────────────────────────────────────

    /**
     * Applique une mutation gaussienne au génotype.
     *
     * <p>Pour chaque gène g_i, avec probabilité {@code mutationRate} :
     * <pre>g_i' = g_i + N(0, mutationStrength²)</pre>
     * suivi d'un clipping dans les bornes biologiquement réalistes.
     *
     * @param genotype tableau de gènes à muter (modifié en place)
     */
    public void mutate(double[] genotype) {
        for (int i = 0; i < genotype.length; i++) {
            if (random.nextDouble() < mutationRate) {
                genotype[i] += random.nextGaussian() * mutationStrength;
                // Clipping aux bornes
                genotype[i] = Math.max(GENE_MIN[i], Math.min(GENE_MAX[i], genotype[i]));
            }
        }
    }

    // ──────────────────────────────────────────────
    // Crossover
    // ──────────────────────────────────────────────

    /**
     * BLX-α crossover (Blend Crossover) entre deux parents.
     *
     * <p>Pour chaque gène, tire un enfant dans l'intervalle étendu :
     * <pre>
     *   d = |p1_i - p2_i|
     *   enfant_i ∈ [min(p1,p2) - α×d,  max(p1,p2) + α×d]
     * </pre>
     * BLX-α permet une exploration au-delà des valeurs parentales,
     * ce qui est crucial pour éviter la convergence prématurée.
     *
     * @param parent1 génotype du premier parent
     * @param parent2 génotype du second parent
     * @return génotype de l'enfant (nouveau tableau)
     */
    public double[] blxCrossover(double[] parent1, double[] parent2) {
        double[] child = new double[GENE_COUNT];

        for (int i = 0; i < GENE_COUNT; i++) {
            double lo = Math.min(parent1[i], parent2[i]);
            double hi = Math.max(parent1[i], parent2[i]);
            double d = hi - lo;

            // Intervalle étendu par blxAlpha
            double extLo = lo - blxAlpha * d;
            double extHi = hi + blxAlpha * d;

            child[i] = extLo + random.nextDouble() * (extHi - extLo);
            // Clipping
            child[i] = Math.max(GENE_MIN[i], Math.min(GENE_MAX[i], child[i]));
        }

        return child;
    }

    // ──────────────────────────────────────────────
    // Sélection par tournoi
    // ──────────────────────────────────────────────

    /**
     * Sélection par tournoi de taille k.
     *
     * <p>Sélectionne {@code k} individus aléatoirement dans la population,
     * retourne le meilleur (fitness la plus élevée). Répéter pour sélectionner
     * plusieurs parents.
     *
     * @param population tableau de génotypes candidats
     * @param fitnesses  fitness correspondante à chaque individu
     * @param k          taille du tournoi (recommandé : 3)
     * @return génotype du gagnant du tournoi
     */
    public double[] tournamentSelection(double[][] population, double[] fitnesses, int k) {
        int bestIdx = -1;
        double bestFitness = Double.NEGATIVE_INFINITY;

        for (int t = 0; t < k; t++) {
            int candidate = random.nextInt(population.length);
            if (fitnesses[candidate] > bestFitness) {
                bestFitness = fitnesses[candidate];
                bestIdx = candidate;
            }
        }

        return population[bestIdx].clone();
    }

    // ──────────────────────────────────────────────
    // Fitness
    // ──────────────────────────────────────────────

    /**
     * Calcule la fitness d'une fourmi basée sur ses contributions à la colonie.
     *
     * <p>La fitness est une combinaison pondérée de :
     * <ul>
     *   <li>Nourriture collectée (principal)</li>
     *   <li>Distance parcourue efficacement</li>
     *   <li>Survie (age / max_lifespan)</li>
     *   <li>Pénalité si mort prématurée</li>
     * </ul>
     *
     * @param foodCollected nourriture totale rapportée au nid
     * @param pathEfficiency ratio distance_optimale / distance_parcourue ∈ [0,1]
     * @param survivalRatio  age / lifespan ∈ [0,1]
     * @param diedEarly      vrai si la fourmi est morte avant 20% de sa durée de vie
     * @return score de fitness (plus élevé = meilleur)
     */
    public double computeFitness(double foodCollected, double pathEfficiency,
                                  double survivalRatio, boolean diedEarly) {
        double fitness = 0.6 * foodCollected
                       + 0.2 * pathEfficiency * 100.0
                       + 0.2 * survivalRatio * 100.0;

        if (diedEarly) fitness *= 0.5; // pénalité mortalité précoce

        return Math.max(0.0, fitness);
    }

    // ──────────────────────────────────────────────
    // Accesseurs
    // ──────────────────────────────────────────────

    public double getMutationRate() { return mutationRate; }
    public double getMutationStrength() { return mutationStrength; }
}
