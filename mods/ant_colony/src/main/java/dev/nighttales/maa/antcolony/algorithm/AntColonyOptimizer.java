package dev.nighttales.maa.antcolony.algorithm;

import java.util.Random;

/**
 * Implémentation de l'algorithme ACO (Ant Colony Optimization).
 *
 * <p>Basé sur le modèle AS (Ant System) de Dorigo (1992), enrichi des
 * variantes ACS (Ant Colony System) pour une convergence plus rapide.
 *
 * <h2>Principe</h2>
 * Chaque fourmi explore le monde en déposant des phéromones sur les chemins
 * qu'elle emprunte. La probabilité de choisir un chemin est proportionnelle
 * à l'intensité des phéromones (exploitation) et à la proximité de la nourriture
 * (exploration). Les phéromones s'évaporent à chaque tick.
 *
 * <h2>Formule de probabilité (Dorigo 1992)</h2>
 * <pre>
 *   P(i→j) = [τ(i,j)^α × η(i,j)^β] / Σ [τ(i,l)^α × η(i,l)^β]
 *
 *   τ(i,j) = intensité de phéromone sur l'arc (i,j)
 *   η(i,j) = visibilité = 1 / distance(i,j)
 *   α      = importance relative des phéromones (exploitation)
 *   β      = importance relative de la visibilité (exploration)
 * </pre>
 *
 * <h2>Mise à jour des phéromones</h2>
 * <pre>
 *   τ(i,j) ← (1 - ρ) × τ(i,j) + Σk Δτk(i,j)
 *
 *   ρ        = taux d'évaporation ∈ [0,1]
 *   Δτk(i,j) = Q / L_k  si la fourmi k a emprunté (i,j), sinon 0
 *   Q        = constante de qualité
 *   L_k      = longueur totale du chemin de la fourmi k
 * </pre>
 */
public class AntColonyOptimizer {

    // ──────────────────────────────────────────────
    // Paramètres ACO (ajustables via JSON config)
    // ──────────────────────────────────────────────

    /** Importance des phéromones (exploitation). Valeur typique : 1.0 */
    private final double alpha;

    /** Importance de la visibilité (exploration). Valeur typique : 2.0–5.0 */
    private final double beta;

    /** Taux d'évaporation des phéromones. Valeur typique : 0.1–0.5 */
    private final double evaporationRate;

    /** Constante de qualité pour le dépôt de phéromones. */
    private final double Q;

    /** Niveau initial de phéromone sur tous les arcs. */
    private final double initialPheromone;

    private final Random random;

    // ──────────────────────────────────────────────
    // État interne
    // ──────────────────────────────────────────────

    /**
     * Matrice des phéromones τ[i][j].
     * i = nœud source, j = nœud destination (cellule de la grille de jeu).
     */
    private double[][] pheromoneMatrix;

    private int gridSize;

    // ──────────────────────────────────────────────
    // Constructeur
    // ──────────────────────────────────────────────

    /**
     * Crée un optimiseur ACO avec les paramètres donnés.
     *
     * @param alpha           importance des phéromones
     * @param beta            importance de la visibilité
     * @param evaporationRate taux d'évaporation ρ ∈ [0,1]
     * @param Q               constante de qualité
     * @param gridSize        taille de la grille de jeu (nombre de nœuds)
     * @param initialPheromone niveau initial de phéromone
     */
    public AntColonyOptimizer(double alpha, double beta, double evaporationRate,
                               double Q, int gridSize, double initialPheromone) {
        this.alpha = alpha;
        this.beta = beta;
        this.evaporationRate = evaporationRate;
        this.Q = Q;
        this.gridSize = gridSize;
        this.initialPheromone = initialPheromone;
        this.random = new Random();

        initializePheromoneMatrix();
    }

    /** Paramètres par défaut issus de la littérature (Dorigo & Stützle 2004). */
    public AntColonyOptimizer(int gridSize) {
        this(1.0, 3.0, 0.2, 100.0, gridSize, 0.1);
    }

    // ──────────────────────────────────────────────
    // Initialisation
    // ──────────────────────────────────────────────

    private void initializePheromoneMatrix() {
        this.pheromoneMatrix = new double[gridSize][gridSize];
        for (int i = 0; i < gridSize; i++) {
            for (int j = 0; j < gridSize; j++) {
                pheromoneMatrix[i][j] = initialPheromone;
            }
        }
    }

    // ──────────────────────────────────────────────
    // Algorithme principal
    // ──────────────────────────────────────────────

    /**
     * Calcule la probabilité qu'une fourmi choisisse le nœud {@code j}
     * depuis le nœud {@code current}, en tenant compte de la visibilité
     * (inverse de la distance) et des phéromones.
     *
     * @param current   nœud actuel de la fourmi
     * @param j         nœud candidat
     * @param candidates tableau de tous les nœuds candidats accessibles
     * @param distances  matrice des distances entre nœuds
     * @return probabilité ∈ [0,1] de choisir j
     */
    public double computeTransitionProbability(int current, int j,
                                                int[] candidates, double[][] distances) {
        double numerator = computeDesirability(current, j, distances);
        double denominator = 0.0;

        for (int candidate : candidates) {
            denominator += computeDesirability(current, candidate, distances);
        }

        return denominator == 0.0 ? 0.0 : numerator / denominator;
    }

    /**
     * Désirabilité d'un arc : τ(i,j)^α × η(i,j)^β
     * où η(i,j) = 1 / distance(i,j)
     */
    private double computeDesirability(int i, int j, double[][] distances) {
        double tau = pheromoneMatrix[i][j];
        double eta = distances[i][j] > 0 ? 1.0 / distances[i][j] : 0.0;
        return Math.pow(tau, alpha) * Math.pow(eta, beta);
    }

    /**
     * Sélectionne le prochain nœud par roulette biaisée (roulette-wheel selection).
     * Intègre les probabilités de transition pour tous les candidats.
     *
     * @param current    nœud actuel
     * @param candidates nœuds accessibles
     * @param distances  matrice des distances
     * @return index du nœud choisi, ou -1 si aucun candidat
     */
    public int selectNextNode(int current, int[] candidates, double[][] distances) {
        if (candidates.length == 0) return -1;

        double[] probs = new double[candidates.length];
        double total = 0.0;

        for (int k = 0; k < candidates.length; k++) {
            probs[k] = computeTransitionProbability(current, candidates[k], candidates, distances);
            total += probs[k];
        }

        // Roulette biaisée
        double r = random.nextDouble() * total;
        double cumulative = 0.0;
        for (int k = 0; k < candidates.length; k++) {
            cumulative += probs[k];
            if (r <= cumulative) return candidates[k];
        }

        return candidates[candidates.length - 1]; // fallback
    }

    // ──────────────────────────────────────────────
    // Mise à jour des phéromones
    // ──────────────────────────────────────────────

    /**
     * Étape d'évaporation globale : τ(i,j) ← (1 - ρ) × τ(i,j)
     * Appliqué à chaque tick sur toute la matrice.
     */
    public void evaporatePheromones() {
        for (int i = 0; i < gridSize; i++) {
            for (int j = 0; j < gridSize; j++) {
                pheromoneMatrix[i][j] *= (1.0 - evaporationRate);
                // Évite les valeurs négatives dues à l'arithmétique flottante
                if (pheromoneMatrix[i][j] < 1e-10) {
                    pheromoneMatrix[i][j] = 1e-10;
                }
            }
        }
    }

    /**
     * Dépôt de phéromone par une fourmi sur son chemin complet.
     * Δτ(i,j) = Q / L  pour chaque arc (i,j) du chemin
     *
     * @param path     séquence de nœuds empruntés par la fourmi
     * @param pathLength longueur totale L du chemin
     */
    public void depositPheromones(int[] path, double pathLength) {
        if (pathLength <= 0) return;
        double deposit = Q / pathLength;

        for (int k = 0; k < path.length - 1; k++) {
            int i = path[k];
            int j = path[k + 1];
            pheromoneMatrix[i][j] += deposit;
            pheromoneMatrix[j][i] += deposit; // symétrique pour chemin non-orienté
        }
    }

    // ──────────────────────────────────────────────
    // Accesseurs
    // ──────────────────────────────────────────────

    public double getPheromone(int i, int j) {
        return pheromoneMatrix[i][j];
    }

    public double[][] getPheromoneMatrix() {
        return pheromoneMatrix;
    }

    public double getAlpha() { return alpha; }
    public double getBeta() { return beta; }
    public double getEvaporationRate() { return evaporationRate; }
}
