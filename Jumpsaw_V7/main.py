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

etat = Etat(money=0, score=0, quota=0)  # charge sauvegarde.json s'il existe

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
                if ecrans["menu"].confirmation_ng:
                    ecrans["menu"].confirmation_ng = False
                    continue
                quitter()
            etat.sauvegarder()
            actuel = "menu"
            continue

        action = ecrans[actuel].gerer_evenement(event)
        if action == "quitter":
            quitter()
        elif action == "nouvelle_partie":
            # New Game confirmé : efface la sauvegarde et repart à zéro
            etat.reinitialiser()
            ecrans["jeu"].reinitialiser()
            actuel = "jeu"
        elif action == "continuer":
            # Continue = reprend la partie en cours, ou relance une partie avec le progrès actuel
            if ecrans["jeu"].perdu:
                ecrans["jeu"].reinitialiser()
            actuel = "jeu"
        elif action in ecrans:
            actuel = action

    ecrans[actuel].mettre_a_jour()
    fond.dessiner(ecran)
    ecrans[actuel].dessiner(ecran)
    pygame.display.flip()
    horloge.tick(FPS)
