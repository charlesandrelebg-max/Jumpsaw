import sys
import pygame

pygame.init()

from constantes import LARGEUR, HAUTEUR, FPS
from fond import Fond
from etat import Etat
from menu_V3 import Menu
from jeu import Jeu
from arene_V2 import Arene
from shop import Shop

ecran = pygame.display.set_mode((LARGEUR, HAUTEUR))
pygame.display.set_caption("A Slight Chance of Sawblades")
horloge = pygame.time.Clock()
fond = Fond("Background.png", LARGEUR, HAUTEUR)

<<<<<<< HEAD
etat = Etat(money=0, score=0, quota=2000)  # charge sauvegarde.json s'il existe
=======
etat = Etat(money=0, score=0, quota=0)  # partagé par tous les écrans
>>>>>>> 4d15907b329293a40be8d67bdb4e79a8a03abe21

ecrans = {
    "menu": Menu(etat),
    "jeu": Jeu(etat),
    "arene": Arene(etat),
    "shop": Shop(etat),
}
actuel = "menu"


def quitter():
    etat.sauvegarder()
    pygame.quit()
    sys.exit()


while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            quitter()

        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            if actuel == "menu":
                quitter()
            etat.sauvegarder()
            actuel = "menu"
            continue

        action = ecrans[actuel].gerer_evenement(event)
        if action == "quitter":
            quitter()
        elif action == "continuer":
            # Continue = reprendre la partie là où on l'a quittée (Echap).
            # Si elle était perdue, il n'y a plus rien à reprendre : on repart à neuf.
            if ecrans["jeu"].perdu:
                ecrans["jeu"].reinitialiser()
            actuel = "jeu"
        elif action in ecrans:
            if action == "jeu":
                ecrans["jeu"].reinitialiser()  # New Game = partie neuve
            actuel = action

    ecrans[actuel].mettre_a_jour()
    fond.dessiner(ecran)
    ecrans[actuel].dessiner(ecran)
    pygame.display.flip()
    horloge.tick(FPS)
    horloge.tick(FPS)
