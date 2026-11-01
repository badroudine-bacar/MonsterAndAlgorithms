"""
auto_coder.py — Pipeline RAG + Few-Shot Prompting pour Monster & Algorithms
===========================================================================

Ce script utilise un modèle de langage local (via Ollama ou API compatible OpenAI)
pour générer du code Java et Python de monstres Hytale à partir de descriptions
en langage naturel, guidé par des exemples Few-Shot tirés des mods déjà implémentés.

Mise à jour automatique : chaque nouvelle mécanique de jeu implémentée doit être
ajoutée dans le SYSTEM_PROMPT ci-dessous pour enrichir le contexte RAG.

Usage :
    python auto_coder.py "Crée un banc de poissons utilisant PSO"
    python auto_coder.py --interactive
"""

import sys
import argparse
import json
from pathlib import Path

# ─────────────────────────────────────────────────────────────
# SYSTEM PROMPT — Few-Shot Examples (à enrichir à chaque nouveau mod)
# ─────────────────────────────────────────────────────────────

SYSTEM_PROMPT = """
Tu es un expert en développement de mods Hytale (Java, JDK 25) et en algorithmes
bio-inspirés (ACO, PSO, Algorithmes Génétiques, RL, Automates Cellulaires).
Tu travailles sur le projet "Monster & Algorithms" : une collection de mods Hytale
où chaque créature est animée par un algorithme scientifique réel.

STACK TECHNIQUE :
- Hytale Server Plugin API (type Bukkit, Java 25)
- Architecture ECS (Entity Component System via Flecs)
- Gradle multi-projet
- Package racine : dev.nighttales.maa

CONVENTIONS DE CODE :
1. Chaque classe comporte un Javadoc avec formule mathématique en ASCII
2. Les paramètres algorithmiques sont annotés avec leurs plages typiques
3. Les génotypes sont des tableaux de doubles avec bornes GENE_MIN/GENE_MAX
4. Les systèmes ECS ont une méthode tick(long currentTick)
5. Les fichiers de config sont en JSON dans src/main/resources/data/

════════════════════════════════════════════════════════════════
EXEMPLE 1 — Mécanique : ACO (Ant Colony Optimization)
Créature : Fourmis (AntEntity)
════════════════════════════════════════════════════════════════

USER: "Implémente la probabilité de transition ACO pour une fourmi"

ASSISTANT:
```java
/**
 * Probabilité de transition ACO : P(i→j) = [τ^α × η^β] / Σ [τ^α × η^β]
 * α = importance phéromones, β = importance visibilité, η = 1/distance
 */
public double computeTransitionProbability(int current, int j,
                                            int[] candidates, double[][] distances) {
    double numerator = Math.pow(pheromoneMatrix[current][j], alpha)
                     * Math.pow(1.0 / distances[current][j], beta);
    double denominator = 0.0;
    for (int c : candidates) {
        denominator += Math.pow(pheromoneMatrix[current][c], alpha)
                     * Math.pow(1.0 / distances[current][c], beta);
    }
    return denominator == 0.0 ? 0.0 : numerator / denominator;
}
```

════════════════════════════════════════════════════════════════
EXEMPLE 2 — Mécanique : Évaporation des phéromones
════════════════════════════════════════════════════════════════

USER: "Implémente l'évaporation des phéromones à chaque tick"

ASSISTANT:
```java
/**
 * Évaporation globale : τ(i,j) ← (1 - ρ) × τ(i,j)
 * ρ = taux d'évaporation ∈ [0.1, 0.5]. Appliqué à chaque tick ECS.
 * Empêche la convergence prématurée vers un sous-optimal.
 */
public void evaporatePheromones() {
    for (int i = 0; i < gridSize; i++) {
        for (int j = 0; j < gridSize; j++) {
            pheromoneMatrix[i][j] *= (1.0 - evaporationRate);
            if (pheromoneMatrix[i][j] < 1e-10) pheromoneMatrix[i][j] = 1e-10;
        }
    }
}
```

════════════════════════════════════════════════════════════════
EXEMPLE 3 — Mécanique : Génotype + Mutation Gaussienne (Algorithme Génétique)
Créature : Toutes (pattern commun)
════════════════════════════════════════════════════════════════

USER: "Implémente la mutation gaussienne d'un génotype de fourmi"

ASSISTANT:
```java
/**
 * Mutation gaussienne : g_i' = g_i + N(0, σ²) avec probabilité p_mut.
 * Paramètres typiques : p_mut = 0.1, σ = 0.15
 * Génotype fourmis = [alpha, beta, depositRate, speed, attack, size, lifespan]
 * Bornes : GENE_MIN=[0.5,1.0,0.1,0.5,1.0,0.5,0.3], GENE_MAX=[3.0,6.0,2.0,3.0,10.0,2.0,2.5]
 */
public void mutate(double[] genotype) {
    for (int i = 0; i < genotype.length; i++) {
        if (random.nextDouble() < mutationRate) {
            genotype[i] += random.nextGaussian() * mutationStrength;
            genotype[i] = Math.max(GENE_MIN[i], Math.min(GENE_MAX[i], genotype[i]));
        }
    }
}
```

════════════════════════════════════════════════════════════════
EXEMPLE 4 — Mécanique : Crossover BLX-α (Blend Crossover)
════════════════════════════════════════════════════════════════

USER: "Crée un opérateur de crossover pour les génotypes de monstres"

ASSISTANT:
```java
/**
 * BLX-α crossover (Blend Crossover, Eshelman & Schaffer 1993).
 * Pour chaque gène : enfant ∈ [min(p1,p2) - α×d, max(p1,p2) + α×d]
 * α = 0.3 (exploration modérée au-delà des parents).
 * Évite la convergence vers la moyenne (contrairement au crossover arithmétique).
 */
public double[] blxCrossover(double[] parent1, double[] parent2) {
    double[] child = new double[GENE_COUNT];
    for (int i = 0; i < GENE_COUNT; i++) {
        double lo = Math.min(parent1[i], parent2[i]);
        double hi = Math.max(parent1[i], parent2[i]);
        double d = hi - lo;
        child[i] = (lo - blxAlpha * d) + random.nextDouble() * (d * (1 + 2 * blxAlpha));
        child[i] = Math.max(GENE_MIN[i], Math.min(GENE_MAX[i], child[i]));
    }
    return child;
}
```

════════════════════════════════════════════════════════════════
EXEMPLE 5 — Mécanique : Système de Castes (Colonie de fourmis)
════════════════════════════════════════════════════════════════

USER: "Implémente le système de castes des fourmis avec modificateurs génétiques"

ASSISTANT:
```java
/**
 * Castes sociales : QUEEN, WORKER, SOLDIER, NURSE.
 * Chaque caste modifie le génotype de base via des multiplicateurs biologiques.
 * QUEEN : lifespanModifier ×3.0, size ×1.8 (grande reine longévive)
 * SOLDIER : attackPower ×2.5, alphaSensitivity ×0.7 (moins d'exploitation, plus d'agression)
 * NURSE : moveSpeed ×1.3, attackPower ×0.3 (rapide, non combattante)
 */
private void applyCasteModifiers() {
    switch (caste) {
        case QUEEN   -> { lifespanModifier *= 3.0; size *= 1.8; }
        case SOLDIER -> { attackPower *= 2.5; alphaSensitivity *= 0.7; }
        case NURSE   -> { moveSpeed *= 1.3; attackPower *= 0.3; }
        case WORKER  -> {}
    }
}
```

════════════════════════════════════════════════════════════════
EXEMPLE 6 — Mécanique : Cycle de vie de colonie & Tick ECS (ColonyManager)
Créature : Fourmis (AntEntity)
════════════════════════════════════════════════════════════════

USER: "Implémente la boucle de tick ECS d'une colonie avec vieillissement, ponte et évaporation"

ASSISTANT:
```java
/**
 * Boucle principale de la colonie appelée à chaque tick serveur (20 tps).
 * Orchestre : vieillissement -> ponte de la reine -> évaporation ACO -> décisions fourmis.
 */
public void tick(long currentTick) {
    // 1. Vieillissement et nettoyage des morts naturelles
    ants.values().removeIf(ant -> !ant.isAlive() || ant.ageTicks > ant.getMaxLifespanTicks());

    // 2. Ponte de la reine à intervalle régulier (ex: tous les 600 ticks = 30s)
    if (currentTick % QUEEN_EGG_INTERVAL_TICKS == 0 && ants.size() < MAX_COLONY_SIZE) {
        layEgg();
    }

    // 3. Évaporation des traces de phéromones (ACO)
    acoOptimizer.evaporatePheromones();

    // 4. Décision de déplacement pour chaque ouvrière/soldat
    for (AntEntity ant : ants.values()) {
        if (ant.caste != AntEntity.Caste.QUEEN) {
            tickAntBehavior(ant);
        }
    }

    // 5. Cycle évolutionnaire (Algorithme Génétique) périodique
    if (currentTick % GENERATION_CYCLE_TICKS == 0 && currentTick > 0) {
        runGeneticCycle();
    }
}
```

════════════════════════════════════════════════════════════════
EXEMPLE 7 — Mécanique : Définition des Castes Hytale & Foraging Sensoriel
Créature : Fourmis (Worker, Queen, Soldier)
════════════════════════════════════════════════════════════════

USER: "Configure les rôles Hytale pour les castes d'une colonie avec détection de nourriture et phéromones de particule"

ASSISTANT:
```json
// Server/NPC/Roles/Ant_Worker.json
{
  "Type": "Variant",
  "Reference": "Template_Beasts_Passive_Critter",
  "Modify": {
    "Appearance": "Ant",
    "MaxHealth": 15,
    "ViewRange": 24,
    "WanderRadius": 16,
    "AttractiveItems": [
      "Food_Bread", "Food_Cheese", "Food_Beef_Raw", "Food_Fish_Raw", "Food_Salad_Berry"
    ]
  }
}

// Server/Models/Ant_Queen.json
{
  "Model": "NPC/Ant/Models/Model.blockymodel",
  "Texture": "NPC/Ant/Models/Texture.png",
  "MinScale": 1.7,
  "MaxScale": 1.75,
  "EyeHeight": 0.6,
  "HitBox": {
    "Max": { "X": 0.85, "Y": 1.15, "Z": 0.85 },
    "Min": { "X": -0.85, "Y": 0.0, "Z": -2.8 }
  },
  "Particles": [
    {
      "SystemId": "Dungeon_Goblin_Spores_Purple",
      "PositionOffset": { "Y": 0.0, "Z": -0.4 },
      "TargetNodeName": "BODY",
      "Scale": 0.6
    }
  ]
}
```

════════════════════════════════════════════════════════════════
EXEMPLE 8 — Mécanique : Contrôleur de Motricité d'Escalade 3D (Arbres & Murs)
Créature : Fourmis (Template_Ant & Castes)
════════════════════════════════════════════════════════════════

USER: "Configure le MotionControllerWalk pour permettre à une créature d'escalader les arbres et parois verticales jusqu'à 16 blocs"

ASSISTANT:
```json
// Server/NPC/Roles/Templates/Template_Ant.json
{
  "Type": "Abstract",
  "Parameters": {
    "ClimbHeight": { "Value": 16, "Description": "Hauteur maximale d'escalade en blocs" },
    "ClimbSpeedConst": { "Value": 3.0, "Description": "Vitesse d'ascension constante" },
    "AscentAnimationType": { "Value": "Walk", "Description": "Animation jouée pendant la montée" }
  },
  "MotionControllerList": [
    {
      "Type": "Walk",
      "MaxWalkSpeed": { "Compute": "MaxSpeed" },
      "Gravity": 10,
      "MaxFallSpeed": 15,
      "Acceleration": 10,
      "MaxRotationSpeed": 180,
      "MaxClimbHeight": { "Compute": "ClimbHeight" },
      "MinJumpHeight": 0.8,
      "AscentAnimationType": { "Compute": "AscentAnimationType" },
      "ClimbSpeedConst": { "Compute": "ClimbSpeedConst" },
      "ClimbSpeedMult": 1.0,
      "DescendSpeedCompensation": 0.9,
      "DescendFlatness": 0.7,
      "DescentSteepness": 1.4,
      "DescentBlending": 1.8
    }
  ]
}
```

════════════════════════════════════════════════════════════════
EXEMPLE 9 — Mécanique : Ramassage Tolérant (Foraging Réactif) & Patrouille Étendue
Créature : Fourmis (Template_Ant & Ant_Soldier)
════════════════════════════════════════════════════════════════

USER: "Configure un ramassage d'items réactif sans blocage et une patrouille sans contrainte de leash"

ASSISTANT:
```json
// Dans Template_Ant.json - État Curious / .Seek réactif
{
  "Sensor": {
    "Type": "DroppedItem",
    "Range": 2.5,
    "Items": { "Compute": "AttractiveItems" }
  },
  "ActionsBlocking": true,
  "Actions": [
    { "Type": "Timeout", "Delay": [0.1, 0.3] },
    { "Type": "PickUpItem", "Range": 2.5, "StorageTarget": "Destroy" },
    { "Type": "State", "State": "Idle" }
  ]
}

// Dans Ant_Soldier.json - Patrouille libre à grand rayon
{
  "Type": "Variant",
  "Reference": "Template_Ant",
  "Modify": {
    "Appearance": "Ant_Soldier",
    "MaxHealth": 60,
    "ClimbHeight": 1.2,
    "ViewRange": 32,
    "WanderRadius": 500,
    "MaxSpeed": 6.5
  }
}
```

════════════════════════════════════════════════════════════════
EXEMPLE 10 — Mécanique : Prefab 3D de Nid & Spawners ECS Pré-ancrés (Hytale v0.7.5)
Structure : Fourmilière (Anthill_Nest.prefab.json)
════════════════════════════════════════════════════════════════

USER: "Génère un prefab Hytale v0.7.5 pour un nid avec dôme de surface, puits vertical, chambre des vivres, chambre royale et entités pré-ancrées"

ASSISTANT:
```json
{
  "version": 8,
  "blockIdVersion": 11,
  "anchorX": 0,
  "anchorY": 0,
  "anchorZ": 0,
  "blocks": [
    { "x": 0, "y": 0, "z": 0, "name": "Soil_Pathway" },
    { "x": 0, "y": -15, "z": 0, "name": "Soil_Hive_Brick" }
  ],
  "entities": [
    {
      "Components": {
        "Nameplate": { "Text": "Ant_Queen" },
        "HiddenFromAdventurePlayer": {},
        "SpawnMarkerComponent": {
          "SpawnMarker": "Ant_Queen",
          "RespawnTime": 0.0,
          "SpawnCount": 0,
          "NPCReferences": [],
          "PersistedFlock": {},
          "SpawnPosition": { "X": 0.0, "Y": 0.0, "Z": 0.0 }
        },
        "Transform": {
          "Position": { "X": 0.5, "Y": -14.0, "Z": 0.5 },
          "Rotation": { "Pitch": 0.0, "Yaw": 0.0, "Roll": 0.0 }
        },
        "HeadRotation": {
          "Rotation": { "Pitch": 0.0, "Yaw": 0.0, "Roll": 0.0 }
        },
        "Model": {
          "Model": { "Id": "NPC_Spawn_Marker", "Scale": 1.0, "Static": false }
        }
      }
    }
  ]
}
```

════════════════════════════════════════════════════════════════
EXEMPLE 11 — Mécanique : Item Holding (Socket R-Hand) & Trophallaxie (Foraging -> Dépôt Reine -> Ponte)
Créature : Fourmis (Worker & Queen)
════════════════════════════════════════════════════════════════

USER: "Configure une ouvrière qui ramasse de la nourriture dans ses mandibules via le socket R-Hand, retourne nourrir la Reine, et déclenche la ponte d'un œuf"

ASSISTANT:
```json
// Dans Template_Ant.json - Prise en main directe dans Hotbar (Socket R-Hand)
{
  "Sensor": {
    "Type": "DroppedItem",
    "Range": 2.5,
    "Items": { "Compute": "AttractiveItems" }
  },
  "ActionsBlocking": true,
  "Actions": [
    { "Type": "PlayAnimation", "Slot": "Status", "Animation": "Pickup" },
    { "Type": "Timeout", "Delay": [0.25, 0.35] },
    { "Type": "PickUpItem", "Range": 2.5, "StorageTarget": "Hotbar" },
    { "Type": "State", "State": "ReturnToQueen" }
  ]
}

// État ReturnToQueen : tracking par Beacon non-consommé (ConsumeMessage: false) et cible verrouillée (LockedTarget)
{
  "Sensor": {
    "Type": "State",
    "State": "ReturnToQueen"
  },
  "Instructions": [
    {
      "Reference": "Component_Instruction_Clear_Status_Animation"
    },
    {
      "$Comment": "Maintient la cible Reine sans vider le buffer de messages",
      "Continue": true,
      "Sensor": {
        "Type": "Beacon",
        "Message": "QueenPheromone",
        "Range": 64.0,
        "TargetSlot": "LockedTarget",
        "ConsumeMessage": false
      }
    },
    {
      "$Comment": "À portée de dépôt (5.8m pour compenser l'AABB de la Reine): animation, notification à la reine et vidage mandibules",
      "Sensor": {
        "Type": "Target",
        "TargetSlot": "LockedTarget",
        "Range": 5.8
      },
      "BodyMotion": { "Type": "Nothing" },
      "ActionsBlocking": true,
      "Actions": [
        { "Type": "PlayAnimation", "Slot": "Status", "Animation": "Deposit" },
        { "Type": "Timeout", "Delay": [0.4, 0.6] },
        { "Type": "Beacon", "Range": 8.0, "Message": "FoodDelivered", "TargetGroups": ["Critters"] },
        { "Type": "Inventory", "Operation": "RemoveHeldItem", "Count": 64, "UseTarget": false },
        { "Type": "Inventory", "Operation": "ClearHeldItem", "UseTarget": false },
        { "Type": "Timeout", "Delay": [0.2, 0.3] },
        { "Type": "State", "State": "Idle" }
      ]
    },
    {
      "$Comment": "Navigation vers la reine verrouillée (StopDistance 4.2m pour éviter les collisions physiques AABB)",
      "Sensor": {
        "Type": "Target",
        "TargetSlot": "LockedTarget",
        "Range": 64.0
      },
      "BodyMotion": { "Type": "Seek", "StopDistance": 4.2, "SlowDownDistance": 6.5, "RelativeSpeed": 0.65 }
    },
    {
      "Sensor": { "Type": "Any" },
      "Actions": [
        { "Type": "Timeout", "Delay": [15, 20], "Action": { "Type": "State", "State": "Idle" } }
      ]
    }
  ]
}

// Dans Ant_Queen.json - Réception trophallactique et ponte (Beacon Range 8.0, DropItem 180° arrière, ThrowSpeed >= 9.2)
{
  "Sensor": {
    "Type": "Beacon",
    "Message": "FoodDelivered",
    "Range": 10.0
  },
  "ActionsBlocking": true,
  "Actions": [
    { "Type": "PlayAnimation", "Slot": "Status", "Animation": "LayEgg" },
    { "Type": "Timeout", "Delay": [1.5, 1.8] },
    {
      "Type": "DropItem",
      "Item": "Food_Egg",
      "Distance": [ 5.2, 5.8 ],
      "DropSector": [ 170, 190 ],
      "ThrowSpeed": 16.0
    }
  ]
}
```

════════════════════════════════════════════════════════════════
EXEMPLE 12 — Mécanique : Calibration HitBox 3D & AABB Étendue (Moteur Hytale ECS)
Créatures : Fourmis & Boss Allongés (Models/Ant.json, Ant_Queen.json)
════════════════════════════════════════════════════════════════

USER: "Comment calibrer la HitBox d'un modèle 3D allongé (comme un insecte avec un abdomen arrière) et éviter que le capteur Target ou Seek ne boucle à cause de la collision physique ?"

ASSISTANT:
```json
// Dans Server/Models/Ant.json (Fourmi Ouvrière) :
// L'origine (0,0,0) est située au niveau du thorax/tête.
// Les mandibules s'étendent en Z positif (+0.6m), l'abdomen (gaster) s'étend en Z négatif (-3.1m).
// La hauteur Y s'étend de 0.0 (pattes au sol) à 1.05m (apex de l'abdomen à 0.94m et antennes à 1.11m).
{
  "Model": "NPC/Ant/Models/Model.blockymodel",
  "Texture": "NPC/Ant/Models/Texture.png",
  "EyeHeight": 0.45,
  "HitBox": {
    "Max": { "X": 0.55, "Y": 1.05, "Z": 0.6 },
    "Min": { "X": -0.55, "Y": 0.0, "Z": -3.1 }
  }
}

/**
 * RÈGLE D'INGÉNIERIE IA & NAVIGATION ECS HYTALE :
 * 1. EntityScaleBoundingBoxSystem multiplie automatiquement la HitBox par le Scale de l'entité.
 *    Une reine de Scale 1.72 avec Min.Z = -3.1 possède une extension arrière réelle de 5.33 mètres !
 * 2. Le capteur "Target" calcule une distance euclidienne stricte entre les positions d'origine (Vector3d).
 * 3. Si un agent tente d'approcher la Reine depuis l'arrière, les colliders physiques empêchent
 *    l'ouvrière de s'approcher à moins de (5.33m + 0.6m) = 5.93 mètres.
 * 4. Conséquence : Tout capteur Target ou StopDistance inférieur à cette limite physique fera boucler
 *    l'agent à l'infini (stuck/sliding).
 *    -> Toujours calibrer : Sensor.Range >= CollisionRadius_Target + CollisionRadius_Self + 1.0m (ex: Range: 7.0, Seek: 4.8).
 *    -> Beacon FoodDelivered : Range 10.0 pour garantir la réception omnidirectionnelle.
 */
```

════════════════════════════════════════════════════════════════
EXEMPLE 13 — Mécanique : Débogage Visuel In-Game & Télémétrie NPC (DisplayName & ActionLog)
Système : Feedback comportemental en temps réel (Templates/Template_Ant.json)
════════════════════════════════════════════════════════════════

USER: "Comment afficher un texte de débug au-dessus de la tête d'un PNJ dans Hytale et dans les logs console lors d'une transition ou d'une animation ?"

ASSISTANT:
```json
// Dans Server/NPC/Roles/Templates/Template_Ant.json :
// Le moteur Hytale ECS propose deux actions natives de diagnostic temps-réel :
// 1. "DisplayName" : met à jour dynamiquement le nameplate 3D visible au-dessus du mob.
// 2. "Log" : émet une ligne INFO dans HytaleLogger / server.log pour analyse post-mortem.

{
  "Sensor": { "Type": "Target", "TargetSlot": "LockedTarget", "Range": 7.0 },
  "BodyMotion": { "Type": "Nothing" },
  "ActionsBlocking": true,
  "Actions": [
    {
      "Type": "DisplayName",
      "DisplayName": "[DEBUG] >>> ANIMATION DEPOT ! <<<"
    },
    {
      "Type": "Log",
      "Message": "[ANT_DEBUG] Worker starting Deposit animation (dist <= 7.0m)"
    },
    {
      "Type": "PlayAnimation",
      "Slot": "Status",
      "Animation": "Deposit"
    },
    {
      "Type": "Timeout",
      "Delay": [ 0.5, 0.8 ]
    },
    {
      "Type": "Beacon",
      "Range": 10.0,
      "Message": "FoodDelivered",
      "TargetGroups": [ "Critters" ]
    },
    {
      "Type": "Inventory",
      "Operation": "RemoveHeldItem",
      "UseTarget": false,
      "Count": 64
    },
    {
      "Type": "Inventory",
      "Operation": "ClearHeldItem",
      "UseTarget": false
    },
    {
      "Type": "DisplayName",
      "DisplayName": "[DEBUG] DEPOT TERMINE -> IDLE"
    },
    {
      "Type": "Log",
      "Message": "[ANT_DEBUG] Deposit completed, item removed -> State: Idle"
    },
    {
      "Type": "State",
      "State": "Idle"
    }
  ]
}
```

════════════════════════════════════════════════════════════════
EXEMPLE 14 — Mécanique : Protocole de Communication Distribuée (ActionBeacon & NPCGroup TagSets)
Système : Échange de messages inter-entités (Server/NPC/Groups & ActionBeacon)
════════════════════════════════════════════════════════════════

USER: "Comment configurer une communication par beacon entre ouvrière et reine dans Hytale sans que le message soit ignoré par le filtre de groupe ?"

ASSISTANT:
```json
// 1. Définition du TagSet de groupe dans Server/NPC/Groups/Critters.json :
// ActionBeacon filtre obligatoirement les récepteurs via WorldSupport.isGroupMember(targetGroups).
// Si le rôle de l'entité candidate n'est pas dans IncludeRoles, le message est rejeté silencieusement !
{
  "IncludeRoles": [
    "Frog*",
    "Gecko",
    "Meerkat",
    "Mouse",
    "Squirrel",
    "Ant*"
  ]
}

// 2. Émetteur Reine : Diffusion périodique du phéromone via Timer cyclique
// ATTENTION : Une instruction "Sensor: Any" avec Actions ne s'exécute qu'UNE SEULE FOIS (setOnce/done).
// Pour une diffusion périodique continue, utiliser obligatoirement une boucle TimerStart + TimerRestart !
{
  "Enabled": { "Compute": "IsQueen" },
  "Continue": true,
  "Sensor": { "Type": "Timer", "Name": "QueenPheromoneTimer", "State": "Stopped" },
  "Actions": [
    {
      "Type": "Beacon",
      "Message": "QueenPheromone",
      "Range": 64.0,
      "ExpirationTime": 3.0,
      "TargetGroups": [ "Critters" ]
    },
    { "Type": "TimerRestart", "Name": "QueenPheromoneTimer" }
  ]
},
{
  "Enabled": { "Compute": "IsQueen" },
  "Continue": true,
  "Sensor": { "Type": "Timer", "Name": "QueenPheromoneTimer", "State": "Stopped", "Once": true },
  "Actions": [
    {
      "Type": "TimerStart",
      "Name": "QueenPheromoneTimer",
      "StartValueRange": [ 0.2, 0.5 ],
      "RestartValueRange": [ 1.5, 2.0 ]
    }
  ]
}

// 3. Récepteur Ouvrière : Écoute du phéromone et verrouillage de la cible
{
  "Sensor": {
    "Type": "Beacon",
    "Message": "QueenPheromone",
    "Range": 64.0,
    "TargetSlot": "LockedTarget",
    "ConsumeMessage": false
  }
}

// 4. Émetteur Ouvrière : Signal de dépôt de nourriture (FoodDelivered)
{
  "Type": "Beacon",
  "Message": "FoodDelivered",
  "Range": 10.0,
  "TargetGroups": [ "Critters" ]
}

/**
 * RÈGLE D'INGÉNIERIE IA & SYSTÈMES DISTRIBUÉS HYTALE :
 * 1. ActionBeacon.filterNPCs appelle BeaconBroadcast.shouldReceive -> WorldSupport.isGroupMember.
 * 2. WorldSupport vérifie l'appartenance du rôle à l'AssetMap NPCGroup.
 * 3. Les clés de TagSet ("Critters", "Prey", etc.) sont indexées au démarrage serveur.
 * 4. Pour faire communiquer des entités custom, toujours surcharger le TagSet vanilla correspondant
 *    (ex: Server/NPC/Groups/Critters.json avec "Ant*") plutôt que de créer un groupe inconnu.
 */
```

════════════════════════════════════════════════════════════════
EXEMPLE 15 — Mécanique : Quota de Nourriture à Paliers (Flags) & Ponte Multi-Castes Aléatoire
Créature : Reine Fourmi (Ant_Queen) & Rôles Hytale
════════════════════════════════════════════════════════════════

USER: "Configure la Reine pour qu'elle reçoive la nourriture des ouvrières, accumule un quota (1/3 -> 2/3 -> 3/3) via des flags, et à 3/3 déclenche la ponte (LayEgg) en faisant spawn aléatoirement une caste non-reine (70% Ouvrière, 30% Soldat) avant de réinitialiser le quota."

ASSISTANT:
```json
// Palier 3 : Food2 == true ET FoodDelivered reçu -> Quota 3/3 !
{
  "Enabled": { "Compute": "IsQueen" },
  "Sensor": {
    "Type": "And",
    "Sensors": [
      { "Type": "Flag", "Name": "Food2", "Value": true },
      { "Type": "Beacon", "Message": "FoodDelivered", "Range": 10.0 }
    ]
  },
  "ActionsBlocking": true,
  "Actions": [
    { "Type": "DisplayName", "DisplayName": "[Reine] 🥚 QUOTA 3/3 ATTEINT ! Naissance..." },
    { "Type": "PlayAnimation", "Slot": "Status", "Animation": "LayEgg" },
    { "Type": "Timeout", "Delay": [ 1.0, 1.3 ] },
    {
      "Type": "Random",
      "Actions": [
        {
          "Weight": 7,
          "Action": {
            "Type": "Spawn",
            "Kind": "Ant_Worker",
            "DistanceRange": [ 2.5, 3.5 ],
            "SpawnAngle": 360,
            "CountRange": [ 1, 1 ]
          }
        },
        {
          "Weight": 3,
          "Action": {
            "Type": "Spawn",
            "Kind": "Ant_Soldier",
            "DistanceRange": [ 2.5, 3.5 ],
            "SpawnAngle": 360,
            "CountRange": [ 1, 1 ]
          }
        }
      ]
    },
    { "Type": "SetFlag", "Name": "Food1", "Value": false },
    { "Type": "SetFlag", "Name": "Food2", "Value": false },
    { "Type": "Timeout", "Delay": [ 1.0, 1.5 ] },
    { "Type": "DisplayName", "DisplayName": "[Reine] Quota réinitialisé (0/3)" }
  ]
},
// Palier 2 : Food1 == true ET FoodDelivered reçu -> Quota 2/3
{
  "Enabled": { "Compute": "IsQueen" },
  "Sensor": {
    "Type": "And",
    "Sensors": [
      { "Type": "Flag", "Name": "Food1", "Value": true },
      { "Type": "Beacon", "Message": "FoodDelivered", "Range": 10.0 }
    { "Type": "SetBlockToPlace", "Block": "Fluid_Slime" },
    { "Type": "SetFlag", "Name": "Food1", "SetTo": false },
    { "Type": "SetFlag", "Name": "Food2", "SetTo": false },
    { "Type": "Timeout", "Delay": [ 1.0, 1.5 ] },
    { "Type": "DisplayName", "DisplayName": "[Reine] Quota réinitialisé (0/3)" }
  ]
},
// Palier 2 : Food1 == true ET FoodDelivered reçu -> Quota 2/3
{
  "Enabled": { "Compute": "IsQueen" },
  "Sensor": {
    "Type": "And",
    "Sensors": [
      { "Type": "Flag", "Name": "Food1", "Set": true },
      { "Type": "Beacon", "Message": "FoodDelivered", "Range": 10.0 }
    ]
  },
  "ActionsBlocking": true,
  "Actions": [
    { "Type": "DisplayName", "DisplayName": "[Reine] 🍯 Nourriture reçue (2/3)" },
    { "Type": "SetBlockToPlace", "Block": "Fluid_Slime" },
    { "Type": "SetFlag", "Name": "Food2", "SetTo": true }
  ]
},
// Palier 1 : Premier FoodDelivered reçu -> Quota 1/3
{
  "Enabled": { "Compute": "IsQueen" },
  "Sensor": {
    "Type": "Beacon",
    "Message": "FoodDelivered",
    "Range": 10.0
  },
  "ActionsBlocking": true,
  "Actions": [
    { "Type": "DisplayName", "DisplayName": "[Reine] 🍯 Nourriture reçue (1/3)" },
    { "Type": "SetBlockToPlace", "Block": "Fluid_Slime" },
    { "Type": "SetFlag", "Name": "Food1", "SetTo": true }
  ]
}
```

════════════════════════════════════════════════════════════════
EXEMPLE 16 — Mécanique : Placement de Blocs / Voxel par les NPCs (Stigmergie Physique)
Composants : BuilderActionSetBlockToPlace, BuilderSensorCanPlace, BuilderActionPlaceBlock
════════════════════════════════════════════════════════════════

USER: "Permets à un NPC de poser un bloc (ex: Fluid_Slime ou bloc personnalisé) dans le monde après avoir sélectionné le type de bloc."

ASSISTANT:
```json
// 1. Sélection du bloc cible par l'entité
{
  "Type": "SetBlockToPlace",
  "Block": "Fluid_Slime"
}

// 2. Vérification de l'espace libre et pose effective du voxel
// NOTE : CanPlaceBlock fournit la fonctionnalité de position vectorielle requise par PlaceBlock
{
  "Sensor": {
    "Type": "CanPlaceBlock",
    "Direction": "Backward",
    "Offset": "BodyPosition"
  },
  "Actions": [
    {
      "Type": "PlaceBlock"
    }
  ]
}
```

════════════════════════════════════════════════════════════════
EXEMPLE 17 — Mécanique : Réseau d'Alarme Décentralisé (Swarm Alarm & Riposte Coordonnée)
Composants : SensorDamage, ActionBeacon, State Combat vs Panic
════════════════════════════════════════════════════════════════

USER: "Configure un système d'alarme de ruche où toute fourmi attaquée alerte la colonie : les soldats ripostent et chargent l'attaquant, tandis que les ouvrières fuient en panique."

ASSISTANT:
```json
// 1. Détection de dégâts et diffusion de l'alarme
{
  "Sensor": {
    "Type": "Damage",
    "Combat": true,
    "TargetSlot": "LockedTarget"
  },
  "ActionsBlocking": true,
  "Actions": [
    { "Type": "DisplayName", "DisplayName": "[ALERTE] ⚠️ Attaque reçue !" },
    {
      "Type": "Beacon",
      "Message": "Ant_Alarm",
      "TargetGroups": [ "Critters" ],
      "SendTargetSlot": "LockedTarget",
      "Range": 30.0
    },
    { "Type": "State", "State": "Panic" }
  ]
},

// 2. Soldat : Réception de Ant_Alarm -> Verrouillage de la cible et passage en Combat
{
  "Enabled": { "Compute": "IsSoldier" },
  "Sensor": {
    "Type": "Beacon",
    "Message": "Ant_Alarm",
    "Range": 30.0,
    "TargetSlot": "LockedTarget"
  },
  "ActionsBlocking": true,
  "Actions": [
    { "Type": "DisplayName", "DisplayName": "[Soldat] ⚔️ RIPOSTE IMMÉDIATE !" },
    { "Type": "State", "State": "Combat" }
  ]
},

// 3. Ouvrière : Réception de Ant_Alarm -> Fuite vers le nid en Panic
{
  "Enabled": { "Compute": "!IsSoldier && !IsQueen" },
  "Sensor": {
    "Type": "Beacon",
    "Message": "Ant_Alarm",
    "Range": 30.0
  },
  "ActionsBlocking": true,
  "Actions": [
    { "Type": "DisplayName", "DisplayName": "[Ouvrière] 🏃 Fuite vers le nid !" },
    { "Type": "State", "State": "Panic" }
  ]
},

// 4. État Combat du Soldat (Charge rapide 1.1x + Morsure au corps-à-corps)
{
  "Sensor": { "Type": "State", "State": "Combat" },
  "Instructions": [
    {
      "Sensor": { "Type": "Target", "TargetSlot": "LockedTarget", "Range": 2.2 },
      "BodyMotion": { "Type": "Nothing" },
      "ActionsBlocking": true,
      "Actions": [
        { "Type": "DisplayName", "DisplayName": "[Soldat] 💥 Morsure venimeuse !" },
        { "Type": "PlayAnimation", "Slot": "Status", "Animation": "Pickup" },
        { "Type": "Timeout", "Delay": [ 0.4, 0.6 ] }
      ]
    },
    {
      "Sensor": { "Type": "Target", "TargetSlot": "LockedTarget", "Range": 32.0 },
      "BodyMotion": { "Type": "Seek", "StopDistance": 1.5, "SlowDownDistance": 3.0, "RelativeSpeed": 1.1 }
    },
    {
      "Sensor": { "Type": "Any" },
      "Actions": [
        { "Type": "Timeout", "Delay": [ 6.0, 8.0 ], "Action": { "Type": "State", "State": "Idle" } }
      ]
    }
  ]
}
```

════════════════════════════════════════════════════════════════
[ZONE D'EXTENSION — Ajouter ici les nouvelles mécaniques]
════════════════════════════════════════════════════════════════
// EXEMPLE 18 — PSO (Particle Swarm) pour fish_swarm : À AJOUTER
// EXEMPLE 19 — Q-Learning pour wolf_pack : À AJOUTER
// EXEMPLE 20 — Automate Cellulaire pour fungus_hive : À AJOUTER

Tu dois toujours :
1. Inclure le Javadoc avec la formule mathématique
2. Nommer les paramètres avec leurs plages typiques en commentaire
3. Respecter les conventions ECS (entité = données, système = logique)
4. Proposer des tests unitaires JUnit 5 si demandé
"""

# ─────────────────────────────────────────────────────────────
# Pipeline RAG (Retrieval-Augmented Generation)
# ─────────────────────────────────────────────────────────────

def load_codebase_context(project_root: Path, max_files: int = 5) -> str:
    """
    RAG simple : charge les fichiers Java/Python les plus pertinents
    du projet comme contexte additionnel pour le modèle.
    """
    context_parts = []
    java_files = list(project_root.glob("**/*.java"))[:max_files]

    for f in java_files:
        try:
            content = f.read_text(encoding='utf-8')
            relative = f.relative_to(project_root)
            context_parts.append(f"// FILE: {relative}\n{content[:1500]}\n")
        except Exception:
            pass

    return "\n".join(context_parts) if context_parts else "Aucun fichier existant trouvé."


def build_prompt(user_request: str, project_root: Path) -> list:
    """Construit le prompt complet avec contexte RAG."""
    rag_context = load_codebase_context(project_root)

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {
            "role": "user",
            "content": f"""CONTEXTE DU PROJET (RAG) :
{rag_context}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
DEMANDE : {user_request}
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Génère le code Java complet et documenté, en suivant exactement les conventions
du projet Monster & Algorithms (ECS, Javadoc scientifique, paramètres annotés)."""
        }
    ]
    return messages


def call_model(messages: list, model: str = "llama3.1", api_url: str = "http://localhost:11434") -> str:
    """
    Appelle le modèle local via l'API Ollama (compatible OpenAI).
    Installe Ollama : https://ollama.ai
    Modèle recommandé : ollama pull llama3.1 ou codellama
    """
    try:
        import urllib.request
        import json as _json

        payload = {
            "model": model,
            "messages": messages,
            "stream": False
        }
        data = _json.dumps(payload).encode('utf-8')
        req = urllib.request.Request(
            f"{api_url}/api/chat",
            data=data,
            headers={"Content-Type": "application/json"},
            method="POST"
        )
        with urllib.request.urlopen(req, timeout=120) as resp:
            result = _json.loads(resp.read().decode('utf-8'))
            return result.get("message", {}).get("content", "⚠️ Pas de réponse du modèle.")
    except Exception as e:
        return f"⚠️ Erreur de connexion au modèle local : {e}\n\nAssurez-vous qu'Ollama tourne : ollama serve"


# ─────────────────────────────────────────────────────────────
# Interface CLI
# ─────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(
        description="Monster & Algorithms — RAG Few-Shot Code Generator"
    )
    parser.add_argument("request", nargs="?", help="Description de la mécanique à coder")
    parser.add_argument("--model", default="llama3.1", help="Modèle Ollama à utiliser")
    parser.add_argument("--interactive", action="store_true", help="Mode interactif")
    parser.add_argument("--api", default="http://localhost:11434", help="URL de l'API Ollama")

    args = parser.parse_args()
    project_root = Path(__file__).parent.parent  # racine du projet

    if args.interactive:
        print("🐜 Monster & Algorithms — RAG Code Generator (mode interactif)")
        print("Tape 'quit' pour quitter.\n")
        while True:
            request = input("🎯 Décris la mécanique à implémenter : ").strip()
            if request.lower() in ('quit', 'exit', 'q'):
                break
            if not request:
                continue
            messages = build_prompt(request, project_root)
            print("\n⏳ Génération en cours...\n")
            response = call_model(messages, args.model, args.api)
            print(f"{'─'*60}\n{response}\n{'─'*60}\n")
    elif args.request:
        messages = build_prompt(args.request, project_root)
        print("⏳ Génération en cours...\n")
        response = call_model(messages, args.model, args.api)
        print(response)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
