import random
import pygame
from constantes import LARGEUR
from sprites import charger
from police import police_pixel

DUREE_COMBO = 4 * 60   # images pour enchaîner le hameçon suivant (4 secondes)
PALIER = 3             # +1 de multiplicateur tous les 3 hameçons détruits
MULT_MAX = 5
SEUIL_ROUGE = 3        # à partir de x3 : étiquette et barre rouges (combo_r.png)

BLEU = (80, 160, 255)
ROUGE = (255, 80, 70)


class Combo:
    """Chaîne de hameçons détruits. Chaque hameçon détruit remplit la barre ;
    la barre se vide toute seule, et si elle arrive à zéro le combo est perdu.
    Le multiplicateur augmente le score ET le nombre de pièces lâchées."""

    def __init__(self):
        self.compteur = 0
        self.barre = 0.0        # 1.0 = pleine, 0 = le combo est perdu
        self.secousse = 0.0     # petit tremblement de l'affichage quand le combo monte
        self.police = police_pixel(30)
        self.label_bleu = self.preparer("combo_b.png")
        self.label_rouge = self.preparer("combo_r.png")

    @staticmethod
    def preparer(nom):
        image = charger(nom)
        w, h = image.get_size()
        echelle = max(1, round(LARGEUR * 0.2 / w))  # entier : pixels nets
        return pygame.transform.scale(image, (w * echelle, h * echelle))

    @property
    def multiplicateur(self):
        return min(MULT_MAX, 1 + self.compteur // PALIER)

    def ajouter(self):
        """Un hameçon de plus. Renvoie (ancien multiplicateur, nouveau)."""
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
        """Renvoie True à l'image où le combo est perdu."""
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

        # numéro du combo, barre, multiplicateur : [Combo] 7 [=======   ] x3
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
            # la barre clignote en blanc quand il reste peu de temps
            alerte = self.barre < 0.25 and (pygame.time.get_ticks() // 120) % 2
            pygame.draw.rect(surface, (255, 255, 255) if alerte else couleur,
                             plein, border_radius=4)
        pygame.draw.rect(surface, (230, 240, 255), cadre, 2, border_radius=4)
        surface.blit(t_mult, t_mult.get_rect(midleft=(cadre.right + 10, cy)))
