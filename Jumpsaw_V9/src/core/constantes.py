import os

# Chemins racine du projet
RACINE_PROJET = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DOSSIER_ASSETS = os.path.join(RACINE_PROJET, "assets")
DOSSIER_IMAGES = os.path.join(DOSSIER_ASSETS, "images")
DOSSIER_SONS = os.path.join(DOSSIER_ASSETS, "sons")
DOSSIER_DATA = os.path.join(RACINE_PROJET, "data")
FICHIER_SAUVEGARDE = os.path.join(DOSSIER_DATA, "sauvegarde.json")

# Fenêtre & affichage
TITRE_FENETRE = "Jumpsaw - A Slight Chance of Sawblades"
LARGEUR, HAUTEUR = 414, 736
FPS = 60

# Palette de couleurs
FOND = (30, 30, 60)
COULEUR_TEXTE = (185, 255, 255)
COULEUR_BOUTON = (24, 12, 91)
COULEUR_BOUTON_SURVOL = (50, 30, 150)
