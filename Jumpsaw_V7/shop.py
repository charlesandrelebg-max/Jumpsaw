import math
import pygame
from constantes import LARGEUR, HAUTEUR, COULEUR_TEXTE
from fond import Fond
from sprites import charger
from stats import CATALOGUE_STATS, CATALOGUE_OBJETS


def _icone_redim(nom, taille_max):
    """Charge un sprite pixel-art et le redimensionne sans déformation."""
    img = charger(nom)
    w, h = img.get_size()
    if w == 0 or h == 0:
        return img
    echelle = min(taille_max / w, taille_max / h)
    taille = (max(1, round(w * echelle)), max(1, round(h * echelle)))
    redim = pygame.transform.smoothscale if echelle < 1 else pygame.transform.scale
    return redim(img, taille)


class Shop:
    """Boutique visuelle directement posée sur shop1.png :
    - 3 cadres en haut : 3 stats en rotation (PNG uniquement)
    - Rond bleu en bas : 1 objet pouvoir en rotation (PNG qui flotte au-dessus)
    - Panneau bleu central : affiche les infos de l'élément survolé + argent
    """

    def __init__(self, etat):
        self.etat = etat
        self.police_titre = pygame.font.Font(None, 28)
        self.police = pygame.font.Font(None, 22)
        self.police_petite = pygame.font.Font(None, 19)

        self.fond = Fond("shop1.png", LARGEUR, HAUTEUR)

        # Préchargement des PNG
        self.icones_stats = {
            cle: _icone_redim(info["image"], 56)
            for cle, info in CATALOGUE_STATS.items()
        }
        self.icones_objets = {
            cle: _icone_redim(info["image"], 84)
            for cle, info in CATALOGUE_OBJETS.items()
        }
        self.selecteur = pygame.transform.scale(charger("selecteur.png"), (82, 82))

        # Positions alignées sur shop1.png (414 x 736)
        # 3 cadres en haut (centres à 16%, 50%, 84% en X et 9.2% en Y)
        self.centres_stats = [
            (round(LARGEUR * 0.16), round(HAUTEUR * 0.092)),
            (round(LARGEUR * 0.50), round(HAUTEUR * 0.092)),
            (round(LARGEUR * 0.84), round(HAUTEUR * 0.092)),
        ]
        self.rects_stats = [
            pygame.Rect(cx - 42, cy - 42, 84, 84)
            for cx, cy in self.centres_stats
        ]

        # Panneau bleu central (entre les lanternes)
        self.rect_panneau = pygame.Rect(
            round(LARGEUR * 0.22),
            round(HAUTEUR * 0.205),
            round(LARGEUR * 0.56),
            round(HAUTEUR * 0.245),
        )

        # Rond bleu en bas : l'objet pouvoir flotte juste au-dessus
        self.centre_objet = (round(LARGEUR * 0.50), round(HAUTEUR * 0.77))
        self.rect_objet = pygame.Rect(
            self.centre_objet[0] - 58,
            self.centre_objet[1] - 58,
            116,
            116,
        )

        # Petit bouton Retour discret tout en bas
        self.rect_retour = pygame.Rect(LARGEUR // 2 - 65, HAUTEUR - 42, 130, 30)

        self.feedback = ""
        self.feedback_timer = 0

    def _set_feedback(self, texte):
        self.feedback = texte
        self.feedback_timer = 110

    def gerer_evenement(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            pos = event.pos
            stats = self.etat.stats

            if self.rect_retour.collidepoint(pos):
                self.etat.sauvegarder()
                return "menu"

            # Clic sur l'une des 3 stats en haut
            for i, rect in enumerate(self.rects_stats):
                if i < len(stats.shop_stats) and rect.collidepoint(pos):
                    cle = stats.shop_stats[i]
                    info = CATALOGUE_STATS[cle]
                    if cle in stats.shop_stats_achetees:
                        self._set_feedback("Déjà acheté !")
                    elif stats.niveaux[cle] >= info["max"]:
                        self._set_feedback("Niveau MAX !")
                    elif stats.ameliorer_stat(cle, self.etat):
                        self.etat.sauvegarder()
                        self._set_feedback(f"{info['nom']} +1 !")
                    else:
                        self._set_feedback("Pas assez d'argent !")
                    return None

            # Clic sur l'objet pouvoir sur le rond en bas
            if self.rect_objet.collidepoint(pos) and stats.shop_objet is not None:
                if stats.shop_objet_achete:
                    self._set_feedback("Reviens après une game !")
                elif stats.acheter_objet_shop(self.etat):
                    self.etat.sauvegarder()
                    nom = CATALOGUE_OBJETS[stats.shop_objet]["nom"]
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
        """Affiche des lignes centrées dans le panneau bleu central."""
        y = self.rect_panneau.y + 14
        for texte, police, couleur in lignes:
            surf = police.render(texte, True, couleur)
            surface.blit(surf, surf.get_rect(centerx=self.rect_panneau.centerx, top=y))
            y += surf.get_height() + 7

    def dessiner(self, surface):
        souris = pygame.mouse.get_pos()
        stats = self.etat.stats
        t = pygame.time.get_ticks() / 1000.0

        # 1. Fond shop1.png brut (aucun menu par-dessus)
        self.fond.dessiner(surface)

        survol_info = None

        # 2. Les 3 stats dans les cadres en haut (PNG uniquement)
        for i, cle in enumerate(stats.shop_stats):
            cx, cy = self.centres_stats[i]
            rect = self.rects_stats[i]
            survol = rect.collidepoint(souris)
            achetee = cle in stats.shop_stats_achetees

            # Flottement léger au repos, sautillement vif au survol
            if survol:
                dy = -abs(math.sin(t * 9.5)) * 11
            else:
                dy = math.sin(t * 2.5 + i * 1.4) * 2.5

            icone = self.icones_stats[cle]
            if achetee:
                icone = icone.copy()
                icone.set_alpha(80)
            surface.blit(icone, icone.get_rect(center=(cx, round(cy + dy))))

            if survol:
                surface.blit(self.selecteur, self.selecteur.get_rect(center=(cx, cy)))
                info = CATALOGUE_STATS[cle]
                niv = stats.niveaux[cle]
                prix = "VENDU" if achetee else ("MAX" if niv >= info["max"] else f"{stats.prix_stat(cle)} $")
                survol_info = [
                    (info["nom"], self.police_titre, COULEUR_TEXTE),
                    (info["desc"], self.police_petite, (215, 225, 245)),
                    (f"Niveau {niv} / {info['max']}", self.police_petite, (150, 210, 255)),
                    (prix, self.police_titre, (255, 220, 80)),
                ]

        # 3. L'objet pouvoir qui flotte au-dessus du rond bleu en bas
        cle_obj = stats.shop_objet
        if cle_obj is not None:
            cx, cy = self.centre_objet
            survol = self.rect_objet.collidepoint(souris)
            achete = stats.shop_objet_achete

            if survol and not achete:
                dy = -abs(math.sin(t * 9.5)) * 14
            else:
                dy = math.sin(t * 2.6) * 5

            icone = self.icones_objets[cle_obj]
            if achete:
                icone = icone.copy()
                icone.set_alpha(70)
            surface.blit(icone, icone.get_rect(center=(cx, round(cy + dy))))

            if survol:
                info = CATALOGUE_OBJETS[cle_obj]
                nb = stats.pouvoirs.get(cle_obj, 0)
                prix = "VENDU" if achete else f"{stats.prix_objet(cle_obj)} $"
                survol_info = [
                    (info["nom"], self.police_titre, info["couleur"]),
                    (info["desc"], self.police_petite, (215, 225, 245)),
                    (f"Possédé : x{nb}", self.police_petite, (150, 255, 180)),
                    (prix, self.police_titre, (255, 220, 80)),
                ]

        # 4. Contenu du panneau bleu central (infos survol ou état par défaut)
        if survol_info is not None:
            self._dessiner_lignes_panneau(surface, survol_info)
        elif self.feedback:
            self._dessiner_lignes_panneau(surface, [
                (f"{self.etat.money} $", self.police_titre, (255, 220, 80)),
                (self.feedback, self.police, (130, 255, 160)),
                ("Survole un objet", self.police_petite, (190, 205, 230)),
            ])
        else:
            self._dessiner_lignes_panneau(surface, [
                ("BOUTIQUE", self.police_titre, COULEUR_TEXTE),
                (f"Argent : {self.etat.money} $", self.police, (255, 220, 80)),
                ("Survole les objets", self.police_petite, (190, 205, 230)),
                ("pour voir l'effet", self.police_petite, (190, 205, 230)),
            ])

        # 5. Retour discret en bas (ou Echap)
        coul_ret = (255, 230, 120) if self.rect_retour.collidepoint(souris) else COULEUR_TEXTE
        txt_ret = self.police.render("< Retour (Echap)", True, coul_ret)
        surface.blit(txt_ret, txt_ret.get_rect(center=self.rect_retour.center))
