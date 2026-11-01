# 🐜 Bestiaire — Colonie de Fourmis (*Formicidae algorithmicus*)

> *"Aucune fourmi ne comprend la colonie. Pourtant la colonie comprend."*

---

## 📖 Description

Les **Fourmis Algorithmiques** de Hytale sont des créatures eusociales vivant en colonies
souterraines. Contrairement aux fourmis ordinaires des autres jeux, leur comportement
n'est pas scripté : il **émerge** de règles locales simples implémentées via
l'algorithme **ACO (Ant Colony Optimization)** de Marco Dorigo (1992),
enrichi d'un **moteur évolutionnaire** (Algorithmes Génétiques, Holland 1975).

---

## 🧬 Castes

| Caste | Rôle | Caractéristiques |
|-------|------|-----------------|
| 👑 **Reine** | Ponte, régulation génétique | Très grande, longévive (×3), ne combat pas |
| 🔵 **Ouvrière** | Fourragement ACO | Génotype de base, majorité de la colonie |
| 🔴 **Soldat** | Défense, combat | attackPower ×2.5, alphaSensitivity ×0.7 |
| 🟡 **Nourrice** | Soin des larves | moveSpeed ×1.3, non combattante |

---

## 🧠 Algorithme — ACO (Ant Colony Optimization)

### Principe de Stigmergie

Les fourmis communiquent **indirectement** en modifiant l'environnement via des
**phéromones**. Chaque fourmi dépose des traces chimiques sur son chemin ;
les autres fourmis suivent préférentiellement les traces les plus intenses.

### Formule de décision

$$P(i \rightarrow j) = \frac{[\tau_{ij}]^\alpha \cdot [\eta_{ij}]^\beta}{\sum_{l \in \mathcal{N}} [\tau_{il}]^\alpha \cdot [\eta_{il}]^\beta}$$

| Symbole | Signification | Valeur par défaut |
|---------|--------------|-------------------|
| τ(i,j) | Intensité de phéromone sur l'arc (i,j) | 0.1 (initial) |
| η(i,j) | Visibilité = 1/distance | - |
| α | Importance des phéromones (exploitation) | 1.0 |
| β | Importance de la visibilité (exploration) | 3.0 |
| ρ | Taux d'évaporation | 0.2 |
| Q | Constante de qualité | 100.0 |

---

## 🧬 Évolution Génétique

Le génotype de chaque fourmi encode 7 traits héréditaires :

```
[α_sens, β_sens, deposit_rate, speed, attack, size, lifespan]
   ↓        ↓         ↓           ↓       ↓      ↓       ↓
[0.5–3.0, 1.0–6.0, 0.1–2.0, 0.5–3.0, 1–10, 0.5–2.0, 0.3–2.5]
```

**Opérateurs génétiques :**
- **Mutation** : bruit gaussien N(0, 0.15²) avec taux 10%
- **Crossover** : BLX-α (α=0.3) — exploration au-delà des parents
- **Sélection** : tournoi de taille 3

---

## 🌍 Comportements en jeu

### Fourragement (WORKER)
1. La fourmi part du nid et explore via l'ACO
2. Elle trouve de la nourriture → transporte jusqu'au nid
3. Elle dépose des phéromones proportionnelles à Q/L (qualité du chemin)
4. Les chemins courts reçoivent plus de phéromones → renforcement positif

### Construction de galeries
- Les ouvrières creusent des tunnels ACO-guidés
- Les meilleures routes (plus de phéromones) sont élargies

### Guerre inter-colonies
- Les soldats patrouillent le périmètre
- Détection d'ennemis → recrutement massif (signal chimique différent)
- Phéromones d'alarme qui s'évaporent vite

### Évolution
- À chaque génération (cycle de vie complet), la reine sélectionne les meilleurs
  génotypes (fitness = nourriture collectée × efficacité de chemin × survie)
- Les œufs héritent d'un génotype crossover + muté

---

## 📊 Stats de base (WORKER, niveau 1)

| Stat | Valeur |
|------|--------|
| PV | 10 × size |
| Vitesse | 1.5 blocs/tick |
| Dommages | 3.0 |
| Durée de vie | ~1h de jeu |
| Portée de détection | 8 blocs |
| Charge max de nourriture | 5 unités |

---

## 🎨 Assets

- **Modèle** : Blockbench, format `.blockymodel`
- **Textures** : pixel art 32px, peint à la main
- **Animations** : marche (6 pattes), attaque, fourragement, mort
- **Style** : cubes stylisés, palette orange/noir/rouge selon caste

---

## 📚 Références

- Dorigo, M., & Stützle, T. (2004). *Ant Colony Optimization*. MIT Press.
- Dorigo, M. (1992). *Optimization, Learning and Natural Algorithms* (PhD thesis).
- Wilson, E.O. (1971). *The Insect Societies*. Harvard University Press.
- [EC-Bestiary — ACO](https://github.com/mikaelmello/ec-bestiary)
