import pygame
from src.core.constantes import FOND
from src.core.ressources import trouver_image


class Fond:
    """Arrière-plan redimensionné automatiquement aux dimensions de la fenêtre."""

    def __init__(self, nom, largeur, hauteur):
        self.image = None
        self.erreur = ""
        self.police = pygame.font.Font(None, 20)

        chemin = trouver_image(nom)
        if chemin is None:
            self.erreur = f"Fond introuvable : {nom}"
            print("[FOND]", self.erreur)
            return

        try:
            source = pygame.image.load(chemin).convert_alpha()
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
