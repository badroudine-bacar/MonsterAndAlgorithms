# 🧬 Monster & Algorithms

<div align="center">

**A Living Bio-Inspired & Evolutionary AI Ecosystem for Hytale**

[![Hytale](https://img.shields.io/badge/Hytale-Early%20Access%20v0.7.5-3b82f6?style=for-the-badge&logo=gamepad)](https://hytale.game)
[![Java](https://img.shields.io/badge/Java-21%20LTS%20(Temurin)-ed8b00?style=for-the-badge&logo=openjdk&logoColor=white)](https://openjdk.org/)
[![Gradle](https://img.shields.io/badge/Gradle-8.10%20Multi--Project-02303a?style=for-the-badge&logo=gradle)](https://gradle.org/)
[![Architecture](https://img.shields.io/badge/Architecture-Flecs%20ECS-059669?style=for-the-badge)](https://flecs.dev/)
[![Python](https://img.shields.io/badge/Python-3.11%2B%20(Prototypes%20%26%20RAG)-3776ab?style=for-the-badge&logo=python&logoColor=white)](https://python.org/)
[![License](https://img.shields.io/badge/License-MIT-blue.svg?style=for-the-badge)](LICENSE)

*Inspired by academic research in Swarm Intelligence, Evolutionary Computation (EC), and Multi-Agent Reinforcement Learning.*

</div>

---

## 📌 Table of Contents

- [Vision & Philosophy](#-vision--philosophy)
- [Algorithmic Bestiary](#-algorithmic-bestiary)
- [System Architecture](#-system-architecture)
- [Flagship Implementation: `ant_colony`](#-flagship-implementation-ant_colony)
- [AI Tooling & RAG Pipeline (`auto_coder.py`)](#-ai-tooling--rag-pipeline)
- [Artistic Integrity & Craftsmanship](#-artistic-integrity--craftsmanship)
- [Getting Started](#-getting-started)
- [Academic References](#-academic-references)
- [Repository & GitHub Setup](#-repository--github-setup)

---

## 🎯 Vision & Philosophy

In traditional video game design, NPC behaviors rely on rigid, hardcoded **Finite State Machines (FSMs)** or scripted behavior trees. These systems often feel predictable, artificial, and brittle when interacting with complex open worlds.

**Monster & Algorithms** replaces scripted game AI with **real-world bio-inspired algorithms, collective intelligence, and evolutionary metaheuristics**. 

### Core Pillars:
1. **Emergence over Scripting**: Complex group behaviors (foraging routes, collective defense, hunting formations) arise organically from simple, localized agent interactions.
2. **Stigmergy & Decentralized Coordination**: Entities modify and sense their environment (e.g., pheromone evaporation/diffusion) to communicate asynchronously without a centralized supervisor.
3. **Genetic Adaptability**: In-game populations undergo crossover, mutation, and natural selection, producing phenotypes adapted to player actions and environmental pressures.
4. **Interactive Science Sandbox**: Bridging cutting-edge AI research with the next-generation voxel engine of **Hytale**.

---

## 🦎 Algorithmic Bestiary

| Module | Creature / Entity | Scientific Domain | Governing Algorithm | Mathematical Formulation / Core Dynamics | Status |
| :--- | :--- | :--- | :--- | :--- | :---: |
| [`mods/ant_colony`](file:///c:/Users/badro/Documents/NightTales/MonsterAndAlgorithms/mods/ant_colony) | 🐜 **Colonie de Fourmis** | Swarm Intelligence | **Ant Colony Optimization (ACO)** + Genetic Algorithm | $$P(i \to j) = \frac{[\tau_{ij}]^\alpha \cdot [\eta_{ij}]^\beta}{\sum_{k} [\tau_{ik}]^\alpha \cdot [\eta_{ik}]^\beta}$$ | 🟢 **Alpha v0.1** |
| [`mods/wolf_pack`](file:///c:/Users/badro/Documents/NightTales/MonsterAndAlgorithms/mods/wolf_pack) | 🐺 **Meute de Loups** | Multi-Agent RL | **Cooperative Q-Learning** (Target Flanking) | $$Q(s, a) \leftarrow Q(s, a) + \alpha [r + \gamma \max_{a'} Q(s', a') - Q(s, a)]$$ | 📋 Planifié |
| [`mods/fish_swarm`](file:///c:/Users/badro/Documents/NightTales/MonsterAndAlgorithms/mods/fish_swarm) | 🐟 **Banc de Poissons** | Metaheuristics | **Particle Swarm (PSO)** & Reynolds Boids | $$v_i^{t+1} = w v_i^t + c_1 r_1 (p_i - x_i^t) + c_2 r_2 (g - x_i^t)$$ | 📋 Planifié |
| [`mods/fungus_hive`](file:///c:/Users/badro/Documents/NightTales/MonsterAndAlgorithms/mods/fungus_hive) | 🍄 **Ruche Fongique** | Complex Systems | **Cellular Automata** (Mycelial Diffusion) | $$S_{t+1}(x, y) = f(S_t(x, y), \mathcal{N}(x, y))$$ | 📋 Planifié |
| `spider_web` | 🕷️ **Araignées Tisserandes** | Graph Theory | **Minimum Spanning Tree (MST)** & Tension Optimization | $$\min \sum_{(u, v) \in T} w(u, v)$$ | 📋 Planifié |
| `neural_golem` | 🧠 **Golem Neuronal** | Associative Memory | **Hopfield Attractor Networks** | $$s_i(t+1) = \text{sgn}\left(\sum_j w_{ij} s_j(t) - \theta_i\right)$$ | 📋 Planifié |

---

## 🏗️ System Architecture

The project is structured as a **multi-project Gradle monorepo** coupling high-performance Java 21 engine systems with rapid Python mathematical prototyping and procedural voxel generation tools.

```
MonsterAndAlgorithms/
├── core/                        # Shared cross-mod engine runtime & ECS wrappers
├── mods/                        # Independent Gradle subprojects (Hytale mods)
│   ├── ant_colony/              # Flagship mod: Ant Colony Optimization
│   │   ├── Common/              # Blockbench assets (models, textures, animations)
│   │   ├── Server/              # ECS entity definitions, roles, prefabs, drops
│   │   └── src/main/java/       # Java 21 logic, ACO matrices, genetic evolution
│   ├── wolf_pack/               # Q-Learning wolf pack coordination
│   ├── fish_swarm/              # PSO & boids aquatic simulation
│   └── fungus_hive/             # Cellular automata mycelium propagation
├── proto/                       # Standalone Python simulation & validation sandboxes
│   └── ant_simulation/          # Mathematical ACO & pheromone convergence simulator
├── tools/                       # Procedural builders & voxelization scripts
│   └── generate_anthill_prefab.py # Voxel generator for underground nests (.prefab.json)
├── auto_coder.py                # In-house Few-Shot RAG pipeline for ECS code generation
├── build.gradle                 # Multi-project Gradle root build script
└── settings.gradle              # Gradle subproject registry
```

### Engineering Pipeline:
```mermaid
flowchart LR
    A["Python Sandbox<br/>(proto/simulate_aco.py)"] -->|1. Validate Math & Convergence| B["Procedural Tooling<br/>(tools/generate_anthill_prefab.py)"]
    B -->|2. Generate Prefabs & Schemas| C["Java 21 ECS Plugin<br/>(mods/ant_colony/...)"]
    C -->|3. Compile Jar & Manifest| D["Hytale Engine Runtime<br/>(Flecs ECS / UserData)"]
    E["RAG Engine<br/>(auto_coder.py)"] -.->|Code Synthesis & Scaffolding| C
```

---

## 🐜 Flagship Implementation: `ant_colony`

The `ant_colony` module showcases real-time emergence inside Hytale:
- **Pheromone Stigmergy**: Dynamic evaporative trail matrix ($\tau_{ij}(t+1) = (1-\rho)\tau_{ij}(t) + \sum \Delta \tau_{ij}$).
- **Autonomous Castes**:
  - `Worker` (`Ant_Worker`): Forages resources, evaluates distance heuristics ($\eta = 1/d$), transports items back to nest.
  - `Soldier` (`Ant_Soldier`): Patrols high-threat perimeter nodes, coordinates nest defense.
  - `Queen` (`Ant_Queen`): Core entity managing reproductive rates and genetic crossover.
- **Genetic Evolution (`GeneticEvolution.java`)**: Chromosome encoding speeds, sensory radii, and pheromone sensitivity with roulette-wheel selection and Gaussian mutation.
- **Procedural Nest Generation**: Dynamic subterranean chamber network generated via 3D cellular voxels.

---

## 🤖 AI Tooling & RAG Pipeline

This repository includes [`auto_coder.py`](file:///c:/Users/badro/Documents/NightTales/MonsterAndAlgorithms/auto_coder.py), an in-house Retrieval-Augmented Generation (RAG) assistant designed for Hytale mod development:
- **Few-Shot Prompting**: Embedded few-shot examples ensuring newly generated Java code respects Flecs ECS conventions, strict Javadoc formulas, and deterministic `tick()` loops.
- **Local Model Agnostic**: Supports Ollama (e.g., Qwen 2.5 Coder, DeepSeek-Coder, Llama 3) or OpenAI-compatible APIs.
- **Continuous Knowledge Update**: Every newly standardized mechanic is proactively ingested into the Few-Shot context.

---

## 🎨 Artistic Integrity & Craftsmanship

> **Strict Human-Crafted Policy:**
> **Zero synthetic or generative AI 3D assets.** 
> All 3D voxel models (`.bbmodel`, `.blockymodel`), custom textures, and keyframe animations (`.blockyanim`) are designed and rigged **entirely by hand** using [Blockbench](https://www.blockbench.net/) and the official Hytale Model plugin.

---

## 🚀 Getting Started

### Prerequisites
- **Java**: [OpenJDK 21 LTS (Temurin)](https://adoptium.net/) or higher.
- **Build System**: Gradle 8.10+ (or use included `./gradlew`).
- **Python**: 3.11+ (for mathematical prototypes and tooling).
- **Hytale**: Official Early Access client & server SDK.

### Build the Mods
Clone the repository and build all modules:
```bash
git clone https://github.com/Badrouuu/MonsterAndAlgorithms.git
cd MonsterAndAlgorithms
./gradlew build
```
Compiled JARs with their respective `manifest.json` will be located under `mods/<module_name>/build/libs/`.

### Run Standalone Python Simulation
Before compiling in-game, you can simulate and benchmark algorithmic convergence:
```bash
cd proto/ant_simulation
pip install -r requirements.txt
python simulate_aco.py
```

### Deploy to Hytale
Deploy the compiled mod JAR and asset directory to your local Hytale installation:
```powershell
Copy-Item "mods/ant_colony/build/libs/ant_colony-0.1.0-alpha.jar" "$env:APPDATA/Roaming/Hytale/UserData/Mods/"
```

---

## 📚 Academic References

1. **Dorigo, M., & Stützle, T. (2004)**. *Ant Colony Optimization*. MIT Press.
2. **Kennedy, J., & Eberhart, R. (1995)**. *Particle Swarm Optimization*. IEEE International Conference on Neural Networks.
3. **Sutton, R. S., & Barto, A. G. (2018)**. *Reinforcement Learning: An Introduction*. MIT Press.
4. **Holland, J. H. (1975)**. *Adaptation in Natural and Artificial Systems*. University of Michigan Press.
5. **Reynolds, C. W. (1987)**. *Flocks, Herds, and Schools: A Distributed Behavioral Model*. ACM SIGGRAPH Computer Graphics.
6. **Hopfield, J. J. (1982)**. *Neural networks and physical systems with emergent collective computational abilities*. PNAS.

---

## 🌐 Repository & GitHub Setup

For GitHub repository configuration, the following metadata is recommended:

- **Repository Name**: `MonsterAndAlgorithms`
- **Short Description (Tagline)**:
  > *Living Hytale ecosystem driven by real-world bio-inspired AI, swarm intelligence, and evolutionary algorithms (Java 21, Flecs ECS, ACO, PSO, RL).*
- **Topics / Tags**:
  `hytale`, `hytale-mods`, `artificial-intelligence`, `evolutionary-computation`, `swarm-intelligence`, `ant-colony-optimization`, `reinforcement-learning`, `particle-swarm-optimization`, `flecs-ecs`, `java-21`, `game-ai`, `stigmergy`

---

<div align="center">
  <sub>Developed with passion by <b>NightTales Studio</b> & <b>Badrouuu</b> — 2026</sub>
</div>
