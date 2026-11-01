# 🧬 Monster & Algorithms — Hytale Mod Collection

> *"Un écosystème vivant où chaque créature est gouvernée par un algorithme scientifique réel."*

[![Hytale](https://img.shields.io/badge/Hytale-Early%20Access%202026-blue)](https://hytale.game)
[![Java](https://img.shields.io/badge/Java-JDK%2025-orange)](https://openjdk.org/)
[![License](https://img.shields.io/badge/License-MIT-green)](LICENSE)

---

## 🎯 Vision

**Monster & Algorithms** est une collection de mods Hytale créant un écosystème fantastique vivant.
Chaque monstre ou animal est animé par un **algorithme bio-inspiré ou d'apprentissage automatique réel** :
Ant Colony Optimization, Particle Swarm, Q-Learning, Algorithmes Génétiques, Automates Cellulaires...

Inspiré du projet [EC-Bestiary](https://github.com/mikaelmello/ec-bestiary) — catalogue des algorithmes évolutionnaires.

> **Aucun asset généré par IA.** Tous les modèles 3D sont réalisés à la main via Blockbench.

---

## 🦎 Mods disponibles

| Module | Créature | Algorithme | Statut |
|--------|----------|------------|--------|
| `ant_colony` | 🐜 Colonie de Fourmis | ACO + Algorithmes Génétiques | 🚧 En cours |
| `wolf_pack` | 🐺 Meute de Loups | Q-Learning (RL) | 📋 Planifié |
| `fish_swarm` | 🐟 Banc de Poissons | PSO (Particle Swarm) | 📋 Planifié |
| `fungus_hive` | 🍄 Ruche Fongique | Automate Cellulaire | 📋 Planifié |
| `spider_web` | 🕷️ Araignées Tisserandes | Théorie des Graphes | 📋 Planifié |
| `neural_golem` | 🧠 Golem Neuronal | Réseau de Hopfield | 📋 Planifié |

---

## 🏗️ Architecture

```
MonsterAndAlgorithms/
├── core/           # Moteur partagé (ECS, génétique, écosystème)
├── mods/           # Un sous-projet Gradle par créature
│   ├── ant_colony/ # Premier mod — Fourmis ACO
│   ├── wolf_pack/
│   └── ...
├── proto/          # Prototypes Python (simulation avant intégration)
├── docs/           # Documentation scientifique & Bestiaire
└── tests/          # Tests unitaires
```

---

## 🚀 Setup Développement

### Prérequis
- JDK 25+
- IntelliJ IDEA (Community Edition)
- Blockbench + plugin Hytale officiel
- Python 3.11+ (pour les prototypes et auto_coder.py)

### Lancer le build
```bash
./gradlew build
```

### Prototype Python (simulation standalone)
```bash
cd proto/ant_simulation
pip install -r requirements.txt
python simulate_aco.py
```

---

## 📚 Références Scientifiques

- **Dorigo & Stützle** — *Ant Colony Optimization* (MIT Press, 2004)
- **Kennedy & Eberhart** — *Particle Swarm Optimization* (1995)
- **Sutton & Barto** — *Reinforcement Learning: An Introduction* (2018)
- **Holland** — *Adaptation in Natural and Artificial Systems* (1975)
- **Reynolds** — *Boids* — Flocking behavior (1987)

---

## 🧬 Note sur les Algorithmes

Ce projet est une **vitrine interactive d'Evolutionary Computation (EC)** :
chaque mod illustre concrètement un algorithme étudié en IA/ML dans un contexte vidéoludique.
Les comportements émergents des créatures ne sont pas scriptés — ils *émergent* des règles locales simples.

---

*NightTales Studio — 2026*
