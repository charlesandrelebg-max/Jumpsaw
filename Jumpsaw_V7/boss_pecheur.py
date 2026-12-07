<<<<<<< HEAD
import random
import pygame
from constantes import LARGEUR, HAUTEUR
from sprites import charger
from police import police_pixel


class Harpon:
    """Harpon qui s'aligne en haut de l'écran puis tombe verticalement."""

    def __init__(self, x, vitesse, est_rapide=False, delai_chute=45):
        nom = "harpon_flash.png" if est_rapide else "harpon.png"
        self.image = charger(nom, 1.5)
        self.rect = self.image.get_rect(midtop=(round(x), 55))
        self.mask = pygame.mask.from_surface(self.image)
        self.vitesse = vitesse * (2.0 if est_rapide else 1.0)
        self.est_rapide = est_rapide
        self.delai_chute = delai_chute
        self.age = 0

    @property
    def en_attente(self):
        return self.delai_chute > 0

    def mettre_a_jour(self):
        self.age += 1
        if self.delai_chute > 0:
            self.delai_chute -= 1
            return
        self.rect.y += round(self.vitesse)

    def est_sorti(self):
        return self.rect.top > HAUTEUR

    def touche(self, joueur):
        if self.en_attente:
            return False
        if not self.rect.colliderect(joueur.rect):
            return False
        decalage = (joueur.rect.x - self.rect.x, joueur.rect.y - self.rect.y)
        return self.mask.overlap(joueur.mask, decalage) is not None

    def dessiner(self, surface):
        if self.en_attente and (self.age // 5) % 2 == 0:
            coul = (255, 80, 80) if self.est_rapide else (240, 248, 255)
            pygame.draw.line(surface, coul, (self.rect.centerx, self.rect.bottom),
                             (self.rect.centerx, HAUTEUR), 1)
        surface.blit(self.image, self.rect)


class Ancre:
    """Ancre rare occupant ~80 % de la hauteur de l'écran qui tombe au centre."""

    DUREE_ALERTE = 55
    VITESSE_CHUTE = 14.0

    def __init__(self):
        brut = charger("ancre.png")
        hauteur_cible = round(HAUTEUR * 0.8)
        w, h = brut.get_size()
        echelle = hauteur_cible / max(1, h)
        largeur_cible = max(1, round(w * echelle))
        self.image = pygame.transform.smoothscale(brut, (largeur_cible, hauteur_cible))
        self.mask = pygame.mask.from_surface(self.image)

        self.alerte = self.DUREE_ALERTE
        self.age = 0
        self.rect = self.image.get_rect(midbottom=(LARGEUR // 2, 40))

    @property
    def en_alerte(self):
        return self.alerte > 0

    def mettre_a_jour(self):
        self.age += 1
        if self.alerte > 0:
            self.alerte -= 1
            return
        self.rect.y += round(self.VITESSE_CHUTE)

    def est_finie(self):
        return not self.en_alerte and self.rect.top > HAUTEUR

    def touche(self, joueur):
        if self.en_alerte:
            return False
        if not self.rect.colliderect(joueur.rect):
            return False
        decalage = (joueur.rect.x - self.rect.x, joueur.rect.y - self.rect.y)
        return self.mask.overlap(joueur.mask, decalage) is not None

    def dessiner(self, surface):
        if self.en_alerte:
            if (self.age // 5) % 2 == 0:
                zone = pygame.Rect(self.rect.left, 55, self.rect.width, HAUTEUR - 55)
                pygame.draw.rect(surface, (255, 70, 70), zone, 2)
            apercu = self.image.copy()
            apercu.set_alpha(120)
            surface.blit(apercu, self.rect)
            return
        surface.blit(self.image, self.rect)


class Pecheur:
    """Boss 'Le Pêcheur' (10 PV) apparaissant toutes les 5 games."""

    PV_MAX = 10

    def __init__(self, multiplicateur_vitesse=1.0):
        self.pv = self.PV_MAX
        self.multiplicateur_vitesse = multiplicateur_vitesse
        self.police = police_pixel(22)
        self.harpons = []
        self.ancre = None
        self.cooldown_pattern = 50
        self.pattern_actuel = None
        self.compteur_patterns = 0
        self.invuln_timer = 0

    @property
    def est_vaincu(self):
        return self.pv <= 0

    def subir_degats(self, degats=1):
        if self.invuln_timer > 0 or self.est_vaincu:
            return False
        self.pv = max(0, self.pv - degats)
        self.invuln_timer = 15
        return True

    def choisir_pattern(self):
        self.compteur_patterns += 1
        if self.compteur_patterns >= 2 and random.random() < 0.2:
            return "ancre"
        return random.choice(["hamecons_bombe", "harpons"])

    def lancer_harpons(self):
        self.harpons.clear()
        vitesse_base = 4.5 * self.multiplicateur_vitesse
        largeur_harpon = charger("harpon.png", 1.5).get_width()
        pas = max(largeur_harpon + 6, 28)
        positions_x = list(range(pas // 2, LARGEUR, pas))

        breches = set(random.sample(range(len(positions_x)), k=min(2, len(positions_x))))

        for idx, x in enumerate(positions_x):
            if idx not in breches:
                self.harpons.append(Harpon(x, vitesse_base, est_rapide=True, delai_chute=35))

        for idx, x in enumerate(positions_x):
            if idx not in breches:
                self.harpons.append(Harpon(x, vitesse_base, est_rapide=False, delai_chute=70))

    def mettre_a_jour(self, jeu):
        if self.invuln_timer > 0:
            self.invuln_timer -= 1

        if self.pattern_actuel is None:
            self.cooldown_pattern -= 1
            if self.cooldown_pattern <= 0:
                choix = self.choisir_pattern()
                self.pattern_actuel = choix
                if choix == "hamecons_bombe":
                    _, vit = jeu.parametres_difficulte()
                    for _ in range(3):
                        jeu.spawn_hamecon(vit, autoriser_bombe=True)
                    self.pattern_actuel = None
                    self.cooldown_pattern = 135
                elif choix == "harpons":
                    self.lancer_harpons()
                elif choix == "ancre":
                    self.ancre = Ancre()

        if self.pattern_actuel == "harpons":
            for h in self.harpons[:]:
                h.mettre_a_jour()
                if h.touche(jeu.joueur):
                    jeu.mourir()
                    return
                if h.est_sorti():
                    self.harpons.remove(h)
            if not self.harpons:
                self.pattern_actuel = None
                self.cooldown_pattern = 90

        elif self.pattern_actuel == "ancre" and self.ancre is not None:
            self.ancre.mettre_a_jour()
            if self.ancre.touche(jeu.joueur):
                jeu.mourir()
                return
            if self.ancre.est_finie():
                self.ancre = None
                self.pattern_actuel = None
                self.cooldown_pattern = 95

    def dessiner(self, surface):
        for h in self.harpons:
            h.dessiner(surface)
        if self.ancre is not None:
            self.ancre.dessiner(surface)

        # Barre de vie du Pêcheur en haut de l'écran
        barre_w = round(LARGEUR * 0.65)
        barre_h = 14
        x = (LARGEUR - barre_w) // 2
        y = 58
        cadre = pygame.Rect(x, y, barre_w, barre_h)
        pygame.draw.rect(surface, (25, 20, 35), cadre, border_radius=4)

        ratio = max(0.0, self.pv / self.PV_MAX)
        rempli = pygame.Rect(x, y, round(barre_w * ratio), barre_h)
        pygame.draw.rect(surface, (220, 65, 65), rempli, border_radius=4)
        pygame.draw.rect(surface, (230, 240, 255), cadre, 2, border_radius=4)

        label = self.police.render(f"LE PÊCHEUR  {self.pv}/{self.PV_MAX} PV", True, (255, 210, 210))
        surface.blit(label, label.get_rect(midbottom=(LARGEUR // 2, y - 2)))
=======
import math
import random
import pygame
from constantes import LARGEUR, HAUTEUR
from sprites import charger


class Harpon:
    """Harpon qui s'aligne en haut de l'écran puis tombe verticalement."""

    def __init__(self, x, vitesse, est_rapide=False, delai_chute=45):
        nom = "harpon_flash.png" if est_rapide else "harpon.png"
        self.image = charger(nom, 1.5)
        self.rect = self.image.get_rect(midtop=(round(x), 55))
        self.mask = pygame.mask.from_surface(self.image)
        self.vitesse = vitesse * (2.0 if est_rapide else 1.0)
        self.est_rapide = est_rapide
        self.delai_chute = delai_chute
        self.age = 0

    @property
    def en_attente(self):
        return self.delai_chute > 0

    def mettre_a_jour(self):
        self.age += 1
        if self.delai_chute > 0:
            self.delai_chute -= 1
            return
        self.rect.y += round(self.vitesse)

    def est_sorti(self):
        return self.rect.top > HAUTEUR

    def touche(self, joueur):
        if self.en_attente:
            return False
        if not self.rect.colliderect(joueur.rect):
            return False
        decalage = (joueur.rect.x - self.rect.x, joueur.rect.y - self.rect.y)
        return self.mask.overlap(joueur.mask, decalage) is not None

    def dessiner(self, surface):
        if self.en_attente and (self.age // 5) % 2 == 0:
            coul = (255, 80, 80) if self.est_rapide else (240, 248, 255)
            pygame.draw.line(surface, coul, (self.rect.centerx, self.rect.bottom),
                             (self.rect.centerx, HAUTEUR), 1)
        surface.blit(self.image, self.rect)


class Ancre:
    """Ancre rare occupant ~80 % de la hauteur de l'écran qui tombe au centre."""

    DUREE_ALERTE = 55
    VITESSE_CHUTE = 14.0

    def __init__(self):
        brut = charger("ancre.png")
        hauteur_cible = round(HAUTEUR * 0.8)
        w, h = brut.get_size()
        echelle = hauteur_cible / max(1, h)
        largeur_cible = max(1, round(w * echelle))
        self.image = pygame.transform.smoothscale(brut, (largeur_cible, hauteur_cible))
        self.mask = pygame.mask.from_surface(self.image)

        self.alerte = self.DUREE_ALERTE
        self.age = 0
        self.rect = self.image.get_rect(midbottom=(LARGEUR // 2, 40))

    @property
    def en_alerte(self):
        return self.alerte > 0

    def mettre_a_jour(self):
        self.age += 1
        if self.alerte > 0:
            self.alerte -= 1
            return
        self.rect.y += round(self.VITESSE_CHUTE)

    def est_finie(self):
        return not self.en_alerte and self.rect.top > HAUTEUR

    def touche(self, joueur):
        if self.en_alerte:
            return False
        if not self.rect.colliderect(joueur.rect):
            return False
        decalage = (joueur.rect.x - self.rect.x, joueur.rect.y - self.rect.y)
        return self.mask.overlap(joueur.mask, decalage) is not None

    def dessiner(self, surface):
        if self.en_alerte:
            if (self.age // 5) % 2 == 0:
                zone = pygame.Rect(self.rect.left, 55, self.rect.width, HAUTEUR - 55)
                pygame.draw.rect(surface, (255, 70, 70), zone, 2)
            apercu = self.image.copy()
            apercu.set_alpha(120)
            surface.blit(apercu, self.rect)
            return
        surface.blit(self.image, self.rect)


class Pecheur:
    """Boss 'Le Pêcheur' (10 PV) apparaissant tous les 5 tours."""

    PV_MAX = 10

    def __init__(self, multiplicateur_vitesse=1.0):
        self.pv = self.PV_MAX
        self.multiplicateur_vitesse = multiplicateur_vitesse
        self.police = pygame.font.Font(None, 24)
        self.harpons = []
        self.ancre = None
        self.cooldown_pattern = 50
        self.pattern_actuel = None
        self.compteur_patterns = 0
        self.invuln_timer = 0

    @property
    def est_vaincu(self):
        return self.pv <= 0

    def subir_degats(self, degats=1):
        if self.invuln_timer > 0 or self.est_vaincu:
            return False
        self.pv = max(0, self.pv - degats)
        self.invuln_timer = 15
        return True

    def choisir_pattern(self):
        self.compteur_patterns += 1
        # L'ancre est plus rare (1 chance sur 5 après le 2e pattern)
        if self.compteur_patterns >= 2 and random.random() < 0.2:
            return "ancre"
        return random.choice(["hamecons_bombe", "harpons"])

    def lancer_harpons(self):
        self.harpons.clear()
        vitesse_base = 4.5 * self.multiplicateur_vitesse
        largeur_harpon = charger("harpon.png", 1.5).get_width()
        pas = max(largeur_harpon + 6, 28)
        positions_x = list(range(pas // 2, LARGEUR, pas))

        # On laisse 2 brèches pour se faufiler après le passage des harpons rouges
        breches = set(random.sample(range(len(positions_x)), k=min(2, len(positions_x))))

        # 1) Harpons rouges rapides : partent en premier
        for idx, x in enumerate(positions_x):
            if idx not in breches:
                self.harpons.append(Harpon(x, vitesse_base, est_rapide=True, delai_chute=35))

        # 2) Harpons blancs normaux : partent un peu après pour obliger à se faufiler
        for idx, x in enumerate(positions_x):
            if idx not in breches:
                self.harpons.append(Harpon(x, vitesse_base, est_rapide=False, delai_chute=70))

    def mettre_a_jour(self, jeu):
        if self.invuln_timer > 0:
            self.invuln_timer -= 1

        if self.pattern_actuel is None:
            self.cooldown_pattern -= 1
            if self.cooldown_pattern <= 0:
                choix = self.choisir_pattern()
                self.pattern_actuel = choix
                if choix == "hamecons_bombe":
                    _, vit = jeu.parametres_difficulte()
                    for _ in range(3):
                        jeu.spawn_hamecon(vit, autoriser_bombe=True)
                    self.pattern_actuel = None
                    self.cooldown_pattern = 135
                elif choix == "harpons":
                    self.lancer_harpons()
                elif choix == "ancre":
                    self.ancre = Ancre()

        if self.pattern_actuel == "harpons":
            for h in self.harpons[:]:
                h.mettre_a_jour()
                if h.touche(jeu.joueur):
                    jeu.mourir()
                    return
                if h.est_sorti():
                    self.harpons.remove(h)
            if not self.harpons:
                self.pattern_actuel = None
                self.cooldown_pattern = 90

        elif self.pattern_actuel == "ancre" and self.ancre is not None:
            self.ancre.mettre_a_jour()
            if self.ancre.touche(jeu.joueur):
                jeu.mourir()
                return
            if self.ancre.est_finie():
                self.ancre = None
                self.pattern_actuel = None
                self.cooldown_pattern = 95

    def dessiner(self, surface):
        for h in self.harpons:
            h.dessiner(surface)
        if self.ancre is not None:
            self.ancre.dessiner(surface)

        # Barre de vie du Pêcheur en haut de l'écran
        barre_w = round(LARGEUR * 0.65)
        barre_h = 14
        x = (LARGEUR - barre_w) // 2
        y = 54
        cadre = pygame.Rect(x, y, barre_w, barre_h)
        pygame.draw.rect(surface, (25, 20, 35), cadre, border_radius=4)

        ratio = max(0.0, self.pv / self.PV_MAX)
        rempli = pygame.Rect(x, y, round(barre_w * ratio), barre_h)
        pygame.draw.rect(surface, (220, 65, 65), rempli, border_radius=4)
        pygame.draw.rect(surface, (230, 240, 255), cadre, 2, border_radius=4)

        label = self.police.render(f"LE PÊCHEUR  {self.pv}/{self.PV_MAX} PV", True, (255, 210, 210))
        surface.blit(label, label.get_rect(midbottom=(LARGEUR // 2, y - 2)))
>>>>>>> 381e6f2755803cbe14c28d3ad59bc6c1df558a52
