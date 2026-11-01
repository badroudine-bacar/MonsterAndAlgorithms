package dev.nighttales.maa.antcolony;

/**
 * Point d'entrée principal du mod Ant Colony.
 *
 * <p>Ce plugin enregistre la colonie de fourmis dans l'écosystème Hytale.
 * Chaque fourmi est une entité ECS (Entity Component System via Flecs)
 * dont le comportement est dicté par l'algorithme ACO (Ant Colony Optimization)
 * enrichi d'un moteur génétique permettant la mutation et la sélection naturelle.
 *
 * <p>Architecture :
 * <pre>
 *   AntColonyPlugin (entrée)
 *     └── ColonyManager         (gestion du cycle de vie de la colonie)
 *           ├── AntBehaviorSystem  (tick ECS — décisions ACO)
 *           ├── PheromoneGrid      (carte des phéromones, évaporation)
 *           ├── CasteSystem        (reine, ouvrière, soldat, nourrice)
 *           └── GeneticEvolution   (mutation, crossover, sélection)
 * </pre>
 *
 * @see <a href="https://en.wikipedia.org/wiki/Ant_colony_optimization_algorithms">ACO — Wikipedia</a>
 * @see <a href="https://mitpress.mit.edu/9780262042192/">Dorigo & Stützle, MIT Press 2004</a>
 */
public class AntColonyPlugin {

    private ColonyManager colonyManager;

    /**
     * Appelé par Hytale lors du chargement du plugin.
     * Initialise et enregistre tous les systèmes ECS de la colonie.
     */
    public void onEnable() {
        System.out.println("[AntColony] 🐜 Plugin chargé — Initialisation de la colonie...");

        this.colonyManager = new ColonyManager();
        this.colonyManager.initialize();

        System.out.println("[AntColony] ✅ Colonie prête. Algorithme ACO actif.");
    }

    /**
     * Appelé par Hytale lors du déchargement du plugin.
     * Sauvegarde l'état génétique de la colonie pour persistance.
     */
    public void onDisable() {
        if (colonyManager != null) {
            colonyManager.saveColonyState();
            colonyManager.shutdown();
        }
        System.out.println("[AntColony] 🐜 Plugin déchargé. État génétique sauvegardé.");
    }
}
