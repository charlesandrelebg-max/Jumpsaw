import pygame
from constantes import COULEUR_TEXTE, LARGEUR, HAUTEUR
from sprites import charger


class Menu:

    def __init__(self, etat):
        self.etat = etat
        self.police = pygame.font.Font(None, 36)

        # Un bouton = (action renvoyée, image, image survolée, rectangle).
        # Les images sont redimensionnées sans déformation, centrées, et empilées
        # avec un écart qui dépend de HAUTEUR : elles suivent la taille de la fenêtre.
        self.boutons = []
        y = int(HAUTEUR * 0.25)
        ecart = int(HAUTEUR * 0.03)
        for action, nom in [("jeu", "menu_ng.png"),
                            ("arene", "menu_continue.png"),
                            ("shop", "menu_shop.png"),
                            ("quitter", "menu_exit.png")]:
            image = self.redimensionner(charger(nom))
            survol = image.copy()
            survol.fill((50, 50, 50), special_flags=pygame.BLEND_RGB_ADD)  # plus clair
            rect = image.get_rect(midtop=(LARGEUR // 2, y))
            self.boutons.append((action, image, survol, rect))
            y = rect.bottom + ecart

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
        """Renvoie le nom de l'écran à ouvrir ("jeu", "arene"), "quitter", ou None."""
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for action, _, _, rect in self.boutons:
                if rect.collidepoint(event.pos):
                    if action == "shop":
                        print("Shop")  # pas encore codé
                    else:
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

        # Boutons
        for _, image, survol, rect in self.boutons:
            surface.blit(survol if rect.collidepoint(souris_pos) else image, rect)
