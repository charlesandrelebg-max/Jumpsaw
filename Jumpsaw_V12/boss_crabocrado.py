import math
import random
import pygame
from constantes import LARGEUR, HAUTEUR, FPS
from sprites import charger


class Crapiquot:
    """Pic (2x plus gros) qui annonce sa position avec une flèche avant de sortir du sol, tue au toucher et disparaît au bout de 5 secondes."""

    DUREE_VIE = 5 * FPS
    DUREE_FLECHE = 45

    def __init__(self, x_centre):
        self.image = charger("crapiquots.png", 3.2)
        self.mask = pygame.mask.from_surface(self.image)
        self.fleche = charger("Fleche_gauche.png", 1.8)
        self.fleche = pygame.transform.rotate(self.fleche, 90)
        self.x_centre = round(x_centre)
        self.rect = self.image.get_rect(midbottom=(self.x_centre, HAUTEUR))
        self.age = 0

    @property
    def en_alerte_fleche(self):
        return self.age < self.DUREE_FLECHE

    def mettre_a_jour(self):
        self.age += 1

    def est_expire(self):
        return self.age >= self.DUREE_VIE

    def touche(self, joueur):
        if self.en_alerte_fleche:
            return False
        if not self.rect.colliderect(joueur.rect):
            return False
        decalage = (joueur.rect.x - self.rect.x, joueur.rect.y - self.rect.y)
        return self.mask.overlap(joueur.mask, decalage) is not None

    def dessiner(self, surface):
        if self.en_alerte_fleche:
            if (self.age // 5) % 2 == 0:
                decal_y = int(math.sin(self.age * 0.35) * 6)
                y_fleche = HAUTEUR - 28 + decal_y
                surface.blit(self.fleche, self.fleche.get_rect(center=(self.x_centre, y_fleche)))
            return
        # Clignote légèrement dans la dernière seconde avant de disparaître
        if self.age > self.DUREE_VIE - 45 and (self.age // 5) % 2 == 0:
            return
        surface.blit(self.image, self.rect)


class Craboomrang:
    """Sprite craboomrang.png pointe à gauche par défaut : orienté vers la direction de déplacement et charge si joueur au-dessus/dessous."""

    DUREE_ALERTE = 42

    def __init__(self, cote_depart, multiplicateur_vitesse=1.0):
        # cote_depart: -1 (part de la gauche vers la droite), 1 (part de la droite vers la gauche)
        self.cote_depart = 1 if cote_depart == 1 else -1
        self.base_gauche = charger("craboomrang.png", 1.7)
        self.vitesse_base = 3.2 * multiplicateur_vitesse
        if self.cote_depart == -1:
            self.x = -30.0
            self.vx = self.vitesse_base
            self.fleche = charger("Fleche_droite.png", 1.8)
        else:
            self.x = float(LARGEUR + 30)
            self.vx = -self.vitesse_base
            self.fleche = charger("Fleche_gauche.png", 1.8)

        self.y = float(random.randint(150, HAUTEUR - 120))
        self.vy = 0.0
        self.a_charge = False
        self.alerte = self.DUREE_ALERTE
        self.age = 0
        self._maj_sprite()

    @property
    def en_alerte(self):
        return self.alerte > 0

    def _maj_sprite(self):
        # Le PNG pointe vers la gauche (angle 180 deg) ; on calcule l'angle du vecteur (vx, vy)
        angle_deg = math.degrees(math.atan2(-self.vy, self.vx))
        # Si vx < 0 et vy == 0, angle_deg == 180 -> rotation de 0 deg par rapport à gauche
        rotation = angle_deg - 180.0
        self.image = pygame.transform.rotate(self.base_gauche, rotation)
        self.mask = pygame.mask.from_surface(self.image)
        self.rect = self.image.get_rect(center=(round(self.x), round(self.y)))

    def mettre_a_jour(self, joueur):
        self.age += 1
        if self.alerte > 0:
            self.alerte -= 1
            return

        # Se tourne et charge si le joueur se trouve au-dessus ou en dessous
        if not self.a_charge:
            dy = joueur.rect.centery - self.y
            if abs(dy) > 28:
                self.a_charge = True
                dx = joueur.rect.centerx - self.x
                dist = max(1.0, math.hypot(dx, dy))
                vitesse_charge = self.vitesse_base * 1.3
                self.vx = (dx / dist) * vitesse_charge
                self.vy = (dy / dist) * vitesse_charge

        self.x += self.vx
        self.y += self.vy
        self._maj_sprite()

    def est_sorti(self):
        if self.en_alerte:
            return False
        return (
            self.rect.right < -70
            or self.rect.left > LARGEUR + 70
            or self.rect.bottom < -70
            or self.rect.top > HAUTEUR + 70
        )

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
                decal_x = int(math.sin(self.age * 0.35) * 6)
                y_fleche = round(self.y)
                if self.cote_depart == -1:
                    x_fleche = 28 + decal_x
                else:
                    x_fleche = LARGEUR - 28 - decal_x
                surface.blit(self.fleche, self.fleche.get_rect(center=(x_fleche, y_fleche)))
            return
        surface.blit(self.image, self.rect)


class Crabocrado:
    """Boss de la zone 2 : Crabocrado."""

    PV_MAX = 12
    MAX_CRAPIQUOTS = 1

    def __init__(self, multiplicateur_vitesse=1.0):
        self.nom = "Crabocrado"
        self.fond_nom = "crabocrado.png"
        self.pv = self.PV_MAX
        self.multiplicateur_vitesse = multiplicateur_vitesse
        self.police = pygame.font.Font(None, 24)
        self.rect_boss = pygame.Rect(LARGEUR // 2 - 40, 72, 80, 40)

        self.crapiquots = []
        self.delai_prochain_crapiquot = 140

        self.craboomrangs = []
        self.craboomrangs_restants = 0
        self.delai_prochain_craboomrang = 0

        self.pattern_actuel = None
        self.cooldown_pattern = 75
        self.invuln_timer = 0
        self._dernier_pattern = None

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
        options = ["crabipattes_bombes", "craboomrangs"]
        if self._dernier_pattern in options:
            candidats = [p for p in options if p != self._dernier_pattern]
        else:
            candidats = options
        choix = random.choice(candidats)
        self._dernier_pattern = choix
        return choix

    def _spawn_crapiquot(self, joueur):
        if len(self.crapiquots) >= self.MAX_CRAPIQUOTS:
            return
        x = random.randint(50, LARGEUR - 50)
        if abs(x - joueur.rect.centerx) < 45:
            x = min(LARGEUR - 50, x + 75) if x < LARGEUR // 2 else max(50, x - 75)
        self.crapiquots.append(Crapiquot(x))

    def _demarrer_pattern_crabipattes_bombes(self, jeu, vit):
        # Premier pattern : bombes (2 min, 3 max)
        nb_total = random.randint(2, 3)
        echelle = jeu.etat.stats.echelle_scie
        for _ in range(nb_total):
            if hasattr(jeu, "compter_ennemis_hors_harpon") and jeu.compter_ennemis_hors_harpon() >= jeu.MAX_ENNEMIS_HORS_HARPON:
                break
            jeu.hamecons.append(jeu.Hamecon(vit, echelle=echelle, est_bombe=True))

    def _demarrer_pattern_craboomrangs(self):
        # Second pattern : craboomrangs réduits (1 à 2 max, plus espacés)
        self.craboomrangs_restants = random.randint(1, 2)
        self.delai_prochain_craboomrang = 12

    def mettre_a_jour(self, jeu):
        if self.invuln_timer > 0:
            self.invuln_timer -= 1

        # Un seul crapiquot à la fois, 2x plus gros, avec flèche d'alerte avant de sortir du sol
        if not self.crapiquots:
            self.delai_prochain_crapiquot -= 1
            if self.delai_prochain_crapiquot <= 0:
                self._spawn_crapiquot(jeu.joueur)
                self.delai_prochain_crapiquot = random.randint(150, 220)

        for c in self.crapiquots[:]:
            c.mettre_a_jour()
            if c.touche(jeu.joueur):
                jeu.mourir()
                return
            if c.est_expire():
                self.crapiquots.remove(c)

        if self.pattern_actuel is None:
            self.cooldown_pattern -= 1
            if self.cooldown_pattern <= 0:
                choix = self.choisir_pattern()
                self.pattern_actuel = choix
                _, vit = jeu.parametres_difficulte()
                if choix == "crabipattes_bombes":
                    self._demarrer_pattern_crabipattes_bombes(jeu, vit)
                    self.pattern_actuel = None
                    self.cooldown_pattern = 140
                elif choix == "craboomrangs":
                    self._demarrer_pattern_craboomrangs()

        if self.pattern_actuel == "craboomrangs":
            if self.craboomrangs_restants > 0:
                if self.delai_prochain_craboomrang > 0:
                    self.delai_prochain_craboomrang -= 1
                else:
                    self.craboomrangs_restants -= 1
                    cote = random.choice([-1, 1])
                    self.craboomrangs.append(Craboomrang(cote, self.multiplicateur_vitesse))
                    self.delai_prochain_craboomrang = 75

            for cb in self.craboomrangs[:]:
                cb.mettre_a_jour(jeu.joueur)
                if cb.touche(jeu.joueur):
                    jeu.encaisser_coup()
                    if jeu.perdu:
                        return
                if cb.est_sorti():
                    self.craboomrangs.remove(cb)

            if self.craboomrangs_restants <= 0 and not self.craboomrangs:
                self.pattern_actuel = None
                self.cooldown_pattern = 145

    def dessiner(self, surface):
        for c in self.crapiquots:
            c.dessiner(surface)
        for cb in self.craboomrangs:
            cb.dessiner(surface)

        barre_w = round(LARGEUR * 0.65)
        barre_h = 14
        x = (LARGEUR - barre_w) // 2
        y = 54
        cadre = pygame.Rect(x, y, barre_w, barre_h)
        pygame.draw.rect(surface, (25, 20, 35), cadre, border_radius=4)

        ratio = max(0.0, self.pv / self.PV_MAX)
        rempli = pygame.Rect(x, y, round(barre_w * ratio), barre_h)
        pygame.draw.rect(surface, (245, 130, 50), rempli, border_radius=4)
        pygame.draw.rect(surface, (230, 240, 255), cadre, 2, border_radius=4)

        label = self.police.render(f"CRABOCRADO  {self.pv}/{self.PV_MAX} PV", True, (255, 220, 185))
        surface.blit(label, label.get_rect(midbottom=(LARGEUR // 2, y - 2)))
