"""Gestion des effets sonores.
Charge automatiquement les fichiers .wav / .ogg présents dans assets/ (ex: saut.wav),
et génère des sons rétro synthétiques en secours s'ils n'existent pas encore."""
import array
import math
import os
import random
import pygame
from sprites import DOSSIER


class Sons:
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
        if os.path.isdir(DOSSIER):
            for ext in (".wav", ".ogg", ".mp3"):
                chemin = os.path.join(DOSSIER, nom + ext)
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
        """Convertit une liste de flottants [-1.0, 1.0] en pygame.mixer.Sound."""
        freq, fmt, canaux = pygame.mixer.get_init()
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
        duree = 0.11
        n = int(freq * duree)
        phase = 0.0
        out = []
        for i in range(n):
            t = i / n
            f = 240 + 340 * t
            phase += 2 * math.pi * f / freq
            env = (1.0 - t) ** 1.4
            out.append(0.55 * env * math.sin(phase))
        return self._construire(out)

    def _creer_double_saut(self):
        freq = self._freq()
        duree = 0.12
        n = int(freq * duree)
        phase = 0.0
        out = []
        for i in range(n):
            t = i / n
            f = 380 + 480 * t
            phase += 2 * math.pi * f / freq
            env = (1.0 - t) ** 1.2
            out.append(0.5 * env * (0.7 * math.sin(phase) + 0.3 * (1 if math.sin(phase) >= 0 else -1)))
        return self._construire(out)

    def _creer_explosion(self):
        freq = self._freq()
        duree = 0.20
        n = int(freq * duree)
        phase = 0.0
        out = []
        for i in range(n):
            t = i / n
            f = 150 * (1.0 - 0.7 * t)
            phase += 2 * math.pi * f / freq
            env = (1.0 - t) ** 1.8
            bruit = random.uniform(-1.0, 1.0)
            out.append(0.75 * env * (0.65 * bruit + 0.35 * math.sin(phase)))
        return self._construire(out)

    def _creer_piece(self):
        freq = self._freq()
        duree = 0.14
        n = int(freq * duree)
        phase = 0.0
        out = []
        for i in range(n):
            t = i / n
            f = 987.77 if t < 0.42 else 1318.51  # Si5 -> Mi6
            phase += 2 * math.pi * f / freq
            env = (1.0 - t) ** 0.9
            out.append(0.45 * env * math.sin(phase))
        return self._construire(out)

    def _creer_combo(self):
        freq = self._freq()
        duree = 0.24
        n = int(freq * duree)
        notes = (523.25, 659.25, 783.99, 1046.50)  # Do-Mi-Sol-Do
        phase = 0.0
        out = []
        for i in range(n):
            t = i / n
            f = notes[min(len(notes) - 1, int(t * len(notes)))]
            phase += 2 * math.pi * f / freq
            env = (1.0 - t) ** 0.8
            out.append(0.5 * env * math.sin(phase))
        return self._construire(out)

    def _creer_mort(self):
        freq = self._freq()
        duree = 0.38
        n = int(freq * duree)
        phase = 0.0
        out = []
        for i in range(n):
            t = i / n
            f = 300 * (1.0 - 0.78 * t)
            phase += 2 * math.pi * f / freq
            env = (1.0 - t) ** 1.3
            onde = 1.0 if math.sin(phase) >= 0 else -1.0
            out.append(0.45 * env * (0.6 * onde + 0.4 * random.uniform(-1.0, 1.0)))
        return self._construire(out)

    def jouer(self, nom):
        if not self.actif:
            return
        son = self.sons.get(nom)
        if son is not None:
            son.play()
