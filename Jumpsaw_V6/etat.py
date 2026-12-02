<<<<<<< HEAD
import json
import os
=======
from stats import Stats

class Etat:
    """Données partagées par tous les écrans (argent, score, quota).
    Il n'existe qu'UNE copie, créée dans main.py : quand le jeu ajoute de l'argent,
    le menu et l'arène voient tout de suite la nouvelle valeur."""
>>>>>>> 4d15907b329293a40be8d67bdb4e79a8a03abe21

FICHIER_SAUVEGARDE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sauvegarde.json")


class Etat:
    """Données partagées par tous les écrans (argent, meilleur score, quota).
    Sauvegardées automatiquement dans sauvegarde.json."""

    def __init__(self, money=0, score=0, quota=2000, fichier=FICHIER_SAUVEGARDE):
        self.fichier = fichier
        self.money = money
        self.score = score
        self.quota = quota
<<<<<<< HEAD
        self.charger()

    def charger(self):
        """Charge la sauvegarde si elle existe."""
        if not os.path.isfile(self.fichier):
            return
        try:
            with open(self.fichier, "r", encoding="utf-8") as f:
                donnees = json.load(f)
            self.money = int(donnees.get("money", self.money))
            self.score = int(donnees.get("score", self.score))
            self.quota = int(donnees.get("quota", self.quota))
        except (OSError, ValueError, TypeError) as e:
            print(f"[SAUVEGARDE] Impossible de lire {self.fichier} : {e}")

    def sauvegarder(self):
        """Enregistre l'état actuel dans le fichier JSON."""
        donnees = {
            "money": self.money,
            "score": self.score,
            "quota": self.quota,
        }
        try:
            with open(self.fichier, "w", encoding="utf-8") as f:
                json.dump(donnees, f, indent=2)
        except OSError as e:
            print(f"[SAUVEGARDE] Impossible d'écrire {self.fichier} : {e}")

    def maj_meilleur_score(self, score):
        """Met à jour le meilleur score si battu. Renvoie True si c'est un nouveau record."""
        if score > self.score:
            self.score = score
            self.sauvegarder()
            return True
        return False
=======
        self.stats = Stats()
>>>>>>> 4d15907b329293a40be8d67bdb4e79a8a03abe21
