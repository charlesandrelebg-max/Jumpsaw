import math
import pygame
from constantes import LARGEUR, HAUTEUR, COULEUR_TEXTE
from fond import Fond
from sprites import charger
from stats import CATALOGUE_BOOSTS, CATALOGUE_GAMEPLAY
from police import police_pixel


def _icone_redim(nom, taille_max):
    img = charger(nom)
    w, h = img.get_size()
    if w == 0 or h == 0:
        return img
    echelle = min(taille_max / w, taille_max / h)
    taille = (max(1, round(w * echelle)), max(1, round(h * echelle)))
    redim = pygame.transform.smoothscale if echelle < 1 else pygame.transform.scale
    return redim(img, taille)


class Shop:
    def __init__(self, etat):
        self.etat = etat
        self.police_titre = police_pixel(24)
        self.police = police_pixel(20)
        self.police_petite = police_pixel(16)

        self.fond = Fond("shop1.png", LARGEUR, HAUTEUR)

        self.icones_boosts = {
            cle: _icone_redim(info["image"], 56)
            for cle, info in CATALOGUE_BOOSTS.items()
        }
        self.icones_gameplay = {
            cle: _icone_redim(info["image"], 84)
            for cle, info in CATALOGUE_GAMEPLAY.items()
        }
        self.selecteur = pygame.transform.scale(charger("selecteur.png"), (82, 82))

        # 3 slots du haut : uniquement les Boosts
        self.centres_boosts = [
            (round(LARGEUR * 0.16), round(HAUTEUR * 0.092)),
            (round(LARGEUR * 0.50), round(HAUTEUR * 0.092)),
            (round(LARGEUR * 0.84), round(HAUTEUR * 0.092)),
        ]
        self.rects_boosts = [
            pygame.Rect(cx - 42, cy - 42, 84, 84)
            for cx, cy in self.centres_boosts
        ]

        self.rect_panneau = pygame.Rect(
            round(LARGEUR * 0.22),
            round(HAUTEUR * 0.205),
            round(LARGEUR * 0.56),
            round(HAUTEUR * 0.245),
        )

        # Slot du bas : uniquement les Changeurs de Gameplay
        self.centre_gameplay = (round(LARGEUR * 0.50), round(HAUTEUR * 0.77))
        self.rect_gameplay = pygame.Rect(
            self.centre_gameplay[0] - 58,
            self.centre_gameplay[1] - 58,
            116,
            116,
        )

        self.rect_retour = pygame.Rect(LARGEUR // 2 - 65, HAUTEUR - 42, 130, 30)

        self.feedback = ""
        self.feedback_timer = 0

    def _set_feedback(self, texte):
        self.feedback = texte
        self.feedback_timer = 110

    def gerer_evenement(self, event):
        stats = self.etat.stats

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_r and stats.peut_reroll_shop:
                stats.renouveler_shop()
                self._set_feedback("Boutique renouvelée !")
                return None

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            pos = event.pos

            if self.rect_retour.collidepoint(pos):
                self.etat.sauvegarder()
                return "menu"

            # Clic sur les 3 boosts du haut
            for i, rect in enumerate(self.rects_boosts):
                if i < len(stats.shop_boosts) and rect.collidepoint(pos):
                    cle = stats.shop_boosts[i]
                    info = CATALOGUE_BOOSTS[cle]
                    if cle in stats.shop_boosts_achetes:
                        self._set_feedback("Déjà acheté !")
                    elif info["categorie"] == "stat" and stats.niveaux[cle] >= info["max"]:
                        self._set_feedback("Niveau MAX !")
                    elif stats.acheter_boost(cle, self.etat):
                        self.etat.sauvegarder()
                        self._set_feedback(f"{info['nom']} +1 !")
                    else:
                        self._set_feedback("Pas assez d'argent !")
                    return None

            # Clic sur le changeur de gameplay du bas
            if self.rect_gameplay.collidepoint(pos) and stats.shop_gameplay is not None:
                if stats.shop_gameplay_achete:
                    self._set_feedback("Reviens après une game !")
                elif stats.acheter_gameplay_shop(self.etat):
                    self.etat.sauvegarder()
                    nom = CATALOGUE_GAMEPLAY[stats.shop_gameplay]["nom"]
                    self._set_feedback(f"{nom} activé !")
                else:
                    self._set_feedback("Pas assez d'argent !")
                return None
        return None

    def mettre_a_jour(self):
        if self.feedback_timer > 0:
            self.feedback_timer -= 1
            if self.feedback_timer == 0:
                self.feedback = ""

    def _dessiner_lignes_panneau(self, surface, lignes):
        y = self.rect_panneau.y + 10
        for texte, police, couleur in lignes:
            surf = police.render(texte, True, couleur)
            surface.blit(surf, surf.get_rect(centerx=self.rect_panneau.centerx, top=y))
            y += surf.get_height() + 5

    def dessiner(self, surface):
        souris = pygame.mouse.get_pos()
        stats = self.etat.stats
        t = pygame.time.get_ticks() / 1000.0

        self.fond.dessiner(surface)

        survol_info = None

        # --- Dessin des 3 Boosts (Haut) ---
        for i, cle in enumerate(stats.shop_boosts):
            cx, cy = self.centres_boosts[i]
            rect = self.rects_boosts[i]
            survol = rect.collidepoint(souris)
            achetee = cle in stats.shop_boosts_achetes

            if survol:
                dy = -abs(math.sin(t * 9.5)) * 11
            else:
                dy = math.sin(t * 2.5 + i * 1.4) * 2.5

            icone = self.icones_boosts[cle]
            if achetee:
                icone = icone.copy()
                icone.set_alpha(80)
            surface.blit(icone, icone.get_rect(center=(cx, round(cy + dy))))

            if survol:
                surface.blit(self.selecteur, self.selecteur.get_rect(center=(cx, cy)))
                info = CATALOGUE_BOOSTS[cle]
                coul_titre = info.get("couleur", COULEUR_TEXTE)
                if info["categorie"] == "stat":
                    niv = stats.niveaux[cle]
                    sous_titre = f"Niveau {niv} / {info['max']}"
                    prix = "VENDU" if achetee else ("MAX" if niv >= info["max"] else f"{stats.prix_boost(cle)} $")
                else:
                    nb = stats.pouvoirs.get(cle, 0)
                    sous_titre = f"[{info.get('type', 'Boost')}] Possédé : x{nb}"
                    prix = "VENDU" if achetee else f"{stats.prix_boost(cle)} $"

                survol_info = [
                    (info["nom"], self.police_titre, coul_titre),
                    (sous_titre, self.police_petite, (150, 210, 255)),
                    (info["desc"], self.police_petite, (215, 225, 245)),
                    (prix, self.police_titre, (255, 220, 80)),
                ]

        # --- Dessin du Changeur de Gameplay (Bas) ---
        cle_gp = stats.shop_gameplay
        if cle_gp is not None:
            cx, cy = self.centre_gameplay
            survol = self.rect_gameplay.collidepoint(souris)
            achete = stats.shop_gameplay_achete

            if survol and not achete:
                dy = -abs(math.sin(t * 9.5)) * 14
            else:
                dy = math.sin(t * 2.6) * 5

            icone = self.icones_gameplay[cle_gp]
            if achete:
                icone = icone.copy()
                icone.set_alpha(70)
            surface.blit(icone, icone.get_rect(center=(cx, round(cy + dy))))

            if survol:
                info = CATALOGUE_GAMEPLAY[cle_gp]
                nb = stats.pouvoirs.get(cle_gp, 0)
                prix = "VENDU" if achete else f"{stats.prix_gameplay(cle_gp)} $"
                survol_info = [
                    (info["nom"], self.police_titre, info["couleur"]),
                    (f"[Gameplay] Possédé : x{nb}", self.police_petite, (150, 255, 180)),
                    (info["desc"], self.police_petite, (215, 225, 245)),
                    (prix, self.police_titre, (255, 220, 80)),
                ]

        # --- Panneau central ---
        if survol_info is not None:
            self._dessiner_lignes_panneau(surface, survol_info)
        elif self.feedback:
            self._dessiner_lignes_panneau(surface, [
                (f"{self.etat.money} $", self.police_titre, (255, 220, 80)),
                (self.feedback, self.police, (130, 255, 160)),
                ("Survole un objet", self.police_petite, (190, 205, 230)),
            ])
        else:
            lignes_defaut = [
                ("BOUTIQUE", self.police_titre, COULEUR_TEXTE),
                (f"Argent : {self.etat.money} $", self.police, (255, 220, 80)),
                ("Haut: Boosts | Bas: Gameplay", self.police_petite, (190, 205, 230)),
            ]
            if stats.peut_reroll_shop:
                lignes_defaut.append(("[R] Reroll boutique", self.police_petite, (130, 255, 180)))
            else:
                lignes_defaut.append(("Survole pour voir l'effet", self.police_petite, (190, 205, 230)))
            self._dessiner_lignes_panneau(surface, lignes_defaut)

        coul_ret = (255, 230, 120) if self.rect_retour.collidepoint(souris) else COULEUR_TEXTE
        txt_ret = self.police.render("< Retour (Echap)", True, coul_ret)
        surface.blit(txt_ret, txt_ret.get_rect(center=self.rect_retour.center))