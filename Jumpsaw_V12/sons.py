"""Gestion des effets sonores."""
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
            f = 987.77 if t < 0.42 else 1318.51
            phase += 2 * math.pi * f / freq
            env = (1.0 - t) ** 0.9
            out.append(0.45 * env * math.sin(phase))
        return self._construire(out)

    def _creer_combo(self):
        freq = self._freq()
        duree = 0.24
        n = int(freq * duree)
        notes = (523.25, 659.25, 783.99, 1046.50)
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


class Musique:
    """Musique de fond en boucle infinie, avec fondus enchaînés.

    Chaque piste occupe un canal réservé. Les changements d'écran et la
    boucle d'une même piste se font par fondu, sans coupure sonore.
    """

    PISTES = {
        "lobby": "lobby.mp3",
        "game": "game.mp3",
        "boss": "boss.mp3",
    }
    FONDU_MS = 1600
    VOLUME = 0.45

    def __init__(self, volume=None, fondu_ms=None):
        self.actif = False
        self.volume = self.VOLUME if volume is None else volume
        self.fondu_ms = self.FONDU_MS if fondu_ms is None else fondu_ms
        self._sons = {}
        self._canaux = None
        self._piste = None
        self._actif = 0
        self._fondu = None
        self._debut_lecture = 0
        self._duree_piste = 0
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(frequency=44100, size=-16, channels=2)
            self.actif = pygame.mixer.get_init() is not None
        except pygame.error as e:
            print(f"[MUSIQUE] Audio indisponible : {e}")
            return
        if self.actif:
            pygame.mixer.set_reserved(2)
            self._canaux = (pygame.mixer.Channel(0), pygame.mixer.Channel(1))

    def _charger(self, piste):
        if piste not in self._sons:
            chemin = os.path.join(DOSSIER, self.PISTES[piste])
            try:
                self._sons[piste] = pygame.mixer.Sound(chemin)
            except (pygame.error, FileNotFoundError) as e:
                print(f"[MUSIQUE] Piste introuvable : {chemin} ({e})")
                self._sons[piste] = None
        return self._sons[piste]

    def _demarrer_fondu(self, entrant, sortant, vol_sortant):
        self._fondu = {
            "entrant": entrant,
            "sortant": sortant,
            "vol_sortant": vol_sortant,
            "debut": pygame.time.get_ticks(),
            "duree": max(1, self.fondu_ms),
        }

    def _terminer_fondu(self):
        if self._fondu is None:
            return
        if self._fondu["sortant"] is not None:
            self._fondu["sortant"].stop()
        if self._fondu["entrant"] is not None:
            self._fondu["entrant"].set_volume(self.volume)
        self._fondu = None

    def jouer(self, piste):
        """Lance une piste ; ne fait rien si elle est déjà en cours."""
        if not self.actif or piste not in self.PISTES or piste == self._piste:
            return
        son = self._charger(piste)
        if son is None:
            return
        self._terminer_fondu()

        entrant = self._canaux[1 - self._actif]
        sortant = self._canaux[self._actif] if self._piste is not None else None
        vol_sortant = sortant.get_volume() if sortant is not None else 0.0

        entrant.stop()
        entrant.play(son, loops=-1)
        entrant.set_volume(0.0)

        self._actif = 1 - self._actif
        self._piste = piste
        self._debut_lecture = pygame.time.get_ticks()
        self._duree_piste = son.get_length() * 1000.0
        self._demarrer_fondu(entrant, sortant, vol_sortant)

    def _boucler(self):
        """Recouvre la fin de la piste par son début, en fondu."""
        son = self._sons.get(self._piste)
        if son is None:
            return
        entrant = self._canaux[1 - self._actif]
        sortant = self._canaux[self._actif]
        entrant.stop()
        entrant.play(son, loops=-1)
        entrant.set_volume(0.0)
        self._actif = 1 - self._actif
        self._debut_lecture = pygame.time.get_ticks()
        self._demarrer_fondu(entrant, sortant, sortant.get_volume())

    def mettre_a_jour(self):
        """Fait progresser les fondus ; à appeler une fois par image."""
        if not self.actif:
            return
        if self._fondu is not None:
            f = self._fondu
            t = min(1.0, (pygame.time.get_ticks() - f["debut"]) / f["duree"])
            if f["entrant"] is not None:
                f["entrant"].set_volume(t * self.volume)
            if f["sortant"] is not None:
                f["sortant"].set_volume(f["vol_sortant"] * (1.0 - t))
            if t >= 1.0:
                self._terminer_fondu()
            return

        # Boucle sans coupure : le début de la piste recouvre sa fin.
        if self._piste is not None and self._duree_piste > self.fondu_ms * 2:
            if pygame.time.get_ticks() - self._debut_lecture >= self._duree_piste - self.fondu_ms:
                self._boucler()

    def arreter(self, fondu=True):
        """Arrête la musique, avec un fondu de sortie si demandé."""
        if not self.actif or self._piste is None:
            self._terminer_fondu()
            return
        self._terminer_fondu()
        sortant = self._canaux[self._actif]
        if fondu:
            self._demarrer_fondu(None, sortant, sortant.get_volume())
        else:
            sortant.stop()
        self._piste = None
        self._actif = 1 - self._actif
