import sys
import pygame

pygame.init()

from constantes import LARGEUR, HAUTEUR, FPS
from fond import FondVideo
from etat import Etat
from menu_V3 import Menu
from jeu import Jeu
from arene_V2 import Arene
from shop import Shop

ecran = pygame.display.set_mode((LARGEUR, HAUTEUR))
pygame.display.set_caption("A Slight Chance of Sawblades")
horloge = pygame.time.Clock()
fond = FondVideo("Background.mp4", LARGEUR, HAUTEUR)

etat = Etat(money=0, score=0, quota=0)  # partagé par tous les écrans

ecrans = {
    "menu": Menu(etat),
    "jeu": Jeu(etat),
    "arene": Arene(etat),
    "shop": Shop(etat),
}
actuel = "menu"

while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            if actuel == "menu":
                pygame.quit()
                sys.exit()
            actuel = "menu"
            continue

        action = ecrans[actuel].gerer_evenement(event)
        if action == "quitter":
            pygame.quit()
            sys.exit()
        elif action in ecrans:
            if action == "jeu":
                ecrans["jeu"].reinitialiser()  # New Game = partie neuve
            actuel = action

    ecrans[actuel].mettre_a_jour()
    fond.mettre_a_jour()
    fond.dessiner(ecran)
    ecrans[actuel].dessiner(ecran)
    pygame.display.flip()
    horloge.tick(FPS)
    horloge.tick(FPS)
