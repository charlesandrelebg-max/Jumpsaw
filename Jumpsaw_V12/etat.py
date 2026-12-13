import json
import os
from stats import Stats

FICHIER_SAUVEGARDE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sauvegarde.json")


class Etat:
    """Données partagées par tous les écrans (argent, meilleur score, quota, stats, nb_games, biome)."""

    def __init__(self, money=0, score=0, quota=0, fichier=FICHIER_SAUVEGARDE):
        self.fichier = fichier
        self.money = money
        self.score = score
        self.quota = quota
        self.nb_games = 0
        self.biome_index = 0
        self.stats = Stats()
        self.charger()

    def reinitialiser(self):
        self.money = 0
        self.score = 0
        self.quota = 0
        self.nb_games = 0
        self.biome_index = 0
        self.stats = Stats()
        self.sauvegarder()

    def reinitialiser_apres_defaite_boss(self):
        """Réinitialise tout (argent, objets, stats, plongée, zone) sauf le meilleur score."""
        meilleur_score = self.score
        self.money = 0
        self.quota = 0
        self.nb_games = 0
        self.biome_index = 0
        self.stats = Stats()
        self.score = meilleur_score
        self.sauvegarder()

    def charger(self):
        if not os.path.isfile(self.fichier):
            return
        try:
            with open(self.fichier, "r", encoding="utf-8") as f:
                donnees = json.load(f)
            self.money = int(donnees.get("money", self.money))
            self.score = int(donnees.get("score", self.score))
            self.quota = int(donnees.get("quota", self.quota))
            self.nb_games = int(donnees.get("nb_games", self.nb_games))
            self.biome_index = int(donnees.get("biome_index", self.biome_index))
            self.stats.depuis_dict(donnees.get("stats", {}))
        except (OSError, ValueError, TypeError) as e:
            print(f"[SAUVEGARDE] Impossible de lire {self.fichier} : {e}")

    def sauvegarder(self):
        donnees = {
            "money": self.money,
            "score": self.score,
            "quota": self.quota,
            "nb_games": self.nb_games,
            "biome_index": self.biome_index,
            "stats": self.stats.vers_dict(),
        }
        try:
            with open(self.fichier, "w", encoding="utf-8") as f:
                json.dump(donnees, f, indent=2)
        except OSError as e:
            print(f"[SAUVEGARDE] Impossible d'écrire {self.fichier} : {e}")

    def maj_meilleur_score(self, score):
        if score > self.score:
            self.score = score
            self.sauvegarder()
            return True
        return False