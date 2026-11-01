# 🧠 Protocole Multi-Agents : Dual-Subagent Pattern (Monster & Algorithms)

Ce document formalise la méthode de travail par décomposition multi-agents adoptée avec succès sur le projet **Monster & Algorithms**. 

---

## 🏗️ Architecture du Trio d'Agents

```mermaid
flowchart TD
    Lead["👑 Agent Principal (Lead Orchestrator)<br/>- Supervision de mission<br/>- Arbitrage architectural & Lore<br/>- Validation & déploiement in-game<br/>- Mentoring IA pour l'utilisateur"]
    
    Sub1["⚡ Agent 1 : Scout Technique (Modèle Flash)<br/>- Exploration rapide de l'archive Assets.zip<br/>- Cartographie des JSON et schémas Hytale<br/>- Désassemblage ciblé de bytecode Java<br/>- Diagnostic temps réel des logs"]
    
    Sub2["🎯 Agent 2 : Architecte & Implémenteur (Modèle Pro)<br/>- Conception des blueprints 3D<br/>- Génération de code Java / Prefab JSON robuste<br/>- Modélisation mathématique (ACO, GA, PSO)<br/>- Respect strict des contrats d'interface"]

    Lead --> Sub1
    Lead --> Sub2
    Sub1 -.->|Rapports techniques rapides| Lead
    Sub2 -.->|Blueprints & Code finalisé| Lead
```

---

## 📋 Responsabilités & Flux d'Exécution

### 1. Agent 1 (Flash) : Le "Scout" Rapide & Léger
- **Rôle :** `Asset & Schema Explorer`
- **Capacités :** Analyse rapide de gros volumes de fichiers (`Assets.zip`, logs serveurs, configurations Hytale v0.7.5).
- **Livrables :** Chemins exacts de fichiers de référence, clés JSON valides, noms d'interfaces Java requis, constantes du moteur.

### 2. Agent 2 (Pro) : Le "Spécialiste" Raisonnement Profond
- **Rôle :** `System & Architecture Engineer`
- **Capacités :** Synthèse complexe, génération de structures de données complètes, équations d'optimisation et respect strict du lore.
- **Livrables :** Prefabs `.json`, classes Java ECS, algorithmes métaheuristiques documentés.

### 3. Agent Principal (Lead) : Le "Garant & Validateur"
- **Rôle :** `Lead Orchestrator & Integrator`
- **Capacités :** 
  - Découpage des besoins en sous-tâches atomiques.
  - Sauvegarde et intégrité de l'environnement de jeu.
  - Déploiement dans `%APPDATA%\Hytale\UserData\Mods` et synchronisation dans le repository `mods/ant_colony`.
  - Synthèse concise pour l'utilisateur et ajout de la note d'ingénierie IA.

---

## 🛡️ Règles d'Or du Modus Operandi

1. **Sauvegarde d'Abord (Safety First) :** Tout changement critique ou mise à jour est précédé d'un snapshot d'état des sauvegardes et du mod.
2. **Aucune Génération 3D non sollicitée :** Les modèles et textures restent sous le contrôle exclusif de l'utilisateur (Blockbench).
3. **Mise à Jour RAG Proactive :** Toute nouvelle mécanique validée est instantanément injectée dans `auto_coder.py`.
4. **Vérification In-Game Immédiate :** Chaque brique est testée par une commande concrète en jeu avant de passer à la phase suivante.
