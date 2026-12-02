import math
import random
from constantes import HAUTEUR

GRAVITE = 0.45

# Catalogue des améliorations permanentes (Stats - affichées dans les 3 cadres en haut du shop)
CATALOGUE_STATS = {
    "saut": {
        "nom": "Hauteur de saut",
        "desc": "+8% hauteur par niveau",
        "image": "item_tongue.png",
        "prix_base": 15,
        "mult_prix": 1.6,
        "max": 5,
    },
    "vitesse": {
        "nom": "Vitesse",
        "desc": "+0.35 vitesse par niveau",
        "image": "item_lunettes.png",
        "prix_base": 15,
        "mult_prix": 1.6,
        "max": 5,
    },
    "taille": {
        "nom": "Taille réduite",
        "desc": "-6% taille (esquive facile)",
        "image": "item_coquillage.png",
        "prix_base": 20,
        "mult_prix": 1.65,
        "max": 4,
    },
    "aimant": {
        "nom": "Portée pièces",
        "desc": "Agrandit la hitbox pièces",
        "image": "item_perle.png",
        "prix_base": 15,
        "mult_prix": 1.55,
        "max": 4,
    },
}

# Catalogue des objets pouvoirs (1 seul en vente par shop sur le rond en bas, empilables)
CATALOGUE_OBJETS = {
    "triple_saut": {
        "nom": "Saut Bonus",
        "code": "+SAUT",
        "image": "cons_sucette.png",
        "couleur": (80, 200, 255),
        "prix": 18,
        "desc": "+1 saut en l'air (empilable)",
    },
    "double_score": {
        "nom": "Multiplicateur Score",
        "code": "+PTS",
        "image": "item_deck.png",
        "couleur": (255, 180, 50),
        "prix": 25,
        "desc": "+1x aux points gagnés",
    },
    "double_pieces": {
        "nom": "Pièces Riches",
        "code": "+$",
        "image": "item_portefeuille.png",
        "couleur": (255, 230, 0),
        "prix": 25,
        "desc": "+1 $ par pièce ramassée",
    },
    "petite_scie": {
        "nom": "Mini Hameçons",
        "code": "-SCIE",
        "image": "cons_parasite.png",
        "couleur": (220, 90, 90),
        "prix": 22,
        "desc": "Réduit la taille des hameçons",
    },
    "glissade": {
        "nom": "Glissade Sol",
        "code": "GLISSE",
        "image": "item_cs.png",
        "couleur": (120, 255, 180),
        "prix": 15,
        "desc": "Élan rapide au sol (+vitesse)",
    },
}


class Stats:
    """Gère les stats permanentes, les pouvoirs empilables et la rotation du shop."""

    def __init__(self):
        # Niveaux des stats permanentes
        self.niveaux = {cle: 0 for cle in CATALOGUE_STATS}

        # Nombre d'achats de chaque objet pouvoir (actifs immédiatement et empilables)
        self.pouvoirs = {cle: 0 for cle in CATALOGUE_OBJETS}

        # Offre actuelle du shop (change à chaque fin de partie)
        self.shop_stats = []
        self.shop_stats_achetees = set()
        self.shop_objet = None
        self.shop_objet_achete = False
        self.renouveler_shop()

    @property
    def total_objets(self):
        """Nombre total d'objets pouvoirs possédés."""
        return sum(self.pouvoirs.values())

    @property
    def total_achats(self):
        """Nombre total d'achats (stats + objets pouvoirs)."""
        return sum(self.niveaux.values()) + self.total_objets

    def renouveler_shop(self):
        """Tire 3 stats aléatoires pour les 3 cadres du haut et 1 objet pouvoir pour le rond du bas."""
        cles_stats = list(CATALOGUE_STATS.keys())
        self.shop_stats = random.sample(cles_stats, min(3, len(cles_stats)))
        self.shop_stats_achetees = set()

        cles_objets = list(CATALOGUE_OBJETS.keys())
        if self.shop_objet in cles_objets and len(cles_objets) > 1:
            cles_objets.remove(self.shop_objet)
        self.shop_objet = random.choice(cles_objets)
        self.shop_objet_achete = False

    def prix_stat(self, cle):
        """Le prix augmente avec le niveau de la stat ET le nombre total d'objets possédés."""
        info = CATALOGUE_STATS[cle]
        niv = self.niveaux[cle]
        return int(info["prix_base"] * (info["mult_prix"] ** niv) * (1.12 ** self.total_objets))

    def prix_objet(self, cle):
        """Le prix augmente fortement avec le nombre total d'objets possédés (+ bonus si doublon)."""
        info = CATALOGUE_OBJETS[cle]
        nb_meme = self.pouvoirs.get(cle, 0)
        return int(info["prix"] * (1.28 ** self.total_objets) * (1.15 ** nb_meme))

    def ameliorer_stat(self, cle, etat):
        info = CATALOGUE_STATS[cle]
        if self.niveaux[cle] >= info["max"] or cle in self.shop_stats_achetees:
            return False
        prix = self.prix_stat(cle)
        if etat.money >= prix:
            etat.money -= prix
            self.niveaux[cle] += 1
            self.shop_stats_achetees.add(cle)
            return True
        return False

    def acheter_objet_shop(self, etat):
        """Achète l'objet pouvoir actuellement en vitrine (1 seul par shop)."""
        if self.shop_objet is None or self.shop_objet_achete:
            return False
        cle = self.shop_objet
        prix = self.prix_objet(cle)
        if etat.money >= prix:
            etat.money -= prix
            self.pouvoirs[cle] = self.pouvoirs.get(cle, 0) + 1
            self.shop_objet_achete = True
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
        for cle in CATALOGUE_STATS:
            if cle in niveaux:
                self.niveaux[cle] = max(0, min(CATALOGUE_STATS[cle]["max"], int(niveaux[cle])))
        pouvoirs = donnees.get("pouvoirs", {})
        for cle in CATALOGUE_OBJETS:
            if cle in pouvoirs:
                self.pouvoirs[cle] = max(0, int(pouvoirs[cle]))

    # --- Calculs des valeurs finales appliquées au jeu (équilibrées) ---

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
