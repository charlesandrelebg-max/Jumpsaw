import sys
import pygame

pygame.init()

from src.core.constantes import TITRE_FENETRE, LARGEUR, HAUTEUR, FPS
from src.core.etat import Etat
from src.ui.fond import Fond
from src.ui.menu import Menu
from src.ui.shop import Shop
from src.jeu import Jeu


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
            petit = pygame.transform.scale(
                surface,
                (max(1, LARGEUR // facteur), max(1, HAUTEUR // facteur)),
            )
            surface.blit(pygame.transform.scale(petit, (LARGEUR, HAUTEUR)), (0, 0))

        self.voile.set_alpha(int(255 * intensite))
        surface.blit(self.voile, (0, 0))


def main():
    ecran = pygame.display.set_mode((LARGEUR, HAUTEUR))
    pygame.display.set_caption(TITRE_FENETRE)
    horloge = pygame.time.Clock()
    fond = Fond("Background.png", LARGEUR, HAUTEUR)

    etat = Etat(money=0, score=0, quota=0)
    ecrans = {
        "menu": Menu(etat),
        "jeu": Jeu(etat),
        "shop": Shop(etat),
    }
    actuel = "menu"
    transition = Transition()

    def aller_vers(cible, avant=None):
        def _exec():
            nonlocal actuel
            if avant is not None:
                avant()
            actuel = cible

        transition.lancer(_exec)

    def quitter():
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
                    if ecrans["menu"].confirmation_ng:
                        ecrans["menu"].confirmation_ng = False
                        continue
                    quitter()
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

        fond.dessiner(ecran)
        ecrans[actuel].dessiner(ecran)
        transition.dessiner(ecran)
        pygame.display.flip()
        horloge.tick(FPS)


if __name__ == "__main__":
    main()
