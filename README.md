# A Slight Chance of Sawblades (`Jumpsaw`)

Jeu d'arcade pixel-art développé en **Python** avec **Pygame**, articulé autour de la survie face à des hameçons rebondissants, des filets au sol, des systèmes de combos et des combats de boss.

---

## Fonctionnalités

* **Gameplay & sensations**
  * Déplacements gauche/droite (`Flèches` ou `Q` / `D`) et sauts (`Espace`, `Flèche Haut` ou `Z`) avec saut variable selon la durée d'appui, *coyote time* et *jump buffer*.
  * Animation de *squash & stretch* (étirement au saut, écrasement à l'atterrissage) et effets visuels (particules, textes flottants, tremblements d'écran).
* **Système de combos & économie**
  * Chaîne de hameçons détruits avec barre de temps décroissante, multiplicateur progressif (`combo_b.png` / `combo_r.png`) et pièces lâchées à ramasser (`coin.png`).
  * Boutique (`shop.py`) avec améliorations de statistiques et objets pouvoirs empilables.
* **Boss & décors**
  * Affrontements contre des boss dédiés (**Le Pêcheur**, **Crabocrado**, **Murène**) avec leurs patterns et sprites associés (`pecheur_3.png`, `crabocrado.png`, `murene.png`, etc.).
  * Décors variés (`Background_clair.png`, `Background_corail.png`, `Background_epave.png`, `Background_fosse.png`, `Background_volcanique.png`).
* **Interface & confort**
  * Pause en jeu avec la touche `P`, transitions entre écrans (`transition.py`), rendu pixel-art (`police.py` / `police_pixel.py`) et écran Game Over (`game_ova.png`) avec statistiques de partie.
  * Sauvegarde automatique de la progression dans `sauvegarde.json`.

---

## Arborescence du projet

```text
Jumpsaw_V10/
├── main.py                        # Point d'entrée et boucle principale
├── constantes.py                  # Dimensions, FPS et palettes de couleurs
├── etat.py                        # État global et gestion de sauvegarde.json
├── menu_V3.py                     # Menu principal et confirmation de nouvelle partie
├── jeu.py                         # Boucle de gameplay, joueur, obstacles et game over
├── arene_V2.py                    # Mode arène / physique
├── shop.py                        # Boutique d'améliorations et d'objets
├── stats.py                       # Catalogues de stats/objets et calculs d'équilibrage
├── combo.py                       # Gestion du combo et du multiplicateur
├── boss_pecheur.py                # Boss Le Pêcheur (harpons, ancre)
├── boss_crabocrado.py             # Boss Crabocrado
├── boss_murene.py                 # Boss Murène
├── effets.py                      # Particules, textes flottants et tremblement d'écran
├── sons.py                        # Effets sonores (fichiers audio ou synthèse rétro)
├── sprites.py                     # Chargement et mise en cache des sprites (assets/)
├── fond.py                        # Gestion et redimensionnement des arrière-plans
├── police.py                      # Police pixel-art
├── police_pixel.py                # Utilitaires d'affichage pixel-art
├── transition.py                  # Transitions entre les écrans
├── sauvegarde.json                # Sauvegarde locale de la progression
├── Jumpsaw.spec                   # Configuration de build PyInstaller
├── Repartition_Taches_Jumpsaw-v4.xlsx
├── assets/                        # Sprites, fonds, icônes et sons (.png, .wav)
├── build/                         # Fichiers intermédiaires de build
└── dist/
    └── Jumpsaw.exe                # Exécutable compilé
```

---

## Installation et lancement

### Exécuter depuis les sources (Python)

1. Installe les dépendances listées dans `requirements.txt` (dont `pygame`) :
   ```bash
   pip install -r requirements.txt
   ```
2. Lance le jeu depuis la racine du projet :
   ```bash
   python main.py
   ```

### Compiler l'exécutable (`.exe`)

Le projet dispose déjà de `Jumpsaw.spec` et d'un binaire généré dans `dist/Jumpsaw.exe`. Pour recompiler avec PyInstaller :

```bash
pyinstaller Jumpsaw.spec
```
