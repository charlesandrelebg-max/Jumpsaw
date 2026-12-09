# Jumpsaw — A Slight Chance of Sawblades

Jeu d'arcade en Python / Pygame.

## Installation & Lancement

1. Installer Pygame :
   ```bash
   pip install -r requirements.txt
   ```
2. Lancer le jeu depuis la racine du dossier :
   ```bash
   python main.py
   ```

## Contrôles

- **Flèches Gauche / Droite** (ou **Q / D**) : Se déplacer
- **Espace / Haut / Z** : Sauter (maintenir pour sauter plus haut, double/multi-saut en l'air)
- **P** : Mettre en pause
- **R** : Rejouer après un Game Over
- **Échap** : Retour au menu / Quitter

## Structure du projet

```text
Jumpsaw/
├── main.py                  # Point d'entrée principal
├── requirements.txt         # Dépendances Python
├── README.md                # Documentation
├── assets/
│   ├── images/              # Sprites, décors et interface
│   └── sons/                # Effets sonores (.wav)
├── data/
│   └── sauvegarde.json      # Progression du joueur (argent, record, améliorations)
└── src/
    ├── jeu.py               # Boucle et logique principale du gameplay
    ├── core/
    │   ├── constantes.py    # Dimensions, chemins et palette
    │   ├── etat.py          # État global et gestion de sauvegarde
    │   ├── police.py        # Rendu police pixel-art
    │   ├── ressources.py    # Chargement et mise en cache des images
    │   ├── sons.py          # Audio et synthèse sonore
    │   └── stats.py         # Catalogue et calcul des améliorations
    ├── entites/
    │   └── boss_pecheur.py  # Boss "Le Pêcheur" et ses attaques
    └── ui/
        ├── combo.py         # Jauge et multiplicateur de combo
        ├── effets.py        # Particules, textes flottants, tremblements
        ├── fond.py          # Affichage des arrière-plans
        ├── menu.py          # Menu principal
        └── shop.py          # Boutique d'améliorations
```
