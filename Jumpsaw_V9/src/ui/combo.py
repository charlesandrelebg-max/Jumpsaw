import random
import pygame
from src.core.constantes import LARGEUR
from src.core.ressources import charger_image
from src.core.police import police_pixel

DUREE_COMBO = 4 * 60
PALIER = 3
MULT_MAX = 5
SEUIL_ROUGE = 3

BLEU = (80, 160, 255)
ROUGE = (255, 80, 70)


class Combo:
    def __init__(self):
        self.compteur = 0
        self.barre = 0.0
        self.secousse = 0.0
        self.police = police_pixel(30)
        self.label_bleu = self.preparer("combo_b.png")
        self.label_rouge = self.preparer("combo_r.png")

    @staticmethod
    def preparer(nom):
        image = charger_image(nom)
        w, h = image.get_size()
        echelle = max(1, round(LARGEUR * 0.2 / max(1, w)))
        return pygame.transform.scale(image, (w * echelle, h * echelle))

    @property
    def multiplicateur(self):
        return min(MULT_MAX, 1 + self.compteur // PALIER)

    def ajouter(self):
        ancien = self.multiplicateur
        self.compteur += 1
        self.barre = 1.0
        self.secousse = 6
        return ancien, self.multiplicateur

    def perdre(self):
        self.compteur = 0
        self.barre = 0.0
        self.secousse = 0.0

    def mettre_a_jour(self):
        if self.compteur == 0:
            return False
        self.secousse *= 0.8
        self.barre -= 1 / DUREE_COMBO
        if self.barre <= 0:
            self.perdre()
            return True
        return False

    def dessiner(self, surface):
        if self.compteur == 0:
            return
        rouge = self.multiplicateur >= SEUIL_ROUGE
        couleur = ROUGE if rouge else BLEU
        label = self.label_rouge if rouge else self.label_bleu

        x = 20 + round(random.uniform(-1, 1) * self.secousse)
        y = 52 + round(random.uniform(-1, 1) * self.secousse)
        cy = y + label.get_height() // 2
        surface.blit(label, (x, y))

        t_mult = self.police.render(f"x{self.multiplicateur}", True, couleur)
        t_compte = self.police.render(str(self.compteur), True, (255, 255, 255))
        fente = self.police.size("000")[0]
        debut = x + label.get_width() + 8
        surface.blit(t_compte, t_compte.get_rect(midleft=(debut, cy)))
        bx = debut + fente + 6
        fin = LARGEUR - 20 - t_mult.get_width() - 10
        cadre = pygame.Rect(bx, cy - 7, max(20, fin - bx), 14)

        pygame.draw.rect(surface, (15, 15, 35), cadre, border_radius=4)
        plein = cadre.copy()
        plein.width = round(cadre.width * max(0.0, self.barre))
        if plein.width > 0:
            alerte = self.barre < 0.25 and (pygame.time.get_ticks() // 120) % 2
            pygame.draw.rect(
                surface,
                (255, 255, 255) if alerte else couleur,
                plein,
                border_radius=4,
            )
        pygame.draw.rect(surface, (230, 240, 255), cadre, 2, border_radius=4)
        surface.blit(t_mult, t_mult.get_rect(midleft=(cadre.right + 10, cy)))
