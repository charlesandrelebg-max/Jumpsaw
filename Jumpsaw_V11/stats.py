import math
import random
from constantes import HAUTEUR

GRAVITE = 0.45

# ==========================================
# HAUT DU SHOP : BOOSTS DE STATS & CHIFFRES
# ==========================================
CATALOGUE_BOOSTS = {
    # --- Stats améliorables (4/4) ---
    "saut": {
        "categorie": "stat",
        "nom": "Hauteur de saut",
        "desc": "+8% hauteur par niveau",
        "image": "item_tongue.png",
        "prix_base": 15,
        "mult_prix": 1.6,
        "max": 5,
    },
    "vitesse": {
        "categorie": "stat",
        "nom": "Vitesse",
        "desc": "+0.35 vitesse par niveau",
        "image": "item_lunettes.png",
        "prix_base": 15,
        "mult_prix": 1.6,
        "max": 5,
    },
    "taille": {
        "categorie": "stat",
        "nom": "Taille réduite",
        "desc": "-6% taille (esquive facile)",
        "image": "item_coquillage.png",
        "prix_base": 20,
        "mult_prix": 1.65,
        "max": 4,
    },
    "aimant": {
        "categorie": "stat",
        "nom": "Portée pièces",
        "desc": "Agrandit la hitbox pièces",
        "image": "item_perle.png",
        "prix_base": 15,
        "mult_prix": 1.55,
        "max": 4,
    },

    # --- Boosts passifs / consommables chiffrés ---
    "double_score": {
        "categorie": "objet",
        "type": "Relique Boost",
        "nom": "Deck Doré",
        "desc": "+1x multiplicateur de score",
        "image": "item_deck.png",
        "couleur": (255, 180, 50),
        "prix_base": 25,
    },
    "double_pieces": {
        "categorie": "objet",
        "type": "Relique Boost",
        "nom": "Portefeuille",
        "desc": "+1 $ par pièce ramassée",
        "image": "item_portefeuille.png",
        "couleur": (255, 230, 0),
        "prix_base": 25,
    },
    "bouteille": {
        "categorie": "objet",
        "type": "Relique Boost",
        "nom": "Bouteille Protectrice",
        "desc": "+1 bouclier par partie",
        "image": "item_bouteille.png",
        "couleur": (100, 210, 255),
        "prix_base": 28,
    },
    "capsule": {
        "categorie": "objet",
        "type": "Relique Boost",
        "nom": "Capsule Temporelle",
        "desc": "+35% durée du combo",
        "image": "item_capsule.png",
        "couleur": (170, 140, 255),
        "prix_base": 18,
    },
    "corail": {
        "categorie": "objet",
        "type": "Relique Boost",
        "nom": "Corail Critique",
        "desc": "+15% chance de score crit x2",
        "image": "item_corail.png",
        "couleur": (255, 110, 140),
        "prix_base": 24,
    },
    "dechet": {
        "categorie": "objet",
        "type": "Relique Boost",
        "nom": "Recyclage Marin",
        "desc": "+1 $ par hameçon détruit",
        "image": "item_dechet.png",
        "couleur": (140, 230, 140),
        "prix_base": 22,
    },
    "evil_eye": {
        "categorie": "objet",
        "type": "Relique Boost",
        "nom": "Mauvais Oeil",
        "desc": "-12% vitesse des ennemis",
        "image": "item_evil_eye.png",
        "couleur": (190, 110, 255),
        "prix_base": 24,
    },
    "jimmy": {
        "categorie": "objet",
        "type": "Relique Boost",
        "nom": "Carte Jimmy",
        "desc": "-15% sur les prix du shop",
        "image": "item_jimmy.png",
        "couleur": (255, 190, 110),
        "prix_base": 20,
    },
    "peinture": {
        "categorie": "objet",
        "type": "Relique Boost",
        "nom": "Pot de Peinture",
        "desc": "+10 pts bonus par palier combo",
        "image": "item_peinture.png",
        "couleur": (255, 130, 210),
        "prix_base": 21,
    },
    "sac": {
        "categorie": "objet",
        "type": "Relique Boost",
        "nom": "Sac de Butin",
        "desc": "+2 pièces par explosion",
        "image": "item_sac.png",
        "couleur": (255, 200, 80),
        "prix_base": 23,
    },
    "lampe": {
        "categorie": "objet",
        "type": "Relique Boost",
        "nom": "Lampe Abyssale",
        "desc": "+35 px de rayon de lumière",
        "image": "item_lampe.png",
        "couleur": (255, 235, 120),
        "prix_base": 22,
    },
    "avocat": {
        "categorie": "objet",
        "type": "Consommable",
        "nom": "Avocat Blindé",
        "desc": "+1 bouclier supplémentaire",
        "image": "cons_avocat.png",
        "couleur": (130, 235, 110),
        "prix_base": 20,
    },
    "chips": {
        "categorie": "objet",
        "type": "Consommable",
        "nom": "Paquet de Chips",
        "desc": "+5 pts plats par hameçon",
        "image": "cons_chips.png",
        "couleur": (255, 175, 65),
        "prix_base": 20,
    },
    "pain": {
        "categorie": "objet",
        "type": "Consommable",
        "nom": "Pain Doré",
        "desc": "+1 $/10 $ en poche fin de partie",
        "image": "cons_pain.png",
        "couleur": (240, 195, 110),
        "prix_base": 18,
    },
    "serve": {
        "categorie": "objet",
        "type": "Consommable",
        "nom": "Conserve Explosive",
        "desc": "Bombes font 2 dégâts au Boss",
        "image": "cons_serve.png",
        "couleur": (255, 95, 85),
        "prix_base": 24,
    },
}

# ==========================================
# BAS DU SHOP : CHANGEURS DE GAMEPLAY
# ==========================================
CATALOGUE_GAMEPLAY = {
    "glissade": {
        "nom": "Chaussures Glisse",
        "type": "Gameplay",
        "image": "item_cs.png",
        "couleur": (120, 255, 180),
        "prix": 18,
        "desc": "Inertie et élan rapide au sol",
    },
    "cle": {
        "nom": "Clé du Marchand",
        "type": "Gameplay",
        "image": "item_cle.png",
        "couleur": (255, 215, 90),
        "prix": 20,
        "desc": "Permet de reroll le shop avec [R]",
    },
    "curedent": {
        "nom": "Cure-dent Tranchant",
        "type": "Gameplay",
        "image": "item_curedent.png",
        "couleur": (240, 220, 160),
        "prix": 26,
        "desc": "Onde destructrice à chaque saut",
    },
    "megot": {
        "nom": "Mégot Nerveux",
        "type": "Gameplay",
        "image": "item_megot.png",
        "couleur": (255, 150, 70),
        "prix": 24,
        "desc": "Dash : double-tap Q/D ou Flèches",
    },
    "paille": {
        "nom": "Paille Aimantée",
        "type": "Gameplay",
        "image": "item_paille.png",
        "couleur": (110, 240, 255),
        "prix": 22,
        "desc": "Attire magnétiquement les pièces",
    },
    "pile": {
        "nom": "Pile Survoltée",
        "type": "Gameplay",
        "image": "item_pile.png",
        "couleur": (255, 245, 90),
        "prix": 27,
        "desc": "Décharge électrique toutes les 12s",
    },
    "triple_saut": {
        "nom": "Sucette Aérienne",
        "type": "Gameplay",
        "image": "cons_sucette.png",
        "couleur": (80, 200, 255),
        "prix": 20,
        "desc": "+1 saut supplémentaire en l'air",
    },
    "petite_scie": {
        "nom": "Parasite Réducteur",
        "type": "Gameplay",
        "image": "cons_parasite.png",
        "couleur": (220, 90, 90),
        "prix": 22,
        "desc": "Transforme les hameçons en mini",
    },
    "agrume": {
        "nom": "Agrume Planeur",
        "type": "Gameplay",
        "image": "cons_agrume.png",
        "couleur": (255, 210, 60),
        "prix": 18,
        "desc": "Chute lente en maintenant Saut",
    },
}

# Listes de clés pour séparation stricte et sauvegarde
CLES_STATS = [k for k, v in CATALOGUE_BOOSTS.items() if v["categorie"] == "stat"]
CLES_POUVOIRS = (
    [k for k, v in CATALOGUE_BOOSTS.items() if v["categorie"] == "objet"]
    + list(CATALOGUE_GAMEPLAY.keys())
)


class Stats:
    def __init__(self):
        self.niveaux = {cle: 0 for cle in CLES_STATS}
        self.pouvoirs = {cle: 0 for cle in CLES_POUVOIRS}

        self.shop_boosts = []
        self.shop_boosts_achetes = set()
        self.shop_gameplay = None
        self.shop_gameplay_achete = False
        self.renouveler_shop()

    @property
    def total_objets(self):
        return sum(self.pouvoirs.values())

    @property
    def total_achats(self):
        return sum(self.niveaux.values()) + self.total_objets

    @property
    def reduction_prix_shop(self):
        nb = self.pouvoirs.get("jimmy", 0)
        return max(0.35, 0.85 ** nb) if nb > 0 else 1.0

    def renouveler_shop(self):
        # 1. Tirage des 3 Boosts (haut du shop) : exclut les stats déjà au niveau MAX
        disponibles_boosts = [
            cle for cle, info in CATALOGUE_BOOSTS.items()
            if info["categorie"] != "stat" or self.niveaux[cle] < info["max"]
        ]
        if not disponibles_boosts:
            disponibles_boosts = list(CATALOGUE_BOOSTS.keys())
        self.shop_boosts = random.sample(disponibles_boosts, min(3, len(disponibles_boosts)))
        self.shop_boosts_achetes = set()

        # 2. Tirage du Changeur de Gameplay (bas du shop)
        disponibles_gp = list(CATALOGUE_GAMEPLAY.keys())
        if self.pouvoirs.get("cle", 0) >= 1 and "cle" in disponibles_gp and len(disponibles_gp) > 1:
            disponibles_gp.remove("cle")
        if self.shop_gameplay in disponibles_gp and len(disponibles_gp) > 1:
            disponibles_gp.remove(self.shop_gameplay)
        self.shop_gameplay = random.choice(disponibles_gp)
        self.shop_gameplay_achete = False

    def prix_boost(self, cle):
        info = CATALOGUE_BOOSTS[cle]
        if info["categorie"] == "stat":
            niv = self.niveaux[cle]
            brut = info["prix_base"] * (info["mult_prix"] ** niv) * (1.10 ** self.total_objets)
        else:
            nb_meme = self.pouvoirs.get(cle, 0)
            brut = info["prix_base"] * (1.18 ** self.total_objets) * (1.15 ** nb_meme)
        return max(1, int(brut * self.reduction_prix_shop))

    def prix_gameplay(self, cle):
        info = CATALOGUE_GAMEPLAY[cle]
        nb_meme = self.pouvoirs.get(cle, 0)
        brut = info["prix"] * (1.22 ** self.total_objets) * (1.15 ** nb_meme)
        return max(1, int(brut * self.reduction_prix_shop))

    def acheter_boost(self, cle, etat):
        if cle not in CATALOGUE_BOOSTS or cle in self.shop_boosts_achetes:
            return False
        info = CATALOGUE_BOOSTS[cle]
        if info["categorie"] == "stat" and self.niveaux[cle] >= info["max"]:
            return False

        prix = self.prix_boost(cle)
        if etat.money >= prix:
            etat.money -= prix
            if info["categorie"] == "stat":
                self.niveaux[cle] += 1
            else:
                self.pouvoirs[cle] = self.pouvoirs.get(cle, 0) + 1
            self.shop_boosts_achetes.add(cle)
            return True
        return False

    def acheter_gameplay_shop(self, etat):
        if self.shop_gameplay is None or self.shop_gameplay_achete:
            return False
        cle = self.shop_gameplay
        prix = self.prix_gameplay(cle)
        if etat.money >= prix:
            etat.money -= prix
            self.pouvoirs[cle] = self.pouvoirs.get(cle, 0) + 1
            self.shop_gameplay_achete = True
            return True
        return False

    def vers_dict(self):
        return {
            "niveaux": dict(self.niveaux),
            "pouvoirs": dict(self.pouvoirs),
        }

    def depuis_dict(self, donnees):
        if not isinstance(donnees, dict):
            return
        niveaux = donnees.get("niveaux", {})
        for cle in CLES_STATS:
            if cle in niveaux:
                self.niveaux[cle] = max(0, min(CATALOGUE_BOOSTS[cle]["max"], int(niveaux[cle])))
        pouvoirs = donnees.get("pouvoirs", {})
        for cle in CLES_POUVOIRS:
            if cle in pouvoirs:
                self.pouvoirs[cle] = max(0, int(pouvoirs[cle]))

    # --- PROPRIÉTÉS EN JEU ---
    @property
    def nb_sauts(self):
        return 2 + self.pouvoirs.get("triple_saut", 0)

    @property
    def force_saut(self):
        hauteur_base = HAUTEUR * 0.36 / 2
        bonus = 1.0 + 0.08 * self.niveaux["saut"]
        return math.sqrt(2 * GRAVITE * (hauteur_base * bonus))

    @property
    def vitesse_sol(self):
        return 2.6 + 0.35 * self.niveaux["vitesse"]

    @property
    def vitesse_air(self):
        return 3.1 + 0.35 * self.niveaux["vitesse"]

    @property
    def echelle_joueur(self):
        return max(0.70, 1.0 - 0.06 * self.niveaux["taille"])

    @property
    def bonus_hitbox_piece(self):
        return self.niveaux["aimant"] * 5

    @property
    def multiplicateur_score(self):
        return 1 + self.pouvoirs.get("double_score", 0)

    @property
    def valeur_piece(self):
        return 1 + self.pouvoirs.get("double_pieces", 0)

    @property
    def echelle_scie(self):
        nb = self.pouvoirs.get("petite_scie", 0)
        return max(0.45, 0.80 ** nb) if nb > 0 else 1.0

    @property
    def glissade_active(self):
        return self.pouvoirs.get("glissade", 0) > 0

    @property
    def bonus_glissade(self):
        nb = self.pouvoirs.get("glissade", 0)
        return 1.25 + 0.10 * max(0, nb - 1) if nb > 0 else 1.0

    @property
    def boucliers_depart(self):
        return self.pouvoirs.get("bouteille", 0) + self.pouvoirs.get("avocat", 0)

    @property
    def mult_duree_combo(self):
        return 1.0 + 0.35 * self.pouvoirs.get("capsule", 0)

    @property
    def peut_reroll_shop(self):
        return self.pouvoirs.get("cle", 0) > 0

    @property
    def chance_critique(self):
        return min(0.90, 0.15 * self.pouvoirs.get("corail", 0))

    @property
    def rayon_onde_saut(self):
        nb = self.pouvoirs.get("curedent", 0)
        return 75 + 25 * (nb - 1) if nb > 0 else 0

    @property
    def argent_par_hamecon(self):
        return self.pouvoirs.get("dechet", 0)

    @property
    def mult_vitesse_ennemis(self):
        nb = self.pouvoirs.get("evil_eye", 0)
        return max(0.40, 0.88 ** nb) if nb > 0 else 1.0

    @property
    def dash_actif(self):
        return self.pouvoirs.get("megot", 0) > 0

    @property
    def cooldown_dash(self):
        nb = self.pouvoirs.get("megot", 0)
        return max(45, round(150 * (0.85 ** max(0, nb - 1))))

    @property
    def portee_aimant_magnetique(self):
        nb = self.pouvoirs.get("paille", 0)
        return 135 + 45 * (nb - 1) if nb > 0 else 0

    @property
    def bonus_palier_combo(self):
        return 10 * self.pouvoirs.get("peinture", 0)

    @property
    def pile_active(self):
        return self.pouvoirs.get("pile", 0) > 0

    @property
    def intervalle_pile(self):
        nb = self.pouvoirs.get("pile", 0)
        return max(240, round(720 * (0.85 ** max(0, nb - 1))))

    @property
    def pieces_bonus_explosion(self):
        return 2 * self.pouvoirs.get("sac", 0)

    @property
    def rayon_lumiere(self):
        return 50 + 35 * self.pouvoirs.get("lampe", 0)

    @property
    def chute_lente_active(self):
        return self.pouvoirs.get("agrume", 0) > 0

    @property
    def facteur_chute_lente(self):
        nb = self.pouvoirs.get("agrume", 0)
        return max(0.25, 0.55 - 0.08 * max(0, nb - 1))

    @property
    def points_plats_hamecon(self):
        return 5 * self.pouvoirs.get("chips", 0)

    @property
    def interet_fin_partie(self):
        return self.pouvoirs.get("pain", 0)

    @property
    def degats_bombe_boss(self):
        return 1 + self.pouvoirs.get("serve", 0)