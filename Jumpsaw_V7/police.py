import os
import pygame
from sprites import DOSSIER

_cache_polices = {}
_fichier_ttf = None
_recherche_faite = False


def _trouver_ttf():
    global _fichier_ttf, _recherche_faite
    if _recherche_faite:
        return _fichier_ttf
    _recherche_faite = True
    if os.path.isdir(DOSSIER):
        for f in sorted(os.listdir(DOSSIER)):
            if f.lower().endswith((".ttf", ".otf")):
                _fichier_ttf = os.path.join(DOSSIER, f)
                break
    return _fichier_ttf


class PolicePixel:
    """Enveloppe autour de pygame.font.Font qui force un rendu net (sans antialiasing)."""

    def __init__(self, font):
        self._font = font

    def render(self, texte, antialias, couleur, background=None):
        if background is None:
            return self._font.render(texte, False, couleur)
        return self._font.render(texte, False, couleur, background)

    def size(self, texte):
        return self._font.size(texte)

    def get_height(self):
        return self._font.get_height()


def police_pixel(taille):
    """Renvoie une police pixel art de la taille demandée (mise en cache)."""
    if taille not in _cache_polices:
        ttf = _trouver_ttf()
        if ttf is not None:
            font = pygame.font.Font(ttf, max(8, round(taille * 0.65)))
        else:
            font = pygame.font.SysFont("couriernew,consolas,lucidaconsole,monospace",
                                       max(10, round(taille * 0.72)), bold=True)
        _cache_polices[taille] = PolicePixel(font)
    return _cache_polices[taille]
