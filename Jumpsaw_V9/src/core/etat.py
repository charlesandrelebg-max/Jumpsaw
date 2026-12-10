import json
import os
import sys

if getattr(sys, "frozen", False):
    DOSSIER_BASE = os.path.dirname(sys.executable)
else:
    DOSSIER_BASE = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))

DOSSIER_DATA = os.path.join(DOSSIER_BASE, "data")
os.makedirs(DOSSIER_DATA, exist_ok=True)
FICHIER_SAUVEGARDE = os.path.join(DOSSIER_DATA, "sauvegarde.json")
    
class Etat:
    """Données partagées par tous les écrans (argent, meilleur score, stats, nb_games)."""

    def __init__(self, money=0, score=0, quota=0, fichier=FICHIER_SAUVEGARDE):
        self.fichier = fichier
        self.money = money
        self.score = score
        self.quota = quota
        self.nb_games = 0
        self.stats = Stats()
        self.charger()

    def reinitialiser(self):
        self.money = 0
        self.score = 0
        self.quota = 0
        self.nb_games = 0
        self.stats = Stats()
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
            self.stats.depuis_dict(donnees.get("stats", {}))
        except (OSError, ValueError, TypeError) as e:
            print(f"[SAUVEGARDE] Impossible de lire {self.fichier} : {e}")

    def sauvegarder(self):
        donnees = {
            "money": self.money,
            "score": self.score,
            "quota": self.quota,
            "nb_games": self.nb_games,
            "stats": self.stats.vers_dict(),
        }
        try:
            os.makedirs(os.path.dirname(self.fichier), exist_ok=True)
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
