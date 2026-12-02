import math
import pygame
from constantes import COULEUR_TEXTE, LARGEUR, HAUTEUR
from sprites import charger

TITRE_IMAGE = "titre.png"   # image du titre (128x64) dans assets
BOB_AMPLITUDE = 6           # le titre monte et descend de +/- 6 pixels
BOB_PERIODE = 2.4           # secondes pour un aller-retour vertical
TILT_MAX = 4                # le titre penche de +/- 4 degrés
TILT_PERIODE = 3.1          # secondes pour un aller-retour d'inclinaison


class Menu:

    def __init__(self, etat):
        self.etat = etat
        self.police = pygame.font.Font(None, 36)

        # Titre : juste sous le bandeau du haut, les boutons viennent sous lui.
        self.titre = self.charger_titre()
        self.titre_rect = self.titre.get_rect(midtop=(LARGEUR // 2, int(HAUTEUR * 0.09)))

        # Un bouton = (action renvoyée, image, image survolée, rectangle).
        # Les images sont redimensionnées sans déformation, centrées, et empilées
        # avec un écart qui dépend de HAUTEUR : elles suivent la taille de la fenêtre.
        self.boutons = []
        y = self.titre_rect.bottom + int(HAUTEUR * 0.04)
        ecart = int(HAUTEUR * 0.03)
        for action, nom in [("jeu", "menu_ng.png"),
                            ("continuer", "menu_continue.png"),
                            ("shop", "menu_shop.png"),
                            ("quitter", "menu_exit.png")]:
            image = self.redimensionner(charger(nom))
            survol = image.copy()
            survol.fill((50, 50, 50), special_flags=pygame.BLEND_RGB_ADD)  # plus clair
            rect = image.get_rect(midtop=(LARGEUR // 2, y))
            self.boutons.append((action, image, survol, rect))
            y = rect.bottom + ecart

    def charger_titre(self):
        image = charger(TITRE_IMAGE)
        w, h = image.get_size()
        # Agrandissement ENTIER (x2, x3...) pour garder des pixels nets :
        # on prend le plus grand qui reste sous 65 % de la largeur de la fenêtre.
        echelle = max(1, int(LARGEUR * 0.65) // w)
        return pygame.transform.scale(image, (w * echelle, h * echelle))

    def dessiner_titre(self, surface):
        t = pygame.time.get_ticks() / 1000  # temps en secondes
        # "bob" : monte et descend ; "tilt" : penche à gauche puis à droite.
        # Les deux périodes sont différentes pour que le mouvement ne soit pas trop mécanique.
        decalage = BOB_AMPLITUDE * math.sin(t * 2 * math.pi / BOB_PERIODE)
        angle = TILT_MAX * math.sin(t * 2 * math.pi / TILT_PERIODE)
        # Pour un rendu plus lisse (mais moins "pixel") : rotozoom(self.titre, angle, 1)
        image = pygame.transform.rotate(self.titre, angle)
        centre = (self.titre_rect.centerx, self.titre_rect.centery + decalage)
        surface.blit(image, image.get_rect(center=centre))

    def redimensionner(self, image):
        w, h = image.get_size()
        largeur = int(LARGEUR * 0.6)          # 60 % de la largeur de la fenêtre
        hauteur = int(largeur * h / w)        # même proportions que l'image
        hauteur_max = int(HAUTEUR * 0.12)
        if hauteur > hauteur_max:             # image très haute : on limite pour
            hauteur = hauteur_max             # que les 4 boutons tiennent à l'écran
            largeur = int(hauteur * w / h)
        # smoothscale pour réduire, scale (pixels nets) pour agrandir
        redim = pygame.transform.smoothscale if largeur < w else pygame.transform.scale
        return redim(image, (largeur, hauteur))

    def gerer_evenement(self, event):
<<<<<<< HEAD
        """Renvoie "jeu" (nouvelle partie), "continuer", "quitter", ou None."""
=======
        """Renvoie le nom de l'écran à ouvrir ("jeu", "arene", "shop"), "quitter", ou None."""
>>>>>>> 4d15907b329293a40be8d67bdb4e79a8a03abe21
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for action, _, _, rect in self.boutons:
                if rect.collidepoint(event.pos):
                    return action
        return None

    def mettre_a_jour(self):
        pass

    def dessiner(self, surface):
        souris_pos = pygame.mouse.get_pos()

        # Bandeau supérieur
        e = self.etat
        info = f"Argent : {e.money} $   |   Score : {e.score}   |   Quota : {e.quota}"
        surface.blit(self.police.render(info, True, COULEUR_TEXTE), (20, 20))

        self.dessiner_titre(surface)

        # Boutons
        for _, image, survol, rect in self.boutons:
            surface.blit(survol if rect.collidepoint(souris_pos) else image, rect)