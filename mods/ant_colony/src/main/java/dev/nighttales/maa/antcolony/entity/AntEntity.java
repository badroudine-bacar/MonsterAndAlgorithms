package dev.nighttales.maa.antcolony.entity;

import java.util.UUID;
import java.util.Random;

/**
 * Composant ECS représentant une fourmi individuelle.
 *
 * <p>Dans l'architecture Flecs (ECS de Hytale), une {@code AntEntity} est
 * un ensemble de composants attachés à un identifiant d'entité. Ce fichier
 * modélise les données intrinsèques à chaque individu.
 *
 * <h2>Génotype</h2>
 * Le génotype encode les traits héréditaires de la fourmi, soumis à
 * mutation et crossover via {@link dev.nighttales.maa.antcolony.algorithm.GeneticEvolution}.
 *
 * <pre>
 *   Génotype = [alpha_sensitivity, beta_sensitivity, pheromone_deposit_rate,
 *               move_speed, attack_power, size, lifespan_modifier]
 * </pre>
 *
 * Ces gènes influencent directement les paramètres ACO et les stats de combat.
 */
public class AntEntity {

    // ──────────────────────────────────────────────
    // Identité
    // ──────────────────────────────────────────────

    /** Identifiant unique de la fourmi. */
    public final UUID id;

    /** Caste déterminée à la naissance ou via mutation de la reine. */
    public Caste caste;

    /** Identifiant de la colonie d'appartenance. */
    public final UUID colonyId;

    /** Génération (pour suivi de l'évolution). */
    public final int generation;

    // ──────────────────────────────────────────────
    // Génotype — Traits héréditaires
    // ──────────────────────────────────────────────

    /**
     * Sensibilité aux phéromones (correspond à α dans ACO).
     * Plus élevé = fourmi exploite les chemins connus.
     * Plage recommandée : [0.5, 3.0]
     */
    public double alphaSensitivity;

    /**
     * Sensibilité à la visibilité/distance (correspond à β dans ACO).
     * Plus élevé = fourmi explore activement des zones proches.
     * Plage recommandée : [1.0, 6.0]
     */
    public double betaSensitivity;

    /** Quantité de phéromone déposée par déplacement. Plage : [0.1, 2.0] */
    public double pheromoneDepositRate;

    /** Vitesse de déplacement en blocs/tick. Plage : [0.5, 3.0] */
    public double moveSpeed;

    /** Puissance d'attaque de base. Plage : [1.0, 10.0] */
    public double attackPower;

    /** Taille relative (affecte le modèle 3D scale et les stats). Plage : [0.5, 2.0] */
    public double size;

    /** Modificateur de durée de vie (1.0 = normal). Plage : [0.3, 2.5] */
    public double lifespanModifier;

    // ──────────────────────────────────────────────
    // État dynamique (phénotype en jeu)
    // ──────────────────────────────────────────────

    /** Points de vie actuels. */
    public double health;
    public double maxHealth;

    /** Position actuelle dans le monde (en coordonnées de grille). */
    public int gridX, gridY, gridZ;

    /** Chemin actuel suivi par l'ACO (séquence de nœuds). */
    public int[] currentPath;
    public int pathIndex;

    /** True si la fourmi transporte de la nourriture. */
    public boolean carryingFood;

    /** Quantité de nourriture transportée. */
    public double foodAmount;

    /** Énergie restante (faim). Diminue avec le temps, se recharge via nourriture. */
    public double energy;

    /** Age en ticks. */
    public long ageTicks;

    // ──────────────────────────────────────────────
    // Castes
    // ──────────────────────────────────────────────

    /**
     * Castes sociales de la colonie.
     * Chaque caste a un rôle différent dans l'algorithme ACO et le système de jeu.
     */
    public enum Caste {
        /**
         * Reine — Pond des œufs, module les paramètres de la colonie.
         * Ne se déplace pas (sauf migration). Vit très longtemps.
         */
        QUEEN,

        /**
         * Ouvrière — Fourragement classique ACO.
         * La majorité de la colonie. Applique l'ACO standard.
         */
        WORKER,

        /**
         * Soldat — Défense du périmètre, attaque des prédateurs et colonies ennemies.
         * alphaSensitivity plus bas (exploration réduite), attackPower élevé.
         */
        SOLDIER,

        /**
         * Nourrice — Soin des larves et distribution de nourriture.
         * Reste dans la nurserie. Vitesse élevée dans les galeries.
         */
        NURSE
    }

    // ──────────────────────────────────────────────
    // Constructeurs
    // ──────────────────────────────────────────────

    /**
     * Crée une fourmi avec un génotype aléatoire (génération 0).
     */
    public AntEntity(UUID colonyId, Caste caste) {
        this.id = UUID.randomUUID();
        this.colonyId = colonyId;
        this.caste = caste;
        this.generation = 0;
        initRandomGenotype(new Random());
        initPhenotype();
    }

    /**
     * Crée une fourmi issue d'un parent (reproduction asexuée ou croisement).
     */
    public AntEntity(UUID colonyId, Caste caste, double[] genotype, int generation) {
        this.id = UUID.randomUUID();
        this.colonyId = colonyId;
        this.caste = caste;
        this.generation = generation;
        applyGenotype(genotype);
        initPhenotype();
    }

    // ──────────────────────────────────────────────
    // Génotype
    // ──────────────────────────────────────────────

    private void initRandomGenotype(Random rng) {
        this.alphaSensitivity    = 0.5 + rng.nextDouble() * 2.5;  // [0.5, 3.0]
        this.betaSensitivity     = 1.0 + rng.nextDouble() * 5.0;  // [1.0, 6.0]
        this.pheromoneDepositRate = 0.1 + rng.nextDouble() * 1.9; // [0.1, 2.0]
        this.moveSpeed           = 0.5 + rng.nextDouble() * 2.5;  // [0.5, 3.0]
        this.attackPower         = 1.0 + rng.nextDouble() * 9.0;  // [1.0, 10.0]
        this.size                = 0.5 + rng.nextDouble() * 1.5;  // [0.5, 2.0]
        this.lifespanModifier    = 0.3 + rng.nextDouble() * 2.2;  // [0.3, 2.5]

        // Ajustement par caste
        applyCasteModifiers();
    }

    private void applyGenotype(double[] genes) {
        this.alphaSensitivity    = genes[0];
        this.betaSensitivity     = genes[1];
        this.pheromoneDepositRate = genes[2];
        this.moveSpeed           = genes[3];
        this.attackPower         = genes[4];
        this.size                = genes[5];
        this.lifespanModifier    = genes[6];
        applyCasteModifiers();
    }

    /** Modifie légèrement le génotype en fonction de la caste (biais naturel). */
    private void applyCasteModifiers() {
        switch (caste) {
            case QUEEN  -> { this.lifespanModifier *= 3.0; this.size *= 1.8; }
            case SOLDIER -> { this.attackPower *= 2.5; this.alphaSensitivity *= 0.7; }
            case NURSE   -> { this.moveSpeed *= 1.3; this.attackPower *= 0.3; }
            case WORKER  -> {} // génotype de base
        }
    }

    /** Exporte le génotype comme tableau de doubles (pour crossover/mutation). */
    public double[] toGenotypeArray() {
        return new double[]{
            alphaSensitivity, betaSensitivity, pheromoneDepositRate,
            moveSpeed, attackPower, size, lifespanModifier
        };
    }

    // ──────────────────────────────────────────────
    // État initial
    // ──────────────────────────────────────────────

    private void initPhenotype() {
        this.maxHealth = 10.0 * size;
        this.health = maxHealth;
        this.energy = 100.0;
        this.ageTicks = 0;
        this.carryingFood = false;
        this.foodAmount = 0.0;
        this.gridX = 0; this.gridY = 0; this.gridZ = 0;
    }

    // ──────────────────────────────────────────────
    // Utilitaires
    // ──────────────────────────────────────────────

    public boolean isAlive() {
        return health > 0 && energy > 0;
    }

    public long getMaxLifespanTicks() {
        // Durée de vie de base : 72000 ticks (environ 1h de jeu)
        return (long)(72000 * lifespanModifier);
    }

    @Override
    public String toString() {
        return String.format("AntEntity[id=%s, caste=%s, gen=%d, α=%.2f, β=%.2f, hp=%.1f/%.1f]",
            id.toString().substring(0, 8), caste, generation,
            alphaSensitivity, betaSensitivity, health, maxHealth);
    }
}
