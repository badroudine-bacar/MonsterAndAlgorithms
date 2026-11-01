# 🧠 Antigravity Workspace Guidelines — Monster & Algorithms

Ce document définit les règles, architectures et workflows persistants pour le développement de **Monster & Algorithms**.

---

## 🚀 Protocole d'Exécution Multi-Agents : Dual-Subagent Pattern

Pour toute tâche complexe (nouvelles mécaniques, exploration de code moteur, blueprints 3D/JSON, débogage lourd) :

1. **👑 Lead Orchestrator (Agent Principal)** :
   - Découpe la mission en sous-tâches atomiques.
   - Arbitre l'architecture logicielle, le lore et la cohérence de l'écosystème.
   - Synchronise et déploie les fichiers entre le repository (`mods/ant_colony/...`) et l'environnement actif (`AppData/Roaming/Hytale/UserData/Mods/...`).
   - Valide les modifications in-game avec des commandes de test concrètes.
   - Dispense la section de vulgarisation / mentorat IA (`🤖 Note d'Ingénierie IA`).

2. **⚡ Agent Scout Technique (Subagent Modèle `flash`)** :
   - Explore à haute vitesse les archives massives (`Assets.zip`), les dumps décompilés Hytale v0.7.5 et les logs d'erreurs.
   - Extrait les identifiants exacts de blocs, schémas JSON, formats `.prefab.json` et signatures ECS.
   - Évite d'encombrer le contexte principal avec des milliers de lignes brutes.

3. **🎯 Agent Architecte & Implémenteur (Subagent Modèle `pro`)** :
   - Conçoit les architectures complexes, les modèles mathématiques (ACO, PSO, Algorithmes Génétiques).
   - Génère les fichiers JSON de prefabs volumineux et le code Java robuste conforme aux interfaces Hytale.
   - Rédige et valide les scripts de voxelisation procédurale.

---

## 🛡️ Règles d'Or & Contrats de Travail

1. **Aucune Génération Visuelle Non Sollicitée (Stricte)** :
   - Ne **JAMAIS** générer d'images, de textures ou de modèles 3D synthétiques.
   - Les assets graphiques sont dessinés et modélisés à la main par l'utilisateur sur Blockbench.
2. **Sauvegarde d'Abord (Safety First)** :
   - Avant toute manipulation lourde, mise à jour ou refonte, s'assurer que les sauvegardes (`UserData/Saves`) et les mods sont sous snapshot de secours.
3. **Mise à Jour RAG Proactive** :
   - Chaque nouvelle mécanique de jeu créée ou refondue (ex: multi-conditions, prefabs, retour au nid) DOIT être ajoutée immédiatement en exemple Few-Shot dans le `SYSTEM_PROMPT` de `auto_coder.py`.
4. **Mentoring IA Systématique** :
   - Conclure chaque rapport technique par une section `## 🤖 Note d'Ingénierie IA` expliquant les concepts sous-jacents (LLMs, Stigmergie, RAG, Quantization, Multi-Agent Systems, etc.).
5. **Git Branching Strategy (Obligatoire)** :
   - `main` : Branche de production / versions stables testées in-game.
   - `develop` : Branche d'intégration active.
   - `feature/<nom-feature>` : Chaque nouvelle mécanique, refonte ou correctif lourd est développé sur sa propre branche dédiée, testé in-game, puis fusionné avec commits conventionnels (`feat:`, `fix:`, `refactor:`).
