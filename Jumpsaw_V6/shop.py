import pygame
from constantes import LARGEUR, HAUTEUR, COULEUR_TEXTE, COULEUR_BOUTON, COULEUR_BOUTON_SURVOL
from stats import CATALOGUE_STATS, CATALOGUE_OBJETS


class Shop:
    def __init__(self, etat):
        self.etat = etat
        self.police_titre = pygame.font.Font(None, 32)
        self.police = pygame.font.Font(None, 24)
        self.police_petite = pygame.font.Font(None, 19)

        self.onglet = "stats"  # "stats" ou "objets"
        self.message = "Clique sur un objet en haut pour l'activer !"

        # Rectangles des emplacements d'inventaire (en haut)
        self.rects_inventaire = []
        largeur_slot = 82
        espacement = 12
        total_w = 4 * largeur_slot + 3 * espacement
        x_depart = (LARGEUR - total_w) // 2
        for i in range(4):
            self.rects_inventaire.append(pygame.Rect(x_depart + i * (largeur_slot + espacement), 85, largeur_slot, 55))

        # Onglets
        self.rect_onglet_stats = pygame.Rect(20, 165, (LARGEUR - 50) // 2, 36)
        self.rect_onglet_objets = pygame.Rect(30 + (LARGEUR - 50) // 2, 165, (LARGEUR - 50) // 2, 36)

        # Bouton retour
        self.rect_retour = pygame.Rect(LARGEUR // 2 - 80, HAUTEUR - 55, 160, 40)

    def _get_cartes_boutique(self):
        """Génère dynamiquement les rectangles des articles de l'onglet actif."""
        cartes = []
        y = 215
        catalogue = CATALOGUE_STATS if self.onglet == "stats" else CATALOGUE_OBJETS
        for cle, info in catalogue.items():
            rect = pygame.Rect(20, y, LARGEUR - 40, 72)
            cartes.append((cle, info, rect))
            y += 82
        return cartes

    def gerer_evenement(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            pos = event.pos

            # 1. Clic sur le bouton Retour
            if self.rect_retour.collidepoint(pos):
                return "menu"

            # 2. Changement d'onglet
            if self.rect_onglet_stats.collidepoint(pos):
                self.onglet = "stats"
                return None
            if self.rect_onglet_objets.collidepoint(pos):
                self.onglet = "objets"
                return None

            # 3. Clic sur un objet de l'inventaire en haut -> suppression + activation
            for i, rect in enumerate(self.rects_inventaire):
                if rect.collidepoint(pos) and i < len(self.etat.stats.inventaire):
                    cle_activee = self.etat.stats.utiliser_objet(i)
                    if cle_activee:
                        nom = CATALOGUE_OBJETS[cle_activee]["nom"]
                        self.message = f"Pouvoir activé : {nom} !"
                    return None

            # 4. Achat dans le catalogue
            for cle, info, rect in self._get_cartes_boutique():
                if rect.collidepoint(pos):
                    if self.onglet == "stats":
                        if self.etat.stats.niveaux[cle] >= info["max"]:
                            self.message = "Niveau maximum atteint !"
                        elif self.etat.stats.ameliorer_stat(cle, self.etat):
                            self.message = f"{info['nom']} amélioré !"
                        else:
                            self.message = "Pas assez d'argent !"
                    else:
                        if len(self.etat.stats.inventaire) >= self.etat.stats.MAX_INVENTAIRE:
                            self.message = "Inventaire plein (clique en haut) !"
                        elif self.etat.stats.acheter_objet(cle, self.etat):
                            self.message = f"{info['nom']} ajouté en haut !"
                        else:
                            self.message = "Pas assez d'argent !"
                    return None
        return None

    def mettre_a_jour(self):
        pass

    def dessiner(self, surface):
        souris = pygame.mouse.get_pos()
        stats = self.etat.stats

        # En-tête : Argent et titre
        txt_argent = self.police_titre.render(f"BOUTIQUE   |   {self.etat.money} $", True, COULEUR_TEXTE)
        surface.blit(txt_argent, (20, 20))

        # Sous-titre inventaire
        lbl_inv = self.police_petite.render("Inventaire (cliquer pour activer avant de jouer) :", True, (200, 220, 255))
        surface.blit(lbl_inv, (20, 62))

        # 4 emplacements d'inventaire en haut
        for i, rect in enumerate(self.rects_inventaire):
            pygame.draw.rect(surface, (20, 20, 45), rect, border_radius=8)
            pygame.draw.rect(surface, (100, 140, 200), rect, 2, border_radius=8)

            if i < len(stats.inventaire):
                cle = stats.inventaire[i]
                obj = CATALOGUE_OBJETS[cle]
                couleur = obj["couleur"]
                if rect.collidepoint(souris):
                    pygame.draw.rect(surface, (60, 60, 110), rect, border_radius=8)
                pygame.draw.rect(surface, couleur, rect, 2, border_radius=8)
                txt_code = self.police.render(obj["code"], True, couleur)
                surface.blit(txt_code, txt_code.get_rect(center=rect.center))
            else:
                txt_vide = self.police_petite.render("Vide", True, (90, 90, 120))
                surface.blit(txt_vide, txt_vide.get_rect(center=rect.center))

        # Affichage des pouvoirs déjà activés
        if stats.pouvoirs_actifs:
            noms_actifs = [CATALOGUE_OBJETS[c]["code"] for c in stats.pouvoirs_actifs]
            txt_actifs = self.police_petite.render("Actifs : " + ", ".join(noms_actifs), True, (120, 255, 150))
            surface.blit(txt_actifs, (20, 145))

        # Onglets
        for rect, label, mode in [(self.rect_onglet_stats, "Capacités (Stats)", "stats"),
                                  (self.rect_onglet_objets, "Objets (Pouvoirs)", "objets")]:
            actif = (self.onglet == mode)
            coul = COULEUR_BOUTON_SURVOL if actif else COULEUR_BOUTON
            pygame.draw.rect(surface, coul, rect, border_radius=8)
            if actif:
                pygame.draw.rect(surface, COULEUR_TEXTE, rect, 2, border_radius=8)
            t = self.police.render(label, True, COULEUR_TEXTE)
            surface.blit(t, t.get_rect(center=rect.center))

        # Cartes d'achat
        for cle, info, rect in self._get_cartes_boutique():
            survol = rect.collidepoint(souris)
            pygame.draw.rect(surface, COULEUR_BOUTON_SURVOL if survol else COULEUR_BOUTON, rect, border_radius=10)
            pygame.draw.rect(surface, (80, 100, 180), rect, 1, border_radius=10)

            if self.onglet == "stats":
                niv = stats.niveaux[cle]
                niv_max = info["max"]
                titre = f"{info['nom']} (Niv. {niv}/{niv_max})"
                prix_txt = "MAX" if niv >= niv_max else f"{stats.prix_stat(cle)} $"
            else:
                titre = info["nom"]
                prix_txt = f"{info['prix']} $"

            surface.blit(self.police.render(titre, True, COULEUR_TEXTE), (rect.x + 12, rect.y + 10))
            surface.blit(self.police_petite.render(info["desc"], True, (190, 200, 220)), (rect.x + 12, rect.y + 40))

            txt_prix = self.police_titre.render(prix_txt, True, (255, 220, 80))
            surface.blit(txt_prix, txt_prix.get_rect(midright=(rect.right - 15, rect.centery)))

        # Message de retour d'action
        msg_surf = self.police_petite.render(self.message, True, (255, 230, 150))
        surface.blit(msg_surf, msg_surf.get_rect(center=(LARGEUR // 2, HAUTEUR - 75)))

        # Bouton Retour
        coul_retour = COULEUR_BOUTON_SURVOL if self.rect_retour.collidepoint(souris) else COULEUR_BOUTON
        pygame.draw.rect(surface, coul_retour, self.rect_retour, border_radius=8)
        txt_ret = self.police.render("Retour Menu", True, COULEUR_TEXTE)
        surface.blit(txt_ret, txt_ret.get_rect(center=self.rect_retour.center))