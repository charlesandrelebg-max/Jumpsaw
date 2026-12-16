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
from sons import Musique

ecran = pygame.display.set_mode((LARGEUR, HAUTEUR))
pygame.display.set_caption("A Slight Chance of Sawblades")
horloge = pygame.time.Clock()
fond = Fond("Background_clair.png", LARGEUR, HAUTEUR)
musique = Musique(volume=0.45)

etat = Etat(money=0, score=0, quota=0)

ecrans = {
    "menu": Menu(etat),
    "jeu": Jeu(etat),
    "arene": Arene(etat),
    "shop": Shop(etat),
}
actuel = "menu"


class Transition:
    DUREE_PHASE = 14

    def __init__(self):
        self.phase = 0
        self.timer = 0
        self.callback = None
        self.voile = pygame.Surface((LARGEUR, HAUTEUR))
        self.voile.fill((8, 8, 18))

    @property
    def active(self):
        return self.phase != 0

    def lancer(self, callback):
        if self.active:
            return
        self.phase = 1
        self.timer = 0
        self.callback = callback

    def mettre_a_jour(self):
        if not self.active:
            return
        self.timer += 1
        if self.phase == 1 and self.timer >= self.DUREE_PHASE:
            if self.callback is not None:
                self.callback()
                self.callback = None
            self.phase = 2
            self.timer = 0
        elif self.phase == 2 and self.timer >= self.DUREE_PHASE:
            self.phase = 0
            self.timer = 0

    def dessiner(self, surface):
        if not self.active:
            return
        t = self.timer / self.DUREE_PHASE
        intensite = t if self.phase == 1 else (1.0 - t)

        facteur = max(1, int(1 + intensite * 18))
        if facteur > 1:
            petit = pygame.transform.scale(surface, (max(1, LARGEUR // facteur),
                                                     max(1, HAUTEUR // facteur)))
            surface.blit(pygame.transform.scale(petit, (LARGEUR, HAUTEUR)), (0, 0))

        self.voile.set_alpha(int(255 * intensite))
        surface.blit(self.voile, (0, 0))


transition = Transition()


def aller_vers(cible, avant=None):
    def _exec():
        global actuel
        if avant is not None:
            avant()
        actuel = cible
    transition.lancer(_exec)


def piste_musique():
    """Choisit la piste selon l'écran et la présence d'un boss."""
    if actuel == "jeu":
        return "boss" if ecrans["jeu"].boss is not None else "game"
    if actuel == "arene":
        return "game"
    return "lobby"


def quitter():
    musique.arreter(fondu=False)
    etat.sauvegarder()
    pygame.quit()
    sys.exit()


while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            quitter()

        if transition.active:
            continue

        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            if actuel == "menu":
                if ecrans["menu"].afficher_classement:
                    ecrans["menu"].afficher_classement = False
                    continue
                if ecrans["menu"].confirmation_ng:
                    ecrans["menu"].confirmation_ng = False
                    continue
                quitter()
            if actuel == "jeu" and ecrans["jeu"].victoire_boss_nom is not None:
                continue
            etat.sauvegarder()
            aller_vers("menu")
            continue

        action = ecrans[actuel].gerer_evenement(event)
        if action == "quitter":
            quitter()
        elif action == "nouvelle_partie":
            def _reset():
                etat.reinitialiser()
                ecrans["jeu"].reinitialiser(compter_game=True)
            aller_vers("jeu", avant=_reset)
        elif action == "continuer":
            def _cont():
                if ecrans["jeu"].perdu or etat.nb_games == 0:
                    ecrans["jeu"].reinitialiser(compter_game=True)
                ecrans["jeu"].en_pause = False
            aller_vers("jeu", avant=_cont)
        elif action in ecrans:
            aller_vers(action)

    if not transition.active:
        ecrans[actuel].mettre_a_jour()
    transition.mettre_a_jour()

    musique.jouer(piste_musique())
    musique.mettre_a_jour()

    if actuel == "menu" and ecrans["jeu"].fond_courant is not None:
        ecrans["jeu"].fond_courant.dessiner(ecran)
    else:
        fond.dessiner(ecran)
    ecrans[actuel].dessiner(ecran)
    transition.dessiner(ecran)
    pygame.display.flip()
    horloge.tick(FPS)