import os
import pygame
from constantes import FOND
from sprites import DOSSIER


def _trouver(nom):
    """Cherche le fichier dans assets sans tenir compte des majuscules."""
    if not os.path.isdir(DOSSIER):
        return None
    for f in os.listdir(DOSSIER):
        if f.lower() == nom.lower():
            return f
    return None


class Fond:
    """Image d'arrière-plan. Elle est agrandie pour couvrir toute la fenêtre puis
    recadrée au centre (donc jamais déformée), UNE SEULE FOIS au démarrage :
    ensuite on ne fait que la copier à l'écran à chaque image."""

    def __init__(self, nom, largeur, hauteur):
        self.image = None
        self.erreur = ""
        self.police = pygame.font.Font(None, 20)

        fichier = _trouver(nom)
        if fichier is None:
            self.erreur = f"Fond introuvable : assets/{nom}"
            print("[FOND]", self.erreur, "| dossier cherché :", DOSSIER)
            return
        try:
            source = pygame.image.load(os.path.join(DOSSIER, fichier)).convert_alpha()
        except pygame.error as e:
            self.erreur = "Fond illisible : " + str(e)[:40]
            print("[FOND]", self.erreur)
            return

        w, h = source.get_size()
        echelle = max(largeur / w, hauteur / h)
        taille = (round(w * echelle), round(h * echelle))
        redim = pygame.transform.smoothscale if echelle < 1 else pygame.transform.scale
        source = redim(source, taille)

        self.image = pygame.Surface((largeur, hauteur))
        self.image.fill(FOND)
        self.image.blit(source, ((largeur - taille[0]) // 2, (hauteur - taille[1]) // 2))
        self.image = self.image.convert()

    def dessiner(self, surface):
        if self.image is not None:
            surface.blit(self.image, (0, 0))
        else:
            surface.fill(FOND)
            texte = self.police.render(self.erreur, True, (255, 120, 120))
            surface.blit(texte, (10, 55))
