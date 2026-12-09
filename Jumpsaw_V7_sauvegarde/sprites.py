import os
import pygame

# Les images sont cherchées dans le dossier "assets", situé à côté de ce fichier.
DOSSIER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
_cache = {}


def charger(nom, echelle=1):
    """Charge une image une seule fois (ensuite on la réutilise).
    echelle : facteur d'agrandissement (1.6 = 60 % plus grand). L'image agrandie
    est gardée en mémoire : l'agrandissement n'est fait qu'une fois.
    À appeler APRÈS pygame.display.set_mode (nécessaire pour convert_alpha).
    Si le fichier est introuvable, on affiche un message et on utilise un
    carré rose à la place : le jeu ne plante pas."""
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
            # scale (et pas smoothscale) : garde des pixels nets, sans flou
            image = pygame.transform.scale(image, (round(w * echelle), round(h * echelle)))
        _cache[cle] = image
    return _cache[cle]
