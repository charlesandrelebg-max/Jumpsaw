
import math
from constantes import HAUTEUR

GRAVITE = 0.45

# Catalogue des améliorations permanentes (Stats)
CATALOGUE_STATS = {
    "saut": {
        "nom": "Hauteur de saut",
        "desc": "+10% hauteur par niveau",
        "prix_base": 10,
        "mult_prix": 1.5,
        "max": 5,
    },
    "vitesse": {
        "nom": "Vitesse",
        "desc": "+0.5 vitesse par niveau",
        "prix_base": 10,
        "mult_prix": 1.5,
        "max": 5,
    },
    "taille": {
        "nom": "Taille réduite",
        "desc": "-8% taille (esquive facile)",
        "prix_base": 15,
        "mult_prix": 1.6,
        "max": 4,
    },
    "aimant": {
        "nom": "Portée pièces",
        "desc": "Agrandit la hitbox pièces",
        "prix_base": 12,
        "mult_prix": 1.5,
        "max": 4,
    },
}

# Catalogue des objets actifs (affichés en haut du shop / jeu)
CATALOGUE_OBJETS = {
    "triple_saut": {
        "nom": "Triple Saut",
        "code": "3xSAUT",
        "couleur": (80, 200, 255),
        "prix": 15,
        "desc": "3 sauts au lieu de 2",
    },
    "double_score": {
        "nom": "Score x2",
        "code": "x2 PTS",
        "couleur": (255, 180, 50),
        "prix": 20,
        "desc": "Double les points gagnés",
    },
    "double_pieces": {
        "nom": "Pièces x2",
        "code": "x2 $",
        "couleur": (255, 230, 0),
        "prix": 20,
        "desc": "Chaque pièce vaut 2$",
    },
    "petite_scie": {
        "nom": "Mini Scies",
        "code": "-SCIE",
        "couleur": (220, 90, 90),
        "prix": 18,
        "desc": "Réduit la taille des scies",
    },
    "glissade": {
        "nom": "Glissade Sol",
        "code": "GLISSE",
        "couleur": (120, 255, 180),
        "prix": 12,
        "desc": "Inertie rapide au sol",
    },
}


class Stats:
    """Gère les statistiques permanentes et les objets consommables de l'inventaire."""

    MAX_INVENTAIRE = 4

    def __init__(self):
        # Niveaux des statistiques permanentes
        self.niveaux = {cle: 0 for cle in CATALOGUE_STATS}

        # Inventaire affiché en haut (liste de clés d'objets, ex: ["triple_saut", "double_score"])
        self.inventaire = []

        # Pouvoirs actuellement activés pour la prochaine/actuelle partie
        self.pouvoirs_actifs = set()

    def prix_stat(self, cle):
        info = CATALOGUE_STATS[cle]
        niv = self.niveaux[cle]
        return int(info["prix_base"] * (info["mult_prix"] ** niv))

    def ameliorer_stat(self, cle, etat):
        info = CATALOGUE_STATS[cle]
        if self.niveaux[cle] >= info["max"]:
            return False
        prix = self.prix_stat(cle)
        if etat.money >= prix:
            etat.money -= prix
            self.niveaux[cle] += 1
            return True
        return False

    def acheter_objet(self, cle, etat):
        if len(self.inventaire) >= self.MAX_INVENTAIRE:
            return False
        prix = CATALOGUE_OBJETS[cle]["prix"]
        if etat.money >= prix:
            etat.money -= prix
            self.inventaire.append(cle)
            return True
        return False

    def utiliser_objet(self, index):
        """Clique sur un objet de l'inventaire en haut : le supprime de l'inventaire
        et active son pouvoir."""
        if 0 <= index < len(self.inventaire):
            cle = self.inventaire.pop(index)
            self.pouvoirs_actifs.add(cle)
            return cle
        return None

    def reinitialiser_pouvoirs_partie(self):
        """Appelé à la fin d'une partie (mort) pour consommer les pouvoirs utilisés."""
        self.pouvoirs_actifs.clear()

    # --- Calculs des valeurs finales appliquées au jeu ---

    @property
    def nb_sauts(self):
        return 3 if "triple_saut" in self.pouvoirs_actifs else 2

    @property
    def force_saut(self):
        hauteur_base = HAUTEUR / 2 / 2  # basée sur le double saut standard
        bonus = 1.0 + 0.10 * self.niveaux["saut"]
        return math.sqrt(2 * GRAVITE * (hauteur_base * bonus))

    @property
    def vitesse_sol(self):
        return 4 + round(0.5 * self.niveaux["vitesse"])

    @property
    def vitesse_air(self):
        return 5 + round(0.5 * self.niveaux["vitesse"])

    @property
    def echelle_joueur(self):
        return max(0.60, 1.0 - 0.08 * self.niveaux["taille"])

    @property
    def bonus_hitbox_piece(self):
        return self.niveaux["aimant"] * 6

    @property
    def multiplicateur_score(self):
        return 2 if "double_score" in self.pouvoirs_actifs else 1

    @property
    def valeur_piece(self):
        return 2 if "double_pieces" in self.pouvoirs_actifs else 1

    @property
    def echelle_scie(self):
        return 0.65 if "petite_scie" in self.pouvoirs_actifs else 1.0

    @property
    def glissade_active(self):
        return "glissade" in self.pouvoirs_actifs
