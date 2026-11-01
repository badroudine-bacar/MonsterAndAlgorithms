"""
generate_anthill_prefab.py — Générateur de Fourmilière Voxel 3D Extensible (Hytale v0.7.5)
========================================================================================

Architecture de la Cité Souterraine des Fourmis :
1. Crête et Entrée de Surface (Mound & Surface Ramp, Y = 0 à +3) :
   - Dôme de terre avec cratère d'entrée et rampe ouverte au niveau du sol (Z >= 0)
   - Permet aux ouvrières de sortir chercher de la nourriture et rentrer sans obstacle
2. Galerie Supérieure & Poste de Garde (Upper Foraging Hub, Y = -2 à -5) :
   - Hall d'accueil large (13x13) pour circulation fluide et sentinelles
3. Rampe Intermédiaire Pavée (Descent Ramp, Y = -5 à -9) :
   - Pente douce 3x3 avec sol en Soil_Pathway (optimisé pour NavMesh)
4. Grand Grenier & Silos de Stockage (Food Vault & Granary, Y = -9 à -13) :
   - Immense salle de stockage (13x13x4) avec 4 silos en briques de ruche
5. Rampe Royale (Deep Royal Ramp, Y = -13 à -17)
6. Sanctuaire Royal & Nurserie (Royal Throne Room & Nursery, Y = -17 à -22) :
   - Dôme majestueux (17x17x6) avec piédestal royal au centre (Y = -20)
   - 4 alcôves de couvain pour les larves/œufs
7. Blocs d'air explicites 'Empty' :
   - Toutes les cavités sont remplies de 'Empty' pour creuser automatiquement le terrain lors du /paste.
8. Points de Spawn Pré-ancrés (Hytale ECS v0.7.5) :
   - 1 Reine (Ant_Queen) sur le trône
   - 2 Soldats (Ant_Soldier) aux portes
   - 2 Ouvrières (Ant_Worker) dans les zones de travail
"""

import json
import math
import os
from pathlib import Path

def generate_anthill():
    voxels = {}

    def set_block(x, y, z, block_name, overwrite=True):
        if not overwrite and (x, y, z) in voxels and voxels[(x, y, z)] != "Empty":
            return
        voxels[(x, y, z)] = block_name

    def carve_empty(x, y, z):
        voxels[(x, y, z)] = "Empty"

    # =========================================================================
    # 1. CRÊTE ET ENTRÉE DE SURFACE (Y = -1 à +3)
    # =========================================================================
    dome_radius_y = {
        -1: 8.5, # Fondations de surface
         0: 7.8, # Niveau du sol herbeux
         1: 6.5, # Étage inférieur du monticule
         2: 4.8, # Étage intermédiaire
         3: 3.2  # Crête extérieure
    }

    # Génération du monticule externe
    for y, r in dome_radius_y.items():
        r_sq = r * r
        x_min, x_max = int(math.floor(-r)), int(math.ceil(r))
        z_min, z_max = int(math.floor(-r)), int(math.ceil(r))
        for x in range(x_min, x_max + 1):
            for z in range(z_min, z_max + 1):
                dist_sq = x * x + z * z
                if dist_sq <= r_sq:
                    if dist_sq > (r - 1.2) ** 2:
                        if (x + z + y) % 5 == 0:
                            b_type = "Soil_Pebbles"
                        elif (x * 3 + z) % 4 == 0:
                            b_type = "Soil_Dirt_Dry"
                        else:
                            b_type = "Soil_Dirt"
                    else:
                        b_type = "Soil_Dirt"
                    set_block(x, y, z, b_type)

    # Cratère central supérieur (Y = 1 à 3)
    for y in [1, 2, 3]:
        rad = 1.8 if y == 3 else (2.4 if y == 2 else 2.8)
        for x in range(-3, 4):
            for z in range(-3, 4):
                if x * x + z * z <= rad * rad:
                    carve_empty(x, y, z)

    # RAMPE D'ACCÈS EXTÉRIEURE DIRECTE (Face Nord, Z >= 2)
    # Permet aux fourmis de marcher à plat du niveau Y=0 directement dans le nid
    for z in range(2, 9):
        for x in range(-2, 3):
            carve_empty(x, 1, z)
            carve_empty(x, 2, z)
            carve_empty(x, 3, z)
            # Sol de la tranchée d'entrée
            set_block(x, 0, z, "Soil_Pathway")
            # Bordures de la rampe
            set_block(-3, 0, z, "Soil_Pebbles", overwrite=False)
            set_block(3, 0, z, "Soil_Pebbles", overwrite=False)
            set_block(-3, 1, z, "Soil_Dirt", overwrite=False)
            set_block(3, 1, z, "Soil_Dirt", overwrite=False)

    # Puits d'entrée descendant (Y = 0 à -2)
    for y in range(0, -3, -1):
        for x in range(-2, 3):
            for z in range(-2, 3):
                carve_empty(x, y, z)
        set_block(0, y, 0, "Soil_Pathway")

    # =========================================================================
    # 2. GALERIE SUPÉRIEURE & POSTE DE GARDE (Y = -2 à -5)
    # =========================================================================
    # Coque protectrice
    for y in range(-6, -1):
        for x in range(-7, 8):
            for z in range(-7, 8):
                dist_sq = x * x + z * z
                if dist_sq <= 45:
                    if y == -6:
                        set_block(x, y, z, "Soil_Pathway" if dist_sq <= 16 else "Soil_Hive")
                    elif y == -2:
                        set_block(x, y, z, "Soil_Hive")
                    elif dist_sq >= 32:
                        set_block(x, y, z, "Soil_Hive_Brick" if (x + z) % 2 == 0 else "Soil_Hive")

    # Cavité intérieure dégagée (Y = -5 à -3)
    for y in range(-5, -2):
        for x in range(-5, 6):
            for z in range(-5, 6):
                if x * x + z * z <= 30:
                    carve_empty(x, y, z)

    # Pavement du hall supérieur
    for x in range(-5, 6):
        for z in range(-5, 6):
            dist_sq = x * x + z * z
            if dist_sq <= 30:
                if abs(x) <= 1 or abs(z) <= 1:
                    set_block(x, -6, z, "Soil_Pathway")
                else:
                    set_block(x, -6, z, "Soil_Hive")

    # Racines pendantes au plafond du hall
    set_block(2, -3, -2, "Plant_Roots_Cave")
    set_block(-3, -3, 2, "Plant_Roots_Cave_Small")
    set_block(3, -3, 1, "Plant_Roots_Cave_Small")

    # =========================================================================
    # 3. RAMPE DE DESCENTE 1 : Hall vers Grand Grenier (Y = -6 à -9)
    # =========================================================================
    # Escalier / rampe progressive de (3, -6, 2) vers (6, -9, 0)
    ramp1_steps = [
        (3, -6, 2), (4, -6, 2),
        (4, -7, 1), (5, -7, 1),
        (5, -8, 0), (6, -8, 0),
        (6, -9, 0), (7, -9, 0)
    ]
    for step_x, step_y, step_z in ramp1_steps:
        # Dégagement 3x3 de la rampe
        for dx in range(-1, 2):
            for dz in range(-1, 2):
                carve_empty(step_x + dx, step_y + 1, step_z + dz)
                carve_empty(step_x + dx, step_y + 2, step_z + dz)
                # Murs protecteurs de la rampe
                set_block(step_x + dx, step_y - 1, step_z + dz, "Soil_Hive", overwrite=False)
        set_block(step_x, step_y, step_z, "Soil_Pathway")

    # =========================================================================
    # 4. GRAND GRENIER & SILOS DE STOCKAGE (Y = -9 à -13)
    # =========================================================================
    # Coque du grenier (X de 4 à 16, Z de -6 à 6)
    for y in range(-14, -8):
        for x in range(4, 17):
            for z in range(-7, 8):
                if (x - 10) ** 2 + z * z <= 36:
                    if y == -14:
                        set_block(x, y, z, "Soil_Hive_Brick")
                    elif y == -9:
                        set_block(x, y, z, "Soil_Hive")
                    elif (x - 10) ** 2 + z * z >= 26:
                        set_block(x, y, z, "Soil_Hive_Brick" if (x + z) % 2 == 0 else "Soil_Hive")

    # Cavité intérieure du grenier (Y = -13 à -10)
    for y in range(-13, -9):
        for x in range(5, 16):
            for z in range(-6, 7):
                if (x - 10) ** 2 + z * z <= 24:
                    carve_empty(x, y, z)

    # Sol du grenier pavé avec voies d'accès
    for x in range(5, 16):
        for z in range(-6, 7):
            if (x - 10) ** 2 + z * z <= 24:
                if z == 0 or x == 10:
                    set_block(x, -14, z, "Soil_Pathway")
                else:
                    set_block(x, -14, z, "Soil_Hive")

    # 4 Silos / Niches de stockage de nourriture
    silos = [(6, -4), (14, -4), (6, 4), (14, 4)]
    for sx, sz in silos:
        set_block(sx, -13, sz, "Soil_Hive_Brick")
        set_block(sx, -12, sz, "Soil_Pebbles")
        set_block(sx, -10, sz, "Plant_Roots_Cave")

    # =========================================================================
    # 5. RAMPE DE DESCENTE 2 : Grenier vers Sanctuaire Royal (Y = -13 à -17)
    # =========================================================================
    ramp2_steps = [
        (8, -14, -3), (7, -14, -4),
        (6, -15, -4), (5, -15, -5),
        (4, -16, -5), (3, -16, -6),
        (2, -17, -6), (1, -17, -6), (0, -17, -5)
    ]
    for step_x, step_y, step_z in ramp2_steps:
        for dx in range(-1, 2):
            for dz in range(-1, 2):
                carve_empty(step_x + dx, step_y + 1, step_z + dz)
                carve_empty(step_x + dx, step_y + 2, step_z + dz)
                set_block(step_x + dx, step_y - 1, step_z + dz, "Rock_Stone", overwrite=False)
        set_block(step_x, step_y, step_z, "Soil_Pathway")

    # =========================================================================
    # 6. SANCTUAIRE ROYAL & NURSERIE (Y = -17 à -22)
    # =========================================================================
    # Immense rotonde royale (Rayon 8, 17x17)
    for y in range(-23, -16):
        for x in range(-9, 10):
            for z in range(-9, 10):
                dist_sq = x * x + z * z
                if dist_sq <= 75:
                    if y == -23:
                        set_block(x, y, z, "Rock_Stone")
                    elif y == -17:
                        set_block(x, y, z, "Soil_Hive_Brick")
                    elif dist_sq >= 55:
                        set_block(x, y, z, "Soil_Hive_Brick" if (x + z) % 2 == 0 else "Soil_Hive")

    # Volume d'air du sanctuaire (Y = -22 à -18)
    for y in range(-22, -17):
        for x in range(-7, 8):
            for z in range(-7, 8):
                if x * x + z * z <= 52:
                    carve_empty(x, y, z)

    # Sol du sanctuaire (Y = -23)
    for x in range(-7, 8):
        for z in range(-7, 8):
            dist_sq = x * x + z * z
            if dist_sq <= 52:
                if dist_sq <= 10:
                    set_block(x, -23, z, "Soil_Hive_Brick")
                elif abs(x) <= 1 or abs(z) <= 1:
                    set_block(x, -23, z, "Soil_Pathway")
                else:
                    set_block(x, -23, z, "Soil_Hive")

    # TRÔNE ROYAL SURÉLEVÉ AU CENTRE (Y = -21)
    for tx in range(-2, 3):
        for tz in range(-2, 3):
            if tx * tx + tz * tz <= 4:
                set_block(tx, -22, tz, "Soil_Hive_Brick")
                set_block(tx, -21, tz, "Rock_Stone_Brick" if (tx == 0 and tz == 0) else "Soil_Hive_Brick")

    # 4 Alcôves de couvain (nurseries d'œufs)
    nurseries = [(0, -6), (0, 6), (-6, 0), (6, 0)]
    for nx, nz in nurseries:
        set_block(nx, -22, nz, "Soil_Hive_Brick")
        set_block(nx, -21, nz, "Soil_Pebbles")
        set_block(nx, -18, nz, "Plant_Roots_Cave")

    # =========================================================================
    # 7. EXPORTATION DES BLOCS
    # =========================================================================
    blocks = [
        {"name": name, "x": x, "y": y, "z": z}
        for (x, y, z), name in voxels.items()
    ]

    # =========================================================================
    # 8. ENTITÉS & SPAWN MARKERS OFFICIELS ECS (Hytale v0.7.5)
    # =========================================================================
    entities = [
        # REINE (Sur le trône surélevé du Sanctuaire Royal)
        {
            "Components": {
                "Nameplate": {"Text": "Ant_Queen"},
                "HiddenFromAdventurePlayer": {},
                "SpawnMarkerComponent": {
                    "SpawnMarker": "Ant_Queen",
                    "RespawnTime": 0.0,
                    "SpawnCount": 0,
                    "NPCReferences": [],
                    "PersistedFlock": {},
                    "SpawnPosition": {"X": 0.0, "Y": 0.0, "Z": 0.0}
                },
                "Transform": {
                    "Position": {"X": 0.5, "Y": -20.0, "Z": 0.5},
                    "Rotation": {"Pitch": 0.0, "Yaw": 0.0, "Roll": 0.0}
                },
                "HeadRotation": {
                    "Rotation": {"Pitch": 0.0, "Yaw": 0.0, "Roll": 0.0}
                },
                "Model": {
                    "Model": {"Id": "NPC_Spawn_Marker", "Scale": 1.0, "Static": False}
                }
            }
        },
        # SOLDAT 1 (Garde à l'entrée de la Galerie Supérieure)
        {
            "Components": {
                "Nameplate": {"Text": "Ant_Soldier"},
                "HiddenFromAdventurePlayer": {},
                "SpawnMarkerComponent": {
                    "SpawnMarker": "Ant_Soldier",
                    "RespawnTime": 0.0,
                    "SpawnCount": 0,
                    "NPCReferences": [],
                    "PersistedFlock": {},
                    "SpawnPosition": {"X": 0.0, "Y": 0.0, "Z": 0.0}
                },
                "Transform": {
                    "Position": {"X": -3.0, "Y": -5.0, "Z": 0.0},
                    "Rotation": {"Pitch": 0.0, "Yaw": 1.57, "Roll": 0.0}
                },
                "HeadRotation": {
                    "Rotation": {"Pitch": 0.0, "Yaw": 1.57, "Roll": 0.0}
                },
                "Model": {
                    "Model": {"Id": "NPC_Spawn_Marker", "Scale": 1.0, "Static": False}
                }
            }
        },
        # SOLDAT 2 (Sentinelle à la porte du Sanctuaire Royal)
        {
            "Components": {
                "Nameplate": {"Text": "Ant_Soldier"},
                "HiddenFromAdventurePlayer": {},
                "SpawnMarkerComponent": {
                    "SpawnMarker": "Ant_Soldier",
                    "RespawnTime": 0.0,
                    "SpawnCount": 0,
                    "NPCReferences": [],
                    "PersistedFlock": {},
                    "SpawnPosition": {"X": 0.0, "Y": 0.0, "Z": 0.0}
                },
                "Transform": {
                    "Position": {"X": 0.0, "Y": -22.0, "Z": -4.0},
                    "Rotation": {"Pitch": 0.0, "Yaw": 0.0, "Roll": 0.0}
                },
                "HeadRotation": {
                    "Rotation": {"Pitch": 0.0, "Yaw": 0.0, "Roll": 0.0}
                },
                "Model": {
                    "Model": {"Id": "NPC_Spawn_Marker", "Scale": 1.0, "Static": False}
                }
            }
        },
        # OUVRIÈRE 1 (Dans le Grand Grenier de stockage)
        {
            "Components": {
                "Nameplate": {"Text": "Ant_Worker"},
                "HiddenFromAdventurePlayer": {},
                "SpawnMarkerComponent": {
                    "SpawnMarker": "Ant_Worker",
                    "RespawnTime": 0.0,
                    "SpawnCount": 0,
                    "NPCReferences": [],
                    "PersistedFlock": {},
                    "SpawnPosition": {"X": 0.0, "Y": 0.0, "Z": 0.0}
                },
                "Transform": {
                    "Position": {"X": 10.0, "Y": -13.0, "Z": 0.0},
                    "Rotation": {"Pitch": 0.0, "Yaw": 0.0, "Roll": 0.0}
                },
                "HeadRotation": {
                    "Rotation": {"Pitch": 0.0, "Yaw": 0.0, "Roll": 0.0}
                },
                "Model": {
                    "Model": {"Id": "NPC_Spawn_Marker", "Scale": 1.0, "Static": False}
                }
            }
        },
        # OUVRIÈRE 2 (Près de la rampe de surface)
        {
            "Components": {
                "Nameplate": {"Text": "Ant_Worker"},
                "HiddenFromAdventurePlayer": {},
                "SpawnMarkerComponent": {
                    "SpawnMarker": "Ant_Worker",
                    "RespawnTime": 0.0,
                    "SpawnCount": 0,
                    "NPCReferences": [],
                    "PersistedFlock": {},
                    "SpawnPosition": {"X": 0.0, "Y": 0.0, "Z": 0.0}
                },
                "Transform": {
                    "Position": {"X": 0.0, "Y": -5.0, "Z": 2.0},
                    "Rotation": {"Pitch": 0.0, "Yaw": 3.14, "Roll": 0.0}
                },
                "HeadRotation": {
                    "Rotation": {"Pitch": 0.0, "Yaw": 3.14, "Roll": 0.0}
                },
                "Model": {
                    "Model": {"Id": "NPC_Spawn_Marker", "Scale": 1.0, "Static": False}
                }
            }
        }
    ]

    return {
        "version": 8,
        "blockIdVersion": 11,
        "anchorX": 0,
        "anchorY": 0,
        "anchorZ": 0,
        "blocks": blocks,
        "entities": entities
    }

def main():
    prefab = generate_anthill()
    blocks = prefab["blocks"]
    entities = prefab["entities"]

    solid_count = sum(1 for b in blocks if b["name"] != "Empty")
    empty_count = sum(1 for b in blocks if b["name"] == "Empty")
    
    print(f"Total Blocks: {len(blocks)} ({solid_count} solides, {empty_count} cavités d'air Empty)")
    print(f"Total Pre-anchored Entities: {len(entities)}")

    target_paths = [
        r"c:\Users\badro\Documents\NightTales\MonsterAndAlgorithms\mods\ant_colony\Server\Prefabs\Anthill_Nest.prefab.json",
        r"c:\Users\badro\Documents\NightTales\MonsterAndAlgorithms\mods\ant_colony\Server\Prefabs\Structures\Anthill\Anthill_Nest.prefab.json",
        os.path.expandvars(r"%APPDATA%\Hytale\UserData\Mods\ant-colony\Server\Prefabs\Anthill_Nest.prefab.json"),
        os.path.expandvars(r"%APPDATA%\Hytale\UserData\Mods\ant-colony\Server\Prefabs\Structures\Anthill\Anthill_Nest.prefab.json"),
        os.path.expandvars(r"%APPDATA%\Hytale\UserData\Saves\test2\prefabs\Anthill_Nest.prefab.json"),
        os.path.expandvars(r"%APPDATA%\Hytale\UserData\prefabs\Anthill_Nest.prefab.json"),
        os.path.expandvars(r"%APPDATA%\Hytale\install\release\package\game\latest\Server\prefabs\Anthill_Nest.prefab.json")
    ]

    json_text = json.dumps(prefab, indent=2)

    for p in target_paths:
        target_file = Path(p)
        target_file.parent.mkdir(parents=True, exist_ok=True)
        with open(target_file, "w", encoding="utf-8") as f:
            f.write(json_text)
        print(f"[OK] Successfully wrote prefab to: {target_file}")

if __name__ == "__main__":
    main()
