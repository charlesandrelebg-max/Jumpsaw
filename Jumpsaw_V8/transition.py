import math
import random
import pygame


class Transition:
    """Transition entre deux écrans, en deux temps :
      1. fermeture : l'écran actuel disparaît (fondu au noir ou dissolution en gros pixels) ;
      2. quand tout est noir, main.py change d'écran ;
      3. ouverture : le nouvel écran réapparaît.
    Dure environ 0,6 seconde au total."""

    DUREE = 18        # images par moitié (18 images = 0,3 s)
    TAILLE_BLOC = 24  # taille des "pixels" du mode "pixels"

    def __init__(self, largeur, hauteur):
        self.actif = False
        self.phase = 0      # 0 = fermeture, 1 = ouverture
        self.t = 0
        self.cible = None   # écran vers lequel on va
        self.mode = "noir"  # "noir" ou "pixels"

        self.voile = pygame.Surface((largeur, hauteur))  # grand rectangle noir
        self.voile.fill((0, 0, 0))

        T = self.TAILLE_BLOC
        colonnes = math.ceil(largeur / T)
        lignes = math.ceil(hauteur / T)
        self.blocs = [pygame.Rect(c * T, l * T, T, T)
                      for l in range(lignes) for c in range(colonnes)]
        # Chaque bloc a un "rang" entre 0 et 1 : il devient noir quand la couverture
        # dépasse son rang. En mélangeant les rangs, les blocs apparaissent au hasard.
        n = len(self.blocs)
        self.rangs = [i / n for i in range(n)]

    @property
    def en_fermeture(self):
        return self.actif and self.phase == 0

    def lancer(self, cible, mode="noir"):
        """Commence une transition vers l'écran `cible`."""
        self.actif = True
        self.phase = 0
        self.t = 0
        self.cible = cible
        self.mode = mode
        random.shuffle(self.rangs)

    def ouvrir(self, mode="noir"):
        """Seulement la 2e moitié : l'écran apparaît depuis le noir (au lancement du jeu)."""
        self.actif = True
        self.phase = 1
        self.t = 0
        self.cible = None
        self.mode = mode
        random.shuffle(self.rangs)

    def mettre_a_jour(self):
        """Renvoie l'écran vers lequel changer À L'IMAGE où tout est noir, sinon None."""
        if not self.actif:
            return None
        self.t += 1
        if self.t >= self.DUREE:
            if self.phase == 0:
                self.phase = 1
                self.t = 0
                random.shuffle(self.rangs)  # l'ouverture se fait avec un autre motif
                return self.cible
            self.actif = False
        return None

    def dessiner(self, surface):
        if not self.actif:
            return
        progres = self.t / self.DUREE
        couverture = progres if self.phase == 0 else 1 - progres  # 0 = rien, 1 = tout noir
        if self.mode == "pixels":
            for bloc, rang in zip(self.blocs, self.rangs):
                if rang < couverture:
                    surface.fill((0, 0, 0), bloc)
        else:
            lisse = couverture * couverture * (3 - 2 * couverture)  # démarre et finit en douceur
            self.voile.set_alpha(round(255 * lisse))
            surface.blit(self.voile, (0, 0))
