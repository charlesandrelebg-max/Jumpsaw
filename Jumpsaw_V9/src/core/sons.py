import array
import math
import os
import random
import pygame
from src.core.constantes import DOSSIER_SONS


class Sons:
    """Gestionnaire d'effets sonores (charge les fichiers audio ou les synthétise)."""

    def __init__(self, volume=0.35):
        self.actif = False
        self.sons = {}
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(frequency=22050, size=-16, channels=1)
            self.actif = pygame.mixer.get_init() is not None
        except pygame.error as e:
            print(f"[SONS] Audio indisponible : {e}")
            return

        if not self.actif:
            return

        self.sons["saut"] = self._charger_ou_creer("saut", self._creer_saut)
        self.sons["double_saut"] = self._charger_ou_creer("double_saut", self._creer_double_saut)
        self.sons["explosion"] = self._charger_ou_creer("explosion", self._creer_explosion)
        self.sons["piece"] = self._charger_ou_creer("piece", self._creer_piece)
        self.sons["combo"] = self._charger_ou_creer("combo", self._creer_combo)
        self.sons["mort"] = self._charger_ou_creer("mort", self._creer_mort)

        for son in self.sons.values():
            if son is not None:
                son.set_volume(volume)

    def _charger_ou_creer(self, nom, generateur):
        if os.path.isdir(DOSSIER_SONS):
            for ext in (".wav", ".ogg", ".mp3"):
                chemin = os.path.join(DOSSIER_SONS, nom + ext)
                if os.path.isfile(chemin):
                    try:
                        return pygame.mixer.Sound(chemin)
                    except pygame.error:
                        pass
        try:
            return generateur()
        except pygame.error:
            return None

    def _construire(self, echantillons):
        _, _, canaux = pygame.mixer.get_init()
        buf = array.array("h")
        for s in echantillons:
            val = max(-32767, min(32767, int(s * 32767)))
            for _ in range(canaux):
                buf.append(val)
        return pygame.mixer.Sound(buffer=buf)

    def _freq(self):
        return pygame.mixer.get_init()[0]

    def _creer_saut(self):
        freq = self._freq()
        n = int(freq * 0.11)
        phase = 0.0
        out = []
        for i in range(n):
            t = i / n
            phase += 2 * math.pi * (240 + 340 * t) / freq
            out.append(0.55 * ((1.0 - t) ** 1.4) * math.sin(phase))
        return self._construire(out)

    def _creer_double_saut(self):
        freq = self._freq()
        n = int(freq * 0.12)
        phase = 0.0
        out = []
        for i in range(n):
            t = i / n
            phase += 2 * math.pi * (380 + 480 * t) / freq
            onde = 0.7 * math.sin(phase) + 0.3 * (1 if math.sin(phase) >= 0 else -1)
            out.append(0.5 * ((1.0 - t) ** 1.2) * onde)
        return self._construire(out)

    def _creer_explosion(self):
        freq = self._freq()
        n = int(freq * 0.20)
        phase = 0.0
        out = []
        for i in range(n):
            t = i / n
            phase += 2 * math.pi * (150 * (1.0 - 0.7 * t)) / freq
            bruit = random.uniform(-1.0, 1.0)
            out.append(0.75 * ((1.0 - t) ** 1.8) * (0.65 * bruit + 0.35 * math.sin(phase)))
        return self._construire(out)

    def _creer_piece(self):
        freq = self._freq()
        n = int(freq * 0.14)
        phase = 0.0
        out = []
        for i in range(n):
            t = i / n
            f = 987.77 if t < 0.42 else 1318.51
            phase += 2 * math.pi * f / freq
            out.append(0.45 * ((1.0 - t) ** 0.9) * math.sin(phase))
        return self._construire(out)

    def _creer_combo(self):
        freq = self._freq()
        n = int(freq * 0.24)
        notes = (523.25, 659.25, 783.99, 1046.50)
        phase = 0.0
        out = []
        for i in range(n):
            t = i / n
            f = notes[min(len(notes) - 1, int(t * len(notes)))]
            phase += 2 * math.pi * f / freq
            out.append(0.5 * ((1.0 - t) ** 0.8) * math.sin(phase))
        return self._construire(out)

    def _creer_mort(self):
        freq = self._freq()
        n = int(freq * 0.38)
        phase = 0.0
        out = []
        for i in range(n):
            t = i / n
            phase += 2 * math.pi * (300 * (1.0 - 0.78 * t)) / freq
            onde = 1.0 if math.sin(phase) >= 0 else -1.0
            out.append(0.45 * ((1.0 - t) ** 1.3) * (0.6 * onde + 0.4 * random.uniform(-1.0, 1.0)))
        return self._construire(out)

    def jouer(self, nom):
        if not self.actif:
            return
        son = self.sons.get(nom)
        if son is not None:
            son.play()
