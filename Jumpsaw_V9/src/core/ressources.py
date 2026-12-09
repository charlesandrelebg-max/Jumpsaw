import os
import pygame
from src.core.constantes import DOSSIER_IMAGES

_cache_images = {}
_index_images = None


def _construire_index():
    global _index_images
    if _index_images is not None:
        return _index_images
    _index_images = {}
    if os.path.isdir(DOSSIER_IMAGES):
        for fichier in os.listdir(DOSSIER_IMAGES):
            _index_images[fichier.lower()] = os.path.join(DOSSIER_IMAGES, fichier)
    return _index_images


def trouver_image(nom):
    """Recherche une image dans assets/images sans tenir compte de la casse."""
    index = _construire_index()
    return index.get(nom.lower())


def charger_image(nom, echelle=1.0):
    """Charge et met en cache une image (avec mise à l'échelle optionnelle)."""
    cle = (nom.lower(), round(float(echelle), 4))
    if cle not in _cache_images:
        chemin = trouver_image(nom)
        if chemin is not None:
            try:
                image = pygame.image.load(chemin).convert_alpha()
            except pygame.error as e:
                print(f"[RESSOURCES] Erreur lecture image '{nom}' : {e}")
                image = _surface_secours()
        else:
            print(f"[RESSOURCES] Image introuvable : {nom}")
            image = _surface_secours()

        if echelle != 1.0:
            w, h = image.get_size()
            image = pygame.transform.scale(image, (max(1, round(w * echelle)), max(1, round(h * echelle))))
        _cache_images[cle] = image
    return _cache_images[cle]


def _surface_secours():
    surf = pygame.Surface((32, 32), pygame.SRCALPHA)
    surf.fill((255, 0, 255))
    return surf
