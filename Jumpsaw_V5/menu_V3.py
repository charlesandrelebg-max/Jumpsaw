import pygame
from constantes import (COULEUR_TEXTE, COULEUR_BOUTON,
                        COULEUR_BOUTON_SURVOL, LARGEUR, HAUTEUR)


class Menu:

    def __init__(self, money, score, quota):
        self.money = money
        self.score = score
        self.quota = quota
        self.police = pygame.font.Font(None, 36)

        # Tout est calculé à partir de LARGEUR et HAUTEUR : si tu changes la
        # taille de la fenêtre dans constantes.py, les boutons suivent.
        largeur_btn = int(LARGEUR * 0.6)   # 60 % de la largeur de la fenêtre
        hauteur_btn = int(HAUTEUR * 0.07)  # 7 % de la hauteur
        ecart = int(HAUTEUR * 0.095)       # distance entre le haut de 2 boutons
        x = (LARGEUR - largeur_btn) // 2   # centrés horizontalement
        y_depart = int(HAUTEUR * 0.25)     # premier bouton à 25 % de la hauteur

        self.btn_new_game = pygame.Rect(x, y_depart, largeur_btn, hauteur_btn)
        self.btn_continue = pygame.Rect(x, y_depart + ecart, largeur_btn, hauteur_btn)
        self.btn_shop = pygame.Rect(x, y_depart + 2 * ecart, largeur_btn, hauteur_btn)
        self.btn_quit = pygame.Rect(x, y_depart + 3 * ecart, largeur_btn, hauteur_btn)

    def dessiner_bouton(self, surface, rect, texte, souris_pos):
        couleur = COULEUR_BOUTON_SURVOL if rect.collidepoint(souris_pos) else COULEUR_BOUTON
        pygame.draw.rect(surface, couleur, rect, border_radius=8)
        pygame.draw.rect(surface, COULEUR_TEXTE, rect, 2, border_radius=8)

        txt_surf = self.police.render(texte, True, COULEUR_TEXTE)
        surface.blit(txt_surf, txt_surf.get_rect(center=rect.center))

    def gerer_evenement(self, event):
        """Renvoie le nom de l'écran à ouvrir ("jeu", "arene"), "quitter", ou None."""
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.btn_new_game.collidepoint(event.pos):
                return "jeu"
            elif self.btn_continue.collidepoint(event.pos):
                return "arene"
            elif self.btn_shop.collidepoint(event.pos):
                print("Shop")
            elif self.btn_quit.collidepoint(event.pos):
                return "quitter"
        return None

    def mettre_a_jour(self):
        pass

    def dessiner(self, surface):
        souris_pos = pygame.mouse.get_pos()

        # Bandeau supérieur
        info = f"Argent : {self.money} $   |   Score : {self.score}   |   Quota : {self.quota}"
        surface.blit(self.police.render(info, True, COULEUR_TEXTE), (20, 20))

        # Boutons
        self.dessiner_bouton(surface, self.btn_new_game, "New Game", souris_pos)
        self.dessiner_bouton(surface, self.btn_continue, "Continue", souris_pos)
        self.dessiner_bouton(surface, self.btn_shop, "Shop", souris_pos)
        self.dessiner_bouton(surface, self.btn_quit, "Quitter", souris_pos)
