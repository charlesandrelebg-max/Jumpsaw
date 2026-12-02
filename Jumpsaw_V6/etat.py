from stats import Stats

class Etat:
    """Données partagées par tous les écrans (argent, score, quota).
    Il n'existe qu'UNE copie, créée dans main.py : quand le jeu ajoute de l'argent,
    le menu et l'arène voient tout de suite la nouvelle valeur."""

    def __init__(self, money, score, quota):
        self.money = money
        self.score = score
        self.quota = quota
        self.stats = Stats()