import math
import pygame
from src.core.constantes import (
    COULEUR_TEXTE,
    LARGEUR,
    HAUTEUR,
    COULEUR_BOUTON,
    COULEUR_BOUTON_SURVOL,
)
from src.core.ressources import charger_image
from src.core.police import police_pixel

TITRE_IMAGE = "titre.png"
BOB_AMPLITUDE = 6
BOB_PERIODE = 2.4
TILT_MAX = 4
TILT_PERIODE = 3.1


class Menu:
    def __init__(self, etat):
        self.etat = etat
        self.police = police_pixel(28)
        self.police_popup = police_pixel(24)
        self.police_petite = police_pixel(19)

        self.titre = self.charger_titre()
        self.titre_rect = self.titre.get_rect(midtop=(LARGEUR // 2, int(HAUTEUR * 0.09)))

        self.boutons = []
        y = self.titre_rect.bottom + int(HAUTEUR * 0.04)
        ecart = int(HAUTEUR * 0.03)
        for action, nom in [
            ("continuer", "menu_continue.png"),
            ("nouvelle_partie", "menu_ng.png"),
            ("shop", "menu_shop.png"),
            ("quitter", "menu_exit.png"),
        ]:
            image = self.redimensionner(charger_image(nom))
            survol = image.copy()
            survol.fill((50, 50, 50), special_flags=pygame.BLEND_RGB_ADD)
            rect = image.get_rect(midtop=(LARGEUR // 2, y))
            self.boutons.append((action, image, survol, rect))
            y = rect.bottom + ecart

        self.confirmation_ng = False
        self.rect_popup = pygame.Rect(LARGEUR // 2 - 170, HAUTEUR // 2 - 85, 340, 170)
        self.rect_oui = pygame.Rect(self.rect_popup.left + 25, self.rect_popup.bottom - 55, 130, 38)
        self.rect_non = pygame.Rect(self.rect_popup.right - 155, self.rect_popup.bottom - 55, 130, 38)
        self.voile = pygame.Surface((LARGEUR, HAUTEUR), pygame.SRCALPHA)
        self.voile.fill((0, 0, 0, 165))

    def charger_titre(self):
        image = charger_image(TITRE_IMAGE)
        w, h = image.get_size()
        echelle = max(1, int(LARGEUR * 0.65) // max(1, w))
        return pygame.transform.scale(image, (w * echelle, h * echelle))

    def dessiner_titre(self, surface):
        t = pygame.time.get_ticks() / 1000
        decalage = BOB_AMPLITUDE * math.sin(t * 2 * math.pi / BOB_PERIODE)
        angle = TILT_MAX * math.sin(t * 2 * math.pi / TILT_PERIODE)
        image = pygame.transform.rotate(self.titre, angle)
        centre = (self.titre_rect.centerx, self.titre_rect.centery + decalage)
        surface.blit(image, image.get_rect(center=centre))

    def redimensionner(self, image):
        w, h = image.get_size()
        largeur = int(LARGEUR * 0.6)
        hauteur = int(largeur * h / max(1, w))
        hauteur_max = int(HAUTEUR * 0.12)
        if hauteur > hauteur_max:
            hauteur = hauteur_max
            largeur = int(hauteur * w / max(1, h))
        redim = pygame.transform.smoothscale if largeur < w else pygame.transform.scale
        return redim(image, (largeur, hauteur))

    def gerer_evenement(self, event):
        if self.confirmation_ng:
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                self.confirmation_ng = False
                return None
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if self.rect_oui.collidepoint(event.pos):
                    self.confirmation_ng = False
                    return "nouvelle_partie"
                if self.rect_non.collidepoint(event.pos) or not self.rect_popup.collidepoint(event.pos):
                    self.confirmation_ng = False
                    return None
            return None

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for action, _, _, rect in self.boutons:
                if rect.collidepoint(event.pos):
                    if action == "nouvelle_partie":
                        self.confirmation_ng = True
                        return None
                    return action
        return None

    def mettre_a_jour(self):
        pass

    def dessiner(self, surface):
        souris_pos = pygame.mouse.get_pos()

        e = self.etat
        info = f"Argent : {e.money} $   |   Max : {e.score}"
        surface.blit(self.police.render(info, True, COULEUR_TEXTE), (20, 20))

        self.dessiner_titre(surface)

        for _, image, survol, rect in self.boutons:
            survole = not self.confirmation_ng and rect.collidepoint(souris_pos)
            surface.blit(survol if survole else image, rect)

        if self.confirmation_ng:
            surface.blit(self.voile, (0, 0))
            pygame.draw.rect(surface, (20, 18, 52), self.rect_popup, border_radius=12)
            pygame.draw.rect(surface, COULEUR_TEXTE, self.rect_popup, 2, border_radius=12)

            t1 = self.police_popup.render("Nouvelle partie ?", True, (255, 220, 80))
            t2 = self.police_petite.render("Tout ton progrès sera effacé", True, COULEUR_TEXTE)
            t3 = self.police_petite.render("(argent, score, stats, objets).", True, (200, 215, 235))
            surface.blit(t1, t1.get_rect(centerx=self.rect_popup.centerx, top=self.rect_popup.top + 18))
            surface.blit(t2, t2.get_rect(centerx=self.rect_popup.centerx, top=self.rect_popup.top + 54))
            surface.blit(t3, t3.get_rect(centerx=self.rect_popup.centerx, top=self.rect_popup.top + 78))

            coul_oui = (210, 55, 55) if self.rect_oui.collidepoint(souris_pos) else (160, 40, 40)
            coul_non = COULEUR_BOUTON_SURVOL if self.rect_non.collidepoint(souris_pos) else COULEUR_BOUTON
            pygame.draw.rect(surface, coul_oui, self.rect_oui, border_radius=8)
            pygame.draw.rect(surface, coul_non, self.rect_non, border_radius=8)

            txt_oui = self.police_popup.render("Effacer", True, (255, 255, 255))
            txt_non = self.police_popup.render("Annuler", True, COULEUR_TEXTE)
            surface.blit(txt_oui, txt_oui.get_rect(center=self.rect_oui.center))
            surface.blit(txt_non, txt_non.get_rect(center=self.rect_non.center))
