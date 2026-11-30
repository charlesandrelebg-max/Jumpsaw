import os
import pygame
from constantes import FOND

try:
    import cv2
except ImportError:
    cv2 = None

DOSSIER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")


def _trouver(nom):
    """Cherche le fichier dans assets sans tenir compte des majuscules."""
    if not os.path.isdir(DOSSIER):
        return None
    for f in os.listdir(DOSSIER):
        if f.lower() == nom.lower():
            return f
    return None


class FondVideo:
    """Vidéo en boucle en arrière-plan (pygame ne lit pas les vidéos tout seul,
    on utilise OpenCV : pip install opencv-python).
    La vidéo est agrandie pour couvrir toute la fenêtre puis recadrée au centre,
    donc elle n'est jamais déformée.
    Si ça ne marche pas, la raison est écrite dans la console ET en rouge sur l'écran."""

    def __init__(self, nom, largeur, hauteur):
        self.largeur = largeur
        self.hauteur = hauteur
        self.image = None
        self.cap = None
        self.erreur = []  # lignes affichées à l'écran quand le fond ne marche pas
        self.police = pygame.font.Font(None, 20)

        if cv2 is None:
            self._echec("OpenCV manquant", "pip install opencv-python")
            return

        fichier = _trouver(nom)
        if fichier is None:
            self._echec("fichier introuvable :", f"assets/{nom}")
            print("[FOND VIDEO] dossier cherché :", DOSSIER)
            return

        self.cap = self._ouvrir(fichier)
        if self.cap is None:
            self._echec("impossible d'ouvrir la vidéo", "(codec ? accents dans le chemin ?)")
            return

        fps = self.cap.get(cv2.CAP_PROP_FPS)
        self.fps = fps if 1 <= fps <= 240 else 24
        self.intervalle = 1000 / self.fps   # ms entre deux images de la vidéo
        self.dernier = pygame.time.get_ticks()
        self._lire_image()

    def _echec(self, *lignes):
        self.erreur = list(lignes)
        self.cap = None
        print("[FOND VIDEO]", " | ".join(lignes))

    def _ouvrir(self, fichier):
        cap = cv2.VideoCapture(os.path.join(DOSSIER, fichier))
        if cap.isOpened():
            return cap
        # Sous Windows, OpenCV ouvre mal les chemins avec des accents (C:\Users\Léa...) :
        # on retente depuis le dossier assets avec juste le nom du fichier.
        ancien = os.getcwd()
        try:
            os.chdir(DOSSIER)
            cap = cv2.VideoCapture(fichier)
        finally:
            os.chdir(ancien)
        return cap if cap.isOpened() else None

    def _lire_image(self):
        try:
            ok, frame = self.cap.read()
            if not ok:  # fin de la vidéo : on repart du début
                self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                ok, frame = self.cap.read()
            if not ok:
                self._echec("aucune image lisible", "(codec non géré ?)")
                return

            # Agrandir pour couvrir la fenêtre, puis recadrer au centre
            h, w = frame.shape[:2]
            echelle = max(self.largeur / w, self.hauteur / h)
            frame = cv2.resize(frame, (round(w * echelle), round(h * echelle)))
            h, w = frame.shape[:2]
            x0 = (w - self.largeur) // 2
            y0 = (h - self.hauteur) // 2
            frame = frame[y0:y0 + self.hauteur, x0:x0 + self.largeur]

            frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            self.image = pygame.image.frombuffer(frame.tobytes(),
                                                 (self.largeur, self.hauteur), "RGB")
        except Exception as e:
            self._echec("erreur : " + str(e)[:40])

    def mettre_a_jour(self):
        if self.cap is None:
            return
        # On suit le temps réel : la vidéo garde sa vitesse même si FPS != fps vidéo
        maintenant = pygame.time.get_ticks()
        if maintenant - self.dernier >= self.intervalle:
            self.dernier = maintenant
            self._lire_image()

    def dessiner(self, surface):
        if self.image is not None:
            surface.blit(self.image, (0, 0))
        else:
            surface.fill(FOND)
        for i, ligne in enumerate(self.erreur):
            texte = self.police.render(ligne, True, (255, 120, 120))
            surface.blit(texte, (10, 55 + i * 18))
