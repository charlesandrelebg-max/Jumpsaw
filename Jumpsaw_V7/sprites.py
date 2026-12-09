import os
import pygame

# Les images sont cherchées dans le dossier "assets", situé à côté de ce fichier.
DOSSIER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
_cache = {}


def charger(nom, echelle=1):
    """Charge une image une seule fois (ensuite on la réutilise)."""
    cle = (nom, echelle)
    if cle not in _cache:
        chemin = os.path.join(DOSSIER, nom)
        try:
            image = pygame.image.load(chemin).convert_alpha()
        except (FileNotFoundError, pygame.error):
            print(f"[ATTENTION] Image introuvable : {chemin}")
            image = pygame.Surface((32, 32), pygame.SRCALPHA)
            image.fill((255, 0, 255))
        if echelle != 1:
            w, h = image.get_size()
            image = pygame.transform.scale(image, (round(w * echelle), round(h * echelle)))
        _cache[cle] = image
    return _cache[cle]
