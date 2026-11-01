"""
Prototype Python de l'algorithme ACO pour la colonie de fourmis.
Sert de bac à sable pour tester et visualiser avant intégration Java/Hytale.

Usage :
    pip install numpy matplotlib
    python simulate_aco.py

Ce script simule une colonie de fourmis cherchant de la nourriture
sur une grille 2D, avec visualisation en temps réel des phéromones.
"""

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.colors as mcolors
from dataclasses import dataclass, field
from typing import List, Tuple
import random

# ──────────────────────────────────────────────
# Configuration
# ──────────────────────────────────────────────

GRID_SIZE = 30          # Taille de la grille NxN
NUM_ANTS = 40           # Nombre de fourmis
NUM_STEPS = 300         # Nombre de ticks simulés
ALPHA = 1.0             # Importance des phéromones
BETA = 3.0              # Importance de la visibilité
EVAPORATION_RATE = 0.2  # Taux d'évaporation ρ
Q = 100.0               # Constante de qualité
INITIAL_PHEROMONE = 0.1 # Phéromone initiale
FOOD_SOURCES = [        # Positions des sources de nourriture
    (5, 5), (25, 5), (15, 25), (5, 25), (25, 25)
]
NEST_POSITION = (15, 15) # Position du nid

# ──────────────────────────────────────────────
# Structures de données
# ──────────────────────────────────────────────

@dataclass
class Ant:
    """Représente une fourmi individuelle avec son génotype."""
    x: int
    y: int
    # Génotype (sensibilités issues d'une variation gaussienne autour des paramètres ACO)
    alpha: float = field(default_factory=lambda: max(0.3, np.random.normal(ALPHA, 0.3)))
    beta: float = field(default_factory=lambda: max(0.5, np.random.normal(BETA, 0.5)))
    deposit_rate: float = field(default_factory=lambda: max(0.1, np.random.normal(1.0, 0.2)))
    carrying_food: bool = False
    path: List[Tuple[int, int]] = field(default_factory=list)
    food_collected: float = 0.0

    def reset_to_nest(self):
        self.x, self.y = NEST_POSITION
        self.path = [(self.x, self.y)]
        self.carrying_food = False

# ──────────────────────────────────────────────
# ACO Grid
# ──────────────────────────────────────────────

class ACOSimulation:
    def __init__(self):
        # Matrice de phéromones τ[y][x]
        self.pheromone = np.full((GRID_SIZE, GRID_SIZE), INITIAL_PHEROMONE)
        # Grille de nourriture (1 = nourriture disponible)
        self.food_grid = np.zeros((GRID_SIZE, GRID_SIZE))
        for fx, fy in FOOD_SOURCES:
            self.food_grid[fy][fx] = 10.0  # quantité initiale
        # Initialisation des fourmis au nid
        self.ants = [Ant(x=NEST_POSITION[0], y=NEST_POSITION[1]) for _ in range(NUM_ANTS)]
        for ant in self.ants:
            ant.path = [(ant.x, ant.y)]
        self.tick = 0
        self.food_total = 0.0

    def get_neighbors(self, x: int, y: int) -> List[Tuple[int, int]]:
        """Retourne les 8 voisins valides (Moore neighborhood)."""
        neighbors = []
        for dx in [-1, 0, 1]:
            for dy in [-1, 0, 1]:
                if dx == 0 and dy == 0:
                    continue
                nx, ny = x + dx, y + dy
                if 0 <= nx < GRID_SIZE and 0 <= ny < GRID_SIZE:
                    neighbors.append((nx, ny))
        return neighbors

    def transition_probability(self, ant: Ant, neighbors: List[Tuple[int, int]]) -> np.ndarray:
        """
        Calcule P(i→j) pour chaque voisin j.
        P(i→j) = [τ(j)^α × η(j)^β] / Σ [τ(l)^α × η(l)^β]

        Si la fourmi cherche de la nourriture, η = attractivité vers food.
        Si elle rentre au nid, η = attractivité vers le nid.
        """
        probs = np.zeros(len(neighbors))
        target = NEST_POSITION if ant.carrying_food else None  # None = exploration

        for k, (nx, ny) in enumerate(neighbors):
            tau = self.pheromone[ny][nx] ** ant.alpha

            if ant.carrying_food:
                # En rentrant : visibilité = inverse distance au nid
                dist = max(1.0, abs(nx - NEST_POSITION[0]) + abs(ny - NEST_POSITION[1]))
                eta = (1.0 / dist) ** ant.beta
            else:
                # En cherchant : visibilité = phéromone + attractivité nourriture
                food_attract = self.food_grid[ny][nx] * 5.0  # bonus nourriture
                dist = max(1.0, abs(nx - ant.x) + abs(ny - ant.y))
                eta = ((1.0 / dist) + food_attract) ** ant.beta

            probs[k] = tau * eta

        total = probs.sum()
        return probs / total if total > 0 else np.ones(len(neighbors)) / len(neighbors)

    def step(self):
        """Un tick de simulation : chaque fourmi se déplace d'un pas."""
        for ant in self.ants:
            neighbors = self.get_neighbors(ant.x, ant.y)
            probs = self.transition_probability(ant, neighbors)

            # Sélection par roulette biaisée
            chosen_idx = np.random.choice(len(neighbors), p=probs)
            nx, ny = neighbors[chosen_idx]
            ant.x, ant.y = nx, ny
            ant.path.append((nx, ny))

            # Ramassage de nourriture
            if not ant.carrying_food and self.food_grid[ny][nx] > 0:
                ant.carrying_food = True
                self.food_grid[ny][nx] = max(0, self.food_grid[ny][nx] - 1.0)
                ant.food_collected += 1.0

            # Dépôt au nid
            if ant.carrying_food and (ant.x, ant.y) == NEST_POSITION:
                self.food_total += 1.0
                # Dépôt de phéromone sur tout le chemin
                path_len = max(1, len(ant.path))
                deposit = ant.deposit_rate * Q / path_len
                for px, py in ant.path:
                    self.pheromone[py][px] += deposit
                ant.reset_to_nest()

        # Évaporation globale : τ ← (1 - ρ) × τ
        self.pheromone *= (1.0 - EVAPORATION_RATE)
        self.pheromone = np.clip(self.pheromone, 1e-10, None)
        self.tick += 1

# ──────────────────────────────────────────────
# Visualisation
# ──────────────────────────────────────────────

def run_simulation():
    sim = ACOSimulation()
    fig, axes = plt.subplots(1, 2, figsize=(14, 6))
    fig.suptitle("🐜 Monster & Algorithms — ACO Ant Colony Simulation", fontsize=14)

    plt.ion()

    for step in range(NUM_STEPS):
        sim.step()

        if step % 10 == 0:
            for ax in axes:
                ax.clear()

            # Heatmap des phéromones
            axes[0].set_title(f"Phéromones (τ) — Tick {sim.tick}")
            im = axes[0].imshow(np.log1p(sim.pheromone), cmap='YlOrBr', origin='lower')
            # Nid
            axes[0].plot(NEST_POSITION[0], NEST_POSITION[1], 'bs', markersize=12, label='Nid')
            # Nourriture
            for fx, fy in FOOD_SOURCES:
                if sim.food_grid[fy][fx] > 0:
                    axes[0].plot(fx, fy, 'g^', markersize=10)
            # Fourmis
            for ant in sim.ants:
                color = 'red' if ant.carrying_food else 'black'
                axes[0].plot(ant.x, ant.y, '.', color=color, markersize=4)
            axes[0].legend(fontsize=8)

            # Stats
            axes[1].set_title("Nourriture collectée par tick")
            axes[1].bar(['Total food'], [sim.food_total], color='green')
            axes[1].set_ylim(0, NUM_ANTS * 3)
            axes[1].text(0, sim.food_total + 0.5, str(int(sim.food_total)),
                        ha='center', fontsize=14, fontweight='bold')

            plt.tight_layout()
            plt.pause(0.05)

    plt.ioff()
    print(f"\n✅ Simulation terminée — {NUM_STEPS} ticks")
    print(f"🍖 Nourriture totale collectée : {sim.food_total:.0f}")
    print(f"📊 Intensité max phéromone : {sim.pheromone.max():.4f}")
    plt.show()


if __name__ == "__main__":
    run_simulation()
