import os
import json
import random
import math
import pygame
from constantes import LARGEUR, HAUTEUR, COULEUR_TEXTE
from sprites import charger
from fond import Fond
from effets import Particules, TexteFlottant, Tremblement
from combo import Combo, SEUIL_ROUGE
from sons import Sons
from stats import GRAVITE
from police import police_pixel
from boss_pecheur import Pecheur, Ancre
from boss_murene import Murene
from boss_crabocrado import Crabocrado

FICHIER_CLASSEMENT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "classement.json")


def charger_classement():
    if not os.path.isfile(FICHIER_CLASSEMENT):
        return []
    try:
        with open(FICHIER_CLASSEMENT, "r", encoding="utf-8") as f:
            data = json.load(f)
        if isinstance(data, list):
            return sorted(
                [
                    {"nom": str(e.get("nom", "Joueur"))[:16], "score": int(e.get("score", 0))}
                    for e in data
                    if isinstance(e, dict)
                ],
                key=lambda x: x["score"],
                reverse=True,
            )[:10]
    except (OSError, ValueError, TypeError):
        pass
    return []


def ajouter_au_classement(nom, score):
    nom_propre = (nom or "").strip()[:16] or "Joueur"
    liste = charger_classement()
    liste.append({"nom": nom_propre, "score": int(score)})
    liste.sort(key=lambda x: x["score"], reverse=True)
    liste = liste[:10]
    try:
        with open(FICHIER_CLASSEMENT, "w", encoding="utf-8") as f:
            json.dump(liste, f, ensure_ascii=False, indent=2)
    except OSError:
        pass
    return liste


ECHELLE = 1.6
DYNAMISME = 1.6
DYNAMISME_SAUT = 1.15
GRAVITE_JOUEUR = GRAVITE * DYNAMISME_SAUT ** 2
GRAVITE_PIECE = 0.6
MAX_PIECES = 50
JUMP_BUFFER = 8
COYOTE_TIME = 7

INTERVALLE_DEPART = 90
INTERVALLE_MIN = 30
VITESSE_DEPART = 3.0
VITESSE_MAX = 6.2

FILET_DELAI_MIN = 480
FILET_DELAI_MAX = 840

WAVE_DELAI_MIN = 95
WAVE_DELAI_MAX = 165
WAVE_VITESSE_BASE = 14.5
MAX_WAVES_SIMULTANEES = 3

CHANCE_ANCRE_RARE = 0.0018
DELAI_MIN_ANCRE_RARE = 900

BIOMES = [
    {"nom": "Eaux claires", "fond": "Background_clair.png"},
    {"nom": "Récif corallien", "fond": "Background_corail.png"},
    {"nom": "Fosse marine", "fond": "Background_fosse.png"},
    {"nom": "Épave engloutie", "fond": "Background_epave.png"},
    {"nom": "Mer volcanique", "fond": "Background_volcanique.png"},
]

POUSSIERE = [(205, 195, 175), (170, 160, 145)]
FEU = [(255, 80, 50), (255, 160, 40), (255, 230, 120)]
OR = [(255, 215, 60), (255, 245, 170), (255, 255, 255)]
BLEUS = [(80, 160, 255), (160, 210, 255), (255, 255, 255)]
ROUGES = [(255, 70, 60), (255, 140, 80), (255, 230, 200)]
ELECTRIQUE = [(255, 255, 120), (150, 230, 255), (255, 255, 255)]
HAUT = (1.05 * math.pi, 1.95 * math.pi)
BAS = (0.1 * math.pi, 0.9 * math.pi)

MAX_ENNEMIS_HORS_HARPON = 6


class Joueur:
    DELAI_ANIM = round(6 / DYNAMISME)

    def __init__(self, x, y, stats):
        self.stats = stats
        self.VITESSE = stats.vitesse_sol * DYNAMISME
        self.VITESSE_AIR = stats.vitesse_air * DYNAMISME
        self.NB_SAUTS = stats.nb_sauts
        self.FORCE_SAUT = stats.force_saut * DYNAMISME_SAUT
        self.glissade = stats.glissade_active
        self.bonus_glissade = stats.bonus_glissade

        echelle = ECHELLE * stats.echelle_joueur
        self.img_droite = charger("perso_course_D.png", echelle)
        self.img_gauche = charger("perso_course_G.png", echelle)
        self.img_immobile = charger("perso_immobile.png", echelle)
        self.img_saut = charger("perso_saut.png", echelle)
        self.img_mort = charger("perso_mort.png", echelle)
        self.img_micourse_D = charger("perso_micourse_D.png", echelle)
        self.img_micourse_G = charger("perso_micourse_G.png", echelle)

        self.frames_droite = [self.img_droite, self.img_micourse_D]
        self.frames_gauche = [self.img_gauche, self.img_micourse_G]
        self.anim = 0

        self.x = float(x)
        self.y = float(y)
        self.image = self.img_immobile
        self.rect = self.image.get_rect(midbottom=(round(self.x), round(self.y)))
        self.mask = pygame.mask.from_surface(self.image)
        self.vx = 0.0
        self.vy = 0.0
        self.impact = 0.0
        self.au_sol = False
        self.sauts_restants = self.NB_SAUTS
        self.buffer_saut = 0
        self.coyote_timer = 0
        self.direction = 0
        self.mort = False

        self.dash_timer = 0
        self.dash_cd = 0
        self.dash_dir = 0
        self.invincible_timer = 0

        self.scale_x = 1.0
        self.scale_y = 1.0

    @property
    def hitbox(self):
        bonus = self.stats.bonus_hitbox_piece
        return self.rect.inflate(-round(8 * ECHELLE) + bonus, -round(4 * ECHELLE) + bonus)

    @property
    def est_invincible(self):
        return self.dash_timer > 0 or self.invincible_timer > 0

    def lancer_dash(self, direction):
        if self.mort or not self.stats.dash_actif or self.dash_cd > 0 or self.dash_timer > 0:
            return False
        self.dash_dir = direction
        self.dash_timer = 10
        self.dash_cd = self.stats.cooldown_dash
        self.vy = 0.0
        self.scale_x, self.scale_y = 1.32, 0.74
        return True

    def sauter(self):
        if self.mort:
            return False, False
        depuis_le_sol = self.au_sol or self.coyote_timer > 0
        if depuis_le_sol:
            self.vy = -self.FORCE_SAUT
            self.sauts_restants = self.NB_SAUTS - 1
            self.au_sol = False
            self.coyote_timer = 0
            self.buffer_saut = 0
            self.scale_x, self.scale_y = 0.78, 1.26
            return True, True
        if self.sauts_restants > 0:
            self.vy = -self.FORCE_SAUT
            self.sauts_restants -= 1
            self.au_sol = False
            self.buffer_saut = 0
            self.scale_x, self.scale_y = 0.80, 1.22
            return True, False
        return False, False

    def choisir_image(self):
        if self.mort:
            self.image = self.img_mort
        elif not self.au_sol:
            self.image = self.img_saut
        elif self.direction != 0:
            self.anim += 1
            frames = self.frames_droite if self.direction == 1 else self.frames_gauche
            self.image = frames[(self.anim // self.DELAI_ANIM) % len(frames)]
        else:
            self.anim = 0
            self.image = self.img_immobile

        self.rect = self.image.get_rect(midbottom=(round(self.x), round(self.y)))
        if self.rect.left < 0:
            self.rect.left = 0
            self.x = self.rect.centerx
            self.vx = 0.0
        if self.rect.right > LARGEUR:
            self.rect.right = LARGEUR
            self.x = self.rect.centerx
            self.vx = 0.0
        if self.rect.top < 0:
            self.rect.top = 0
            self.y = self.rect.bottom
            if self.vy < 0:
                self.vy = 0.0
        self.mask = pygame.mask.from_surface(self.image)

    def deplacer(self, touches, plateformes):
        etait_au_sol = self.au_sol

        if self.buffer_saut > 0:
            self.buffer_saut -= 1
        if self.coyote_timer > 0:
            self.coyote_timer -= 1
        if self.dash_cd > 0:
            self.dash_cd -= 1
        if self.invincible_timer > 0:
            self.invincible_timer -= 1

        self.scale_x += (1.0 - self.scale_x) * 0.22
        self.scale_y += (1.0 - self.scale_y) * 0.22

        if self.dash_timer > 0:
            self.dash_timer -= 1
            self.direction = self.dash_dir
            self.vx = self.dash_dir * (self.VITESSE * 2.5)
            self.vy = 0.0
            self.x += self.vx
            self.choisir_image()
            return

        self.direction = 0
        vitesse_cible = self.VITESSE if self.au_sol else self.VITESSE_AIR
        cible_vx = 0.0

        if touches[pygame.K_LEFT] or touches[pygame.K_q]:
            cible_vx = -vitesse_cible
            self.direction = -1
        if touches[pygame.K_RIGHT] or touches[pygame.K_d]:
            cible_vx = vitesse_cible
            self.direction = 1

        if self.glissade and self.au_sol:
            if cible_vx != 0:
                self.vx = cible_vx * self.bonus_glissade
            else:
                self.vx *= 0.92
                if abs(self.vx) < 0.2:
                    self.vx = 0.0
        else:
            self.vx = cible_vx

        self.x += self.vx

        gravite = GRAVITE_JOUEUR
        maintient_saut = touches[pygame.K_SPACE] or touches[pygame.K_UP] or touches[pygame.K_z]
        if self.stats.chute_lente_active and not self.au_sol and self.vy > 0 and maintient_saut:
            gravite *= self.stats.facteur_chute_lente

        self.vy += gravite
        self.y += self.vy
        self.au_sol = False

        if self.y >= HAUTEUR:
            self.y = HAUTEUR
            self.impact = self.vy
            self.vy = 0.0
            self.au_sol = True
            self.sauts_restants = self.NB_SAUTS
            self.coyote_timer = COYOTE_TIME
            if not etait_au_sol and self.impact > 3.5:
                force = min(0.32, self.impact * 0.025)
                self.scale_x = 1.0 + force
                self.scale_y = 1.0 - force * 0.85
        elif etait_au_sol and self.vy >= 0:
            self.coyote_timer = COYOTE_TIME

        self.choisir_image()

    def dessiner(self, surface):
        if self.invincible_timer > 0 and self.dash_timer == 0 and (self.invincible_timer // 4) % 2 == 0:
            return

        if abs(self.scale_x - 1.0) > 0.01 or abs(self.scale_y - 1.0) > 0.01:
            w = max(1, round(self.image.get_width() * self.scale_x))
            h = max(1, round(self.image.get_height() * self.scale_y))
            img = pygame.transform.scale(self.image, (w, h))
            rect = img.get_rect(midbottom=self.rect.midbottom)
            surface.blit(img, rect)
        else:
            surface.blit(self.image, self.rect)


class Hamecon:
    VITESSE_ROTATION = 8

    def __init__(self, vitesse, echelle=1.0, est_bombe=False, sprite_normal="Hamecon.png", sprite_flash=None):
        self.est_bombe = est_bombe
        self.destuctible = True
        nom_sprite = "bombe.png" if est_bombe else sprite_normal
        self.image_base = charger(nom_sprite, ECHELLE * echelle)
        self.image_flash = charger(sprite_flash, ECHELLE * echelle) if sprite_flash else None
        self.rayon = self.image_base.get_width() // 2

        self.x = random.randint(self.rayon, LARGEUR - self.rayon)
        self.y = self.rayon
        angle_depart = math.radians(7)
        signe = random.choice([-1, 1])
        self.vx = signe * vitesse * math.sin(angle_depart)
        self.vy = vitesse * math.cos(angle_depart)

        self.angle = 0
        self.age = 0
        self.a_rebondi = False
        self.condamne = False
        self.image_rouge = self._teinter_rouge(self.image_base)
        self._maj_image()

    @staticmethod
    def _teinter_rouge(image):
        rouge = image.copy()
        rouge.fill((255, 90, 90), special_flags=pygame.BLEND_RGB_MULT)
        rouge.fill((130, 0, 0), special_flags=pygame.BLEND_RGB_ADD)
        return rouge

    def set_condamne(self, valeur):
        if not self.destuctible:
            return
        self.condamne = valeur
        self._maj_image()

    def _courante_base(self):
        if self.condamne:
            return self.image_rouge
        if self.image_flash is not None and (self.age // 8) % 2 == 1:
            return self.image_flash
        return self.image_base

    def _maj_image(self):
        self.image = pygame.transform.rotate(self._courante_base(), self.angle)
        self.mask = pygame.mask.from_surface(self.image)
        self.rect = self.image.get_rect(center=(round(self.x), round(self.y)))

    def deplacer(self, joueur=None):
        self.age += 1
        self.x += self.vx
        self.y += self.vy
        self.angle = (self.angle + self.VITESSE_ROTATION) % 360

        if self.x - self.rayon < 0:
            self.x = self.rayon
            self.vx = -self.vx
        elif self.x + self.rayon > LARGEUR:
            self.x = LARGEUR - self.rayon
            self.vx = -self.vx

        if self.y + self.rayon >= HAUTEUR and self.vy > 0:
            self.y = HAUTEUR - self.rayon
            self.vy = -self.vy
            self.a_rebondi = True

        self._maj_image()

    def est_sortie(self):
        return self.a_rebondi and self.rect.bottom < 0

    def touche(self, joueur):
        if not self.rect.colliderect(joueur.rect):
            return False
        decalage = (joueur.rect.x - self.rect.x, joueur.rect.y - self.rect.y)
        return self.mask.overlap(joueur.mask, decalage) is not None

    def dessiner(self, surface):
        surface.blit(self.image, self.rect)


class Doublamecon(Hamecon):
    """Double hameçon légèrement attiré vers le joueur tant qu'il n'a pas touché le sol."""

    ATTRACTION_X = 0.085

    def __init__(self, vitesse, echelle=1.0):
        super().__init__(
            vitesse,
            echelle=echelle,
            est_bombe=False,
            sprite_normal="Doublamecon.png",
            sprite_flash=None,
        )

    def deplacer(self, joueur=None):
        if not self.a_rebondi and joueur is not None:
            dx = joueur.rect.centerx - self.x
            if abs(dx) > 4:
                self.vx += math.copysign(self.ATTRACTION_X, dx)
                vitesse_max_x = abs(self.vy) * 0.75 + 1.8
                self.vx = max(-vitesse_max_x, min(vitesse_max_x, self.vx))
        super().deplacer(joueur=joueur)


class Luminohamecon(Hamecon):
    """Hameçon de la Fosse marine : visible quand il est électro, allumé ou dans la lumière du joueur."""

    DUREE_BRILLE = 90
    DUREE_ETEINT = 180

    def __init__(self, vitesse, echelle=1.0):
        self.allume = True
        self.dans_lumiere = False
        self.electro = False
        self.image_nuit_base = charger("Hamecon.png", ECHELLE * echelle)
        self.image_lumiere_base = charger("electramecon.png", ECHELLE * echelle)
        self.image_rouge = self._teinter_rouge(self.image_lumiere_base)
        super().__init__(
            vitesse,
            echelle=echelle,
            est_bombe=False,
            sprite_normal="Hamecon.png",
            sprite_flash=None,
        )
        self._maj_image()

    @property
    def est_electro(self):
        return bool(self.electro or self.condamne)

    @property
    def eclaire(self):
        return self.allume or self.dans_lumiere or self.est_electro

    def _courante_base(self):
        if self.condamne:
            return self.image_rouge
        if self.eclaire:
            return self.image_lumiere_base
        return self.image_nuit_base

    def mettre_a_jour_lumiere(self, centre_joueur, rayon_lumiere):
        cycle = self.age % (self.DUREE_BRILLE + self.DUREE_ETEINT)
        self.allume = cycle < self.DUREE_BRILLE
        dist = math.hypot(self.x - centre_joueur[0], self.y - centre_joueur[1])
        self.dans_lumiere = dist <= rayon_lumiere
        self._maj_image()

    def dessiner(self, surface):
        if not self.eclaire:
            return
        super().dessiner(surface)


class Filet:
    """Obstacle horizontal (filet ou wave) avec alerte puis balayage latéral."""

    DUREE_ALERTE = 85
    VITESSE = 10.5

    def __init__(
        self,
        direction=None,
        multiplicateur_vitesse=1.0,
        sprite_gauche="filet.png",
        sprite_droit=None,
        echelle=ECHELLE * 1.15,
        vitesse_base=VITESSE,
        duree_alerte=DUREE_ALERTE,
        y_bas=None,
    ):
        self.direction = direction if direction in (-1, 1) else random.choice([-1, 1])
        self.vitesse = vitesse_base * multiplicateur_vitesse
        self.alerte = duree_alerte
        self.age = 0

        if sprite_droit is not None:
            nom = sprite_droit if self.direction == 1 else sprite_gauche
            self.image = charger(nom, echelle)
        else:
            img = charger(sprite_gauche, echelle)
            self.image = pygame.transform.flip(img, True, False) if self.direction == 1 else img

        self.mask = pygame.mask.from_surface(self.image)
        self.fleche = charger("Fleche_droite.png" if self.direction == 1 else "Fleche_gauche.png", 1.8)

        if self.direction == 1:
            self.x = float(-self.image.get_width())
        else:
            self.x = float(LARGEUR)
        self.y_bas = HAUTEUR if y_bas is None else y_bas
        self.rect = self.image.get_rect(bottomleft=(round(self.x), self.y_bas))

    @property
    def en_alerte(self):
        return self.alerte > 0

    def mettre_a_jour(self):
        self.age += 1
        if self.alerte > 0:
            self.alerte -= 1
            return
        self.x += self.vitesse * self.direction
        self.rect.bottomleft = (round(self.x), self.y_bas)

    def est_fini(self):
        if self.en_alerte:
            return False
        if self.direction == 1:
            return self.rect.left > LARGEUR
        return self.rect.right < 0

    def touche(self, joueur):
        if self.en_alerte:
            return False
        if not self.rect.colliderect(joueur.rect):
            return False
        decalage = (joueur.rect.x - self.rect.x, joueur.rect.y - self.rect.y)
        return self.mask.overlap(joueur.mask, decalage) is not None

    def dessiner(self, surface):
        if self.en_alerte:
            periode = 4 if self.alerte < 30 else 8
            if (self.age // periode) % 2 == 0:
                y_fleche = self.y_bas - self.image.get_height() // 2
                decalage = int(math.sin(self.age * 0.35) * 6)
                if self.direction == 1:
                    pos = (26 + decalage, y_fleche)
                else:
                    pos = (LARGEUR - 26 - decalage, y_fleche)
                surface.blit(self.fleche, self.fleche.get_rect(center=pos))
                pos2 = (pos[0] + self.direction * 24, y_fleche)
                surface.blit(self.fleche, self.fleche.get_rect(center=pos2))
            return

        surface.blit(self.image, self.rect)


class Wave(Filet):
    """Vague rapide de la zone corail et de la fosse marine."""

    DUREE_ALERTE = 50
    VITESSE = WAVE_VITESSE_BASE

    def __init__(self, direction=None, multiplicateur_vitesse=1.0):
        hauteur_wave = random.randint(120, HAUTEUR)
        super().__init__(
            direction=direction,
            multiplicateur_vitesse=multiplicateur_vitesse,
            sprite_gauche="wave_G.png",
            sprite_droit="wave_D.png",
            echelle=ECHELLE * 1.25,
            vitesse_base=WAVE_VITESSE_BASE,
            duree_alerte=self.DUREE_ALERTE,
            y_bas=hauteur_wave,
        )


class Explosion:
    DUREE = 20

    def __init__(self, x, y, couleur=(255, 220, 80), rayon_max=30):
        self.x = x
        self.y = y
        self.age = 0
        self.couleur = couleur
        self.rayon_max = rayon_max

    def mettre_a_jour(self):
        self.age += 1

    def est_finie(self):
        return self.age >= self.DUREE

    def dessiner(self, surface):
        t = self.age / self.DUREE
        pygame.draw.circle(surface, self.couleur, (round(self.x), round(self.y)),
                           round((8 + self.rayon_max * t) * ECHELLE), max(1, round(6 * (1 - t) * ECHELLE)))


class Piece:
    def __init__(self, plateformes):
        self.image = charger("coin.png", ECHELLE)
        self.rect = self.image.get_rect()
        self.repositionner(plateformes)

    def repositionner(self, plateformes):
        self.rect.x = random.randint(0, LARGEUR - self.rect.width)
        self.rect.bottom = HAUTEUR - random.randint(0, 50)

    def dessiner(self, surface):
        surface.blit(self.image, self.rect)


class PieceLachee:
    DUREE_VIE = 600
    CLIGNOTE = 120

    def __init__(self, x, y, vx=0.0, vy=-5.0):
        self.image = charger("coin.png", ECHELLE)
        self.rect = self.image.get_rect()
        self.x = float(x)
        self.y = float(y)
        self.vx = vx
        self.vy = vy
        self.age = 0
        self.rect.center = (round(self.x), round(self.y))

    def deplacer(self, cible=None, portee_aimant=0):
        self.age += 1

        attire = False
        if cible is not None and portee_aimant > 0:
            dx = cible[0] - self.x
            dy = cible[1] - self.y
            dist = math.hypot(dx, dy)
            if 1.0 < dist <= portee_aimant:
                attire = True
                vitesse_aimant = 7.5
                self.vx = (dx / dist) * vitesse_aimant
                self.vy = (dy / dist) * vitesse_aimant
                self.x += self.vx
                self.y += self.vy

        if not attire:
            self.vy += GRAVITE_PIECE
            self.x += self.vx
            self.y += self.vy

            moitie = self.rect.width // 2
            if self.x < moitie:
                self.x = moitie
                self.vx = -self.vx * 0.6
            elif self.x > LARGEUR - moitie:
                self.x = LARGEUR - moitie
                self.vx = -self.vx * 0.6

            sol = HAUTEUR - self.rect.height // 2
            if self.y >= sol:
                if self.vy > 0:
                    self.y = sol
                    self.vy = -self.vy * 0.5
                    if abs(self.vy) < 1:
                        self.vy = 0
                self.vx *= 0.85

        self.rect.center = (round(self.x), round(self.y))

    def est_perdue(self):
        return self.age >= self.DUREE_VIE

    def dessiner(self, surface):
        if self.age > self.DUREE_VIE - self.CLIGNOTE and (self.age // 6) % 2:
            return
        surface.blit(self.image, self.rect)


class Jeu:
    Filet = Filet
    Hamecon = Hamecon
    MAX_ENNEMIS_HORS_HARPON = MAX_ENNEMIS_HORS_HARPON

    def __init__(self, etat):
        self.etat = etat
        self.police = police_pixel(22)
        self.police_petite = police_pixel(18)
        self.police_grande = police_pixel(34)
        self.plateformes = []
        self.combo = Combo()
        self.sons = Sons()

        self.fonds_zones = {
            b["fond"]: Fond(b["fond"], LARGEUR, HAUTEUR) for b in BIOMES
        }
        self.fonds_boss = {
            nom: Fond(nom, LARGEUR, HAUTEUR)
            for nom in ("pecheur_3.png", "murene.png", "crabocrado.png")
        }
        self.fond_zone = self.fonds_zones["Background_clair.png"]
        self.fond_courant = self.fond_zone
        self.buffer_code_secret = ""
        self.dernier_boss_combattu = Pecheur

        # États de victoire après un boss
        self.victoire_boss_nom = None
        self.fin_demo_active = False
        self.nom_joueur_classement = ""
        self.score_enregistre_classement = False
        self.rect_input_nom = pygame.Rect(LARGEUR // 2 - 135, HAUTEUR // 2 - 14, 270, 38)
        self.rect_btn_valider_nom = pygame.Rect(LARGEUR // 2 - 110, HAUTEUR // 2 + 34, 220, 36)
        self.rect_btn_menu_victoire = pygame.Rect(LARGEUR // 2 - 115, HAUTEUR // 2 + 82, 230, 38)

        img_go = charger("game_ova.png")
        w, h = img_go.get_size()
        echelle = max(1, min(int(LARGEUR * 0.80) // max(1, w), 4))
        self.img_game_over = pygame.transform.scale(img_go, (w * echelle, h * echelle))

        self.voile = pygame.Surface((LARGEUR, HAUTEUR), pygame.SRCALPHA)
        self.voile.fill((0, 0, 0, 175))

        self._obs_w = max(1, LARGEUR // 2)
        self._obs_h = max(1, HAUTEUR // 2)
        self.calque_obscurite = pygame.Surface((self._obs_w, self._obs_h), pygame.SRCALPHA)
        self._cache_fondu = {}

        self.reinitialiser(compter_game=False)

    def _masque_fondu(self, rayon_half, alpha_max=246):
        rayon_cle = max(6, int(rayon_half))
        cle = (rayon_cle, alpha_max)
        cached = self._cache_fondu.get(cle)
        if cached is not None:
            return cached

        taille = rayon_cle * 2
        surf = pygame.Surface((taille, taille), pygame.SRCALPHA)
        surf.fill((3, 5, 14, alpha_max))

        pas = max(1, rayon_cle // 12)
        for r in range(rayon_cle, 0, -pas):
            t = r / rayon_cle
            fondu = t * t * (3.0 - 2.0 * t)
            a = int(alpha_max * fondu)
            pygame.draw.circle(surf, (3, 5, 14, a), (rayon_cle, rayon_cle), r)
        pygame.draw.circle(surf, (0, 0, 0, 0), (rayon_cle, rayon_cle), max(2, pas))

        self._cache_fondu[cle] = surf
        return surf

    def _tamponner_lumiere(self, pos, rayon_half, alpha_max=246):
        masque = self._masque_fondu(rayon_half, alpha_max)
        r_cle = masque.get_width() // 2
        x = (pos[0] // 2) - r_cle
        y = (pos[1] // 2) - r_cle
        self.calque_obscurite.blit(masque, (x, y), special_flags=pygame.BLEND_RGBA_MIN)

    @property
    def biome_actuel(self):
        idx = self.etat.biome_index % len(BIOMES)
        return BIOMES[idx]

    @property
    def est_fosse_marine(self):
        return self.biome_actuel["nom"] == "Fosse marine"

    @property
    def numero_plongee(self):
        return max(1, self.etat.nb_games)

    def _appliquer_fond_biome(self):
        fond_biome = self.fonds_zones.get(self.biome_actuel["fond"])
        self.fond_courant = fond_biome if fond_biome is not None else self.fond_zone

    def compter_ennemis_hors_harpon(self):
        total = len(self.hamecons) + len(self.waves)
        if self.filet is not None:
            total += 1
        if self.ancre_rare is not None:
            total += 1
        if isinstance(self.boss, Crabocrado):
            total += len(self.boss.crapiquots) + len(self.boss.craboomrangs)
        elif isinstance(self.boss, Murene):
            total += len(self.boss.ancres_elec) + len(self.boss.electrohamecons)
        return total

    def _harpon_present(self):
        return bool(getattr(self.boss, "harpons", None)) or bool(getattr(self.boss, "ancres_elec", None))

    def _purger_hors_harpon(self):
        self.hamecons.clear()
        self.filet = None
        self.waves.clear()
        self.ancre_rare = None
        if self.boss is not None:
            if hasattr(self.boss, "ancre"):
                self.boss.ancre = None
            if hasattr(self.boss, "ancre_sequence"):
                self.boss.ancre_sequence = None
            if hasattr(self.boss, "hamecons_restants_sequence"):
                self.boss.hamecons_restants_sequence = 0
            if hasattr(self.boss, "bombes_restantes_sequence"):
                self.boss.bombes_restantes_sequence = 0
            if hasattr(self.boss, "crapiquots"):
                self.boss.crapiquots.clear()
            if hasattr(self.boss, "craboomrangs"):
                self.boss.craboomrangs.clear()
            if hasattr(self.boss, "electrohamecons"):
                self.boss.electrohamecons.clear()

    def reinitialiser(self, compter_game=True):
        stats = self.etat.stats
        self._appliquer_fond_biome()

        self.joueur = Joueur(LARGEUR // 2, HAUTEUR, stats)
        self.boucliers = stats.boucliers_depart
        self.timer_pile = stats.intervalle_pile
        self.dernier_tap_gauche = -999
        self.dernier_tap_droite = -999

        self.hamecons = []
        self.filet = None
        self.direction_filet = random.choice([-1, 1])
        self.prochain_filet = random.randint(FILET_DELAI_MIN, FILET_DELAI_MAX)

        self.waves = []
        self.direction_wave = random.choice([-1, 1])
        self.prochain_wave = random.randint(WAVE_DELAI_MIN, WAVE_DELAI_MAX)

        self.ancre_rare = None
        self.dernier_spawn_ancre_rare = -DELAI_MIN_ANCRE_RARE

        self.explosions = []
        self.pieces_lachees = []
        self.franchis = set()
        self.piece = Piece(self.plateformes)
        self.particules = Particules()
        self.textes = []
        self.tremblement = Tremblement()
        self.combo.perdre()
        self.gel = 0
        self.score = 0
        self.record_initial = self.etat.score
        self.record_annonce = False
        self.temps = 0
        self.boss = None
        self.multiplicateur_vitesse_ennemis = 1.0
        self.bonus_apparitions = 0
        self.prochain_hamecon = INTERVALLE_DEPART
        self.perdu = False
        self.mort_contre_boss = False
        self.en_pause = False

        self.victoire_boss_nom = None
        self.fin_demo_active = False
        self.score_enregistre_classement = False

        self.hamecons_detruits = 0
        self.meilleur_combo = 0
        self.pieces_gagnees = 0
        self.interets_gagnes = 0
        self.boss_battus = 0

        if compter_game:
            self.etat.nb_games += 1
            self.etat.sauvegarder()
            self.verifier_apparition_boss()

    def _appliquer_code_secret(self, code):
        if code == "b1":
            classe_cible = self.dernier_boss_combattu or Pecheur
            self._activer_boss_direct(classe_cible, label_override=f"CODE B1 : {classe_cible.__name__.upper()} !")
            self.texte(LARGEUR // 2, HAUTEUR // 3 + 30, "CODE SECRET : DERNIER BOSS", (255, 225, 90))
            return True
        if code == "m2":
            self.etat.nb_games = 6
            self.etat.biome_index = 1
            self._appliquer_fond_biome()
            self.boss = None
            self.perdu = False
            self.mort_contre_boss = False
            self.joueur.mort = False
            self.joueur.choisir_image()
            self.etat.sauvegarder()
            self.texte(LARGEUR // 2, HAUTEUR // 3, "CODE M2 : G6 (MONDE 2) !", (120, 240, 255), grand=True)
            return True
        if code == "b2c":
            self.etat.nb_games = max(self.etat.nb_games, 6)
            self.etat.biome_index = 1
            self._appliquer_fond_biome()
            self._activer_boss_direct(Crabocrado, label_override="CODE B2C : CRABOCRADO !")
            return True
        if code == "b2m" or code == "b3m":
            self.etat.nb_games = max(self.etat.nb_games, 15)
            self.etat.biome_index = 2
            self._appliquer_fond_biome()
            self._activer_boss_direct(Murene, label_override="CODE MURÈNE (ZONE 3) !")
            return True
        if code == "m3":
            self.etat.nb_games = max(self.etat.nb_games, 11)
            self.etat.biome_index = 2
            self._appliquer_fond_biome()
            self.boss = None
            self.perdu = False
            self.mort_contre_boss = False
            self.joueur.mort = False
            self.joueur.choisir_image()
            self.etat.sauvegarder()
            self.texte(LARGEUR // 2, HAUTEUR // 3, "CODE M3 : ZONE 3 !", (120, 240, 255), grand=True)
            return True
        if code == "m4":
            self.etat.nb_games = max(self.etat.nb_games, 16)
            self.etat.biome_index = 3
            self._appliquer_fond_biome()
            self.boss = None
            self.perdu = False
            self.mort_contre_boss = False
            self.joueur.mort = False
            self.joueur.choisir_image()
            self.etat.sauvegarder()
            self.texte(LARGEUR // 2, HAUTEUR // 3, "CODE M4 : ZONE 4 !", (120, 240, 255), grand=True)
            return True
        if code == "m5":
            self.etat.nb_games = max(self.etat.nb_games, 21)
            self.etat.biome_index = 4
            self._appliquer_fond_biome()
            self.boss = None
            self.perdu = False
            self.mort_contre_boss = False
            self.joueur.mort = False
            self.joueur.choisir_image()
            self.etat.sauvegarder()
            self.texte(LARGEUR // 2, HAUTEUR // 3, "CODE M5 : ZONE 5 !", (120, 240, 255), grand=True)
            return True
        return False

    def _terminer_ecran_victoire_vers_menu(self):
        self.victoire_boss_nom = None
        self.fin_demo_active = False
        self.perdu = True
        self.en_pause = False
        return "menu"

    def _enregistrer_score_demo(self):
        if not self.score_enregistre_classement:
            ajouter_au_classement(self.nom_joueur_classement, self.score)
            self.score_enregistre_classement = True

    def gerer_evenement(self, event):
        # Gestion prioritaire de l'écran de victoire de boss / fin de démo
        if self.victoire_boss_nom is not None:
            if self.fin_demo_active:
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_BACKSPACE and not self.score_enregistre_classement:
                        self.nom_joueur_classement = self.nom_joueur_classement[:-1]
                        return None
                    if event.key == pygame.K_RETURN:
                        if not self.score_enregistre_classement:
                            self._enregistrer_score_demo()
                            return None
                        return self._terminer_ecran_victoire_vers_menu()
                    if (
                        not self.score_enregistre_classement
                        and event.unicode
                        and event.unicode.isprintable()
                        and len(self.nom_joueur_classement) < 16
                    ):
                        self.nom_joueur_classement += event.unicode
                        return None
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    if self.rect_btn_valider_nom.collidepoint(event.pos) and not self.score_enregistre_classement:
                        self._enregistrer_score_demo()
                        return None
                    if self.rect_btn_menu_victoire.collidepoint(event.pos):
                        if not self.score_enregistre_classement and self.nom_joueur_classement.strip():
                            self._enregistrer_score_demo()
                        return self._terminer_ecran_victoire_vers_menu()
                return None

            # Victoire sur un boss hors fin de démo (Pêcheur, Crabocrado...)
            if event.type == pygame.KEYDOWN and event.key in (pygame.K_RETURN, pygame.K_SPACE):
                return self._terminer_ecran_victoire_vers_menu()
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if self.rect_btn_menu_victoire.collidepoint(event.pos):
                    return self._terminer_ecran_victoire_vers_menu()
            return None

        if event.type == pygame.KEYDOWN:
            if event.unicode and event.unicode.isalnum():
                self.buffer_code_secret = (self.buffer_code_secret + event.unicode.lower())[-5:]
                for code in ("b2c", "b2m", "b3m", "b1", "m5", "m4", "m3", "m2"):
                    if self.buffer_code_secret.endswith(code):
                        self.buffer_code_secret = ""
                        if self._appliquer_code_secret(code):
                            return None

            if event.key == pygame.K_p and not self.perdu:
                self.en_pause = not self.en_pause
                return None

            if self.en_pause:
                return None

            if not self.perdu and self.etat.stats.dash_actif:
                if event.key in (pygame.K_LEFT, pygame.K_q):
                    if self.temps - self.dernier_tap_gauche <= 15:
                        if self.joueur.lancer_dash(-1):
                            self.particules.emettre(self.joueur.rect.centerx, self.joueur.rect.centery,
                                                    14, FEU, vitesse=(2, 5), taille=(4, 7), vie=(10, 18), gravite=0.0)
                    self.dernier_tap_gauche = self.temps
                elif event.key in (pygame.K_RIGHT, pygame.K_d):
                    if self.temps - self.dernier_tap_droite <= 15:
                        if self.joueur.lancer_dash(1):
                            self.particules.emettre(self.joueur.rect.centerx, self.joueur.rect.centery,
                                                    14, FEU, vitesse=(2, 5), taille=(4, 7), vie=(10, 18), gravite=0.0)
                    self.dernier_tap_droite = self.temps

            if event.key in (pygame.K_SPACE, pygame.K_UP, pygame.K_z):
                reussi, depuis_le_sol = self.joueur.sauter()
                if reussi:
                    self.effet_saut(depuis_le_sol)
                    self.sons.jouer("saut" if depuis_le_sol else "double_saut")
                    self._appliquer_onde_saut()
                elif not self.perdu:
                    self.joueur.buffer_saut = JUMP_BUFFER
            if event.key == pygame.K_r and self.perdu:
                self.reinitialiser(compter_game=True)
        elif event.type == pygame.KEYUP and not self.en_pause:
            if event.key in (pygame.K_SPACE, pygame.K_UP, pygame.K_z):
                if self.joueur.vy < 0:
                    self.joueur.vy *= 0.55
        return None

    def _appliquer_onde_saut(self):
        rayon = self.etat.stats.rayon_onde_saut
        if rayon <= 0:
            return
        jx, jy = self.joueur.rect.center
        self.explosions.append(Explosion(jx, jy, couleur=(160, 230, 255), rayon_max=round(rayon / ECHELLE)))
        touches = [h for h in self.hamecons if h.destuctible and math.hypot(h.x - jx, h.y - jy) <= rayon]
        if touches:
            self.detruire_hamecons(touches)

    def _declencher_pile(self):
        destructibles = [h for h in self.hamecons if h.destuctible]
        if not destructibles:
            return
        jx, jy = self.joueur.rect.center
        tries = sorted(destructibles, key=lambda h: math.hypot(h.x - jx, h.y - jy))
        nb_cibles = min(len(tries), 2 + self.etat.stats.pouvoirs.get("pile", 0))
        cibles = tries[:nb_cibles]
        for h in cibles:
            self.particules.emettre(h.x, h.y, 16, ELECTRIQUE, vitesse=(2, 6), taille=(3, 7), vie=(12, 22), gravite=0.0)
        self.texte(jx, jy - 45, "DÉCHARGE !", (255, 245, 90))
        self.detruire_hamecons(cibles)

    def texte(self, x, y, contenu, couleur, grand=False):
        if len(self.textes) < 28:
            police = self.police_grande if grand else self.police_petite
            self.textes.append(TexteFlottant(x, y, contenu, couleur, police))

    def effet_saut(self, depuis_le_sol):
        x, y = self.joueur.rect.midbottom
        if depuis_le_sol:
            self.particules.emettre(x, y, 8, POUSSIERE, vitesse=(1, 3.5), angle=HAUT,
                                    taille=(4, 8), vie=(14, 24), gravite=0.04)
        else:
            self.particules.emettre(x, y, 10, BLEUS, vitesse=(1.5, 4), angle=BAS,
                                    taille=(3, 6), vie=(10, 20), gravite=0.0)

    def effets_deplacement(self, etait_au_sol):
        j = self.joueur
        x, y = j.rect.midbottom
        if j.au_sol and not etait_au_sol:
            if j.impact > 7:
                self.particules.emettre(x, y, min(16, int(j.impact)), POUSSIERE,
                                        vitesse=(2, 5), angle=(math.pi, 2 * math.pi),
                                        taille=(4, 8), vie=(14, 26), gravite=0.04)
        elif j.au_sol and j.direction != 0 and self.temps % 5 == 0:
            self.particules.emettre(x - j.direction * j.rect.width * 0.3, y, 1, POUSSIERE,
                                    vitesse=(0.5, 1.5), angle=HAUT, taille=(3, 6),
                                    vie=(10, 18), gravite=0.02)

    def effet_palier(self, mult):
        x, y = self.joueur.rect.center
        rouge = mult >= SEUIL_ROUGE
        self.particules.emettre(x, y, 28, ROUGES if rouge else BLEUS, vitesse=(3, 8),
                                taille=(4, 8), vie=(20, 36), gravite=0.05)
        self.texte(x, y - 50, f"COMBO x{mult} !", (255, 90, 80) if rouge else (120, 190, 255),
                   grand=True)
        self.sons.jouer("combo")

        bonus_peinture = self.etat.stats.bonus_palier_combo
        if bonus_peinture > 0:
            self.score += bonus_peinture
            self.etat.maj_meilleur_score(self.score)
            self.texte(x, y - 80, f"+{bonus_peinture} PEINTURE", (255, 130, 210))

    def gagner_argent(self, position):
        valeur = self.etat.stats.valeur_piece
        self.etat.money += valeur
        self.pieces_gagnees += valeur
        self.particules.emettre(position[0], position[1], 8, OR, vitesse=(1, 4),
                                taille=(3, 5), vie=(10, 20), gravite=0.0)
        self.texte(position[0], position[1] - 18, f"+{valeur} $", (255, 225, 90))
        self.sons.jouer("piece")

    def encaisser_coup(self):
        if self.joueur.est_invincible:
            return
        if self.boucliers > 0:
            self.boucliers -= 1
            self.joueur.invincible_timer = 90
            jx, jy = self.joueur.rect.center
            self.explosions.append(Explosion(jx, jy, couleur=(100, 210, 255), rayon_max=55))
            self.particules.emettre(jx, jy, 26, BLEUS, vitesse=(2, 7), taille=(4, 8), vie=(16, 30), gravite=0.05)
            self.texte(jx, jy - 35, "BOUCLIER !", (100, 210, 255), grand=True)
            self.tremblement.secouer(7)
            self.sons.jouer("explosion")
            self.hamecons = [h for h in self.hamecons if math.hypot(h.x - jx, h.y - jy) > 95]
            return
        self.mourir()

    def mourir(self):
        contre_boss = self.boss is not None
        self.mort_contre_boss = contre_boss
        self.perdu = True
        self.en_pause = False
        self.joueur.mort = True
        self.joueur.choisir_image()
        x, y = self.joueur.rect.center
        self.particules.emettre(x, y, 40, FEU + OR, vitesse=(2, 9), taille=(4, 9),
                                vie=(24, 44), gravite=0.25)
        self.combo.perdre()
        self.sons.jouer("mort")

        self.etat.maj_meilleur_score(self.score)

        if contre_boss:
            self.etat.reinitialiser_apres_defaite_boss()
            self._appliquer_fond_biome()
        else:
            mult_pain = self.etat.stats.interet_fin_partie
            if mult_pain > 0 and self.etat.money >= 10:
                interet = (self.etat.money // 10) * mult_pain
                self.etat.money += interet
                self.interets_gagnes = interet
            self.etat.stats.renouveler_shop()
            self.etat.sauvegarder()

    def maj_effets(self):
        self.particules.mettre_a_jour()
        self.tremblement.mettre_a_jour()
        for t in self.textes[:]:
            t.mettre_a_jour()
            if t.est_finie():
                self.textes.remove(t)
        for e in self.explosions[:]:
            e.mettre_a_jour()
            if e.est_finie():
                self.explosions.remove(e)

    def parametres_difficulte(self):
        secondes = self.temps / 60.0
        progression = min(1.0, secondes / 110.0 + self.score / 220.0)
        facteur_app = 1.0 + self.bonus_apparitions * 0.2
        intervalle = max(
            18,
            round((INTERVALLE_DEPART - (INTERVALLE_DEPART - INTERVALLE_MIN) * progression) / facteur_app),
        )
        vitesse_base = VITESSE_DEPART + (VITESSE_MAX - VITESSE_DEPART) * progression
        vitesse = vitesse_base * self.multiplicateur_vitesse_ennemis * self.etat.stats.mult_vitesse_ennemis
        return intervalle, vitesse

    def spawn_hamecon(self, vitesse, autoriser_bombe=False):
        if self.compter_ennemis_hors_harpon() >= self.MAX_ENNEMIS_HORS_HARPON:
            return
        echelle = self.etat.stats.echelle_scie
        est_bombe = autoriser_bombe and (random.random() < 0.35)

        if est_bombe:
            self.hamecons.append(Hamecon(vitesse, echelle=echelle, est_bombe=True))
            return

        if self.biome_actuel["nom"] == "Récif corallien":
            self.hamecons.append(Doublamecon(vitesse * 1.05, echelle=echelle))
            return

        if self.est_fosse_marine:
            self.hamecons.append(Luminohamecon(vitesse, echelle=echelle))
            return

        self.hamecons.append(Hamecon(vitesse, echelle=echelle, est_bombe=False))

    def _creer_boss_pour_biome(self, vitesse_boss):
        nom_zone = self.biome_actuel["nom"]
        if nom_zone == "Récif corallien":
            return Crabocrado(multiplicateur_vitesse=vitesse_boss)
        if nom_zone == "Fosse marine":
            return Murene(multiplicateur_vitesse=vitesse_boss)
        return Pecheur(multiplicateur_vitesse=vitesse_boss)

    def _activer_boss_direct(self, classe_boss, label_override=None):
        vitesse_boss = self.multiplicateur_vitesse_ennemis * self.etat.stats.mult_vitesse_ennemis
        self.boss = classe_boss(multiplicateur_vitesse=vitesse_boss)
        self.dernier_boss_combattu = classe_boss
        self.perdu = False
        self.mort_contre_boss = False
        self.joueur.mort = False
        self.joueur.choisir_image()
        msg = label_override if label_override else f"{self.boss.nom.upper()} APPROCHE !"
        self.texte(LARGEUR // 2, HAUTEUR // 3, msg, (255, 95, 95), grand=True)
        self.tremblement.secouer(8)

    def verifier_apparition_boss(self):
        if self.boss is None and self.etat.nb_games > 0 and self.etat.nb_games % 5 == 0:
            vitesse_boss = self.multiplicateur_vitesse_ennemis * self.etat.stats.mult_vitesse_ennemis
            boss_instance = self._creer_boss_pour_biome(vitesse_boss)
            self.boss = boss_instance
            self.dernier_boss_combattu = type(boss_instance)
            self.texte(LARGEUR // 2, HAUTEUR // 3, f"{self.boss.nom.upper()} APPROCHE !", (255, 95, 95), grand=True)
            self.tremblement.secouer(8)

    def gerer_victoire_boss(self):
        if self.boss is not None and self.boss.est_vaincu:
            boss_vaincu = self.boss
            self.boss = None
            self.boss_battus += 1
            self.multiplicateur_vitesse_ennemis *= 1.18
            self.bonus_apparitions += 1
            self.score += 50

            self.hamecons.clear()
            self.filet = None
            self.waves.clear()
            self.ancre_rare = None
            self.prochain_wave = random.randint(WAVE_DELAI_MIN, WAVE_DELAI_MAX)

            self.etat.biome_index = (self.etat.biome_index + 1) % len(BIOMES)
            self._appliquer_fond_biome()

            self.etat.maj_meilleur_score(self.score)
            self.etat.sauvegarder()
            self.tremblement.secouer(10)

            self.victoire_boss_nom = getattr(boss_vaincu, "nom", "Boss")
            self.fin_demo_active = isinstance(boss_vaincu, Murene)
            self.nom_joueur_classement = ""
            self.score_enregistre_classement = False

    def detecter_passages(self):
        j = self.joueur.rect
        for h in self.hamecons:
            if not h.destuctible or h in self.franchis:
                continue
            if j.bottom <= h.rect.centery:
                marge = (j.width + h.rect.width) * 0.55
                if abs(j.centerx - h.rect.centerx) <= marge:
                    self.franchis.add(h)
                    h.set_condamne(True)

    def detruire_hamecons(self, liste_hamecons):
        a_explose = False
        stats = self.etat.stats
        mult_shop = stats.multiplicateur_score
        plats_chips = stats.points_plats_hamecon
        chance_crit = stats.chance_critique
        argent_dechet = stats.argent_par_hamecon
        pieces_sac = stats.pieces_bonus_explosion

        for h in liste_hamecons:
            if h not in self.hamecons or not h.destuctible:
                continue
            a_explose = True
            self.hamecons.remove(h)
            self.hamecons_detruits += 1
            cx, cy = h.rect.center

            if h.est_bombe and self.boss is not None:
                degats = stats.degats_bombe_boss
                self.boss.subir_degats(degats)
                self.texte(cx, cy - 28, f"-{degats} PV BOSS !", (255, 80, 80), grand=True)

            ancien, nouveau = self.combo.ajouter()
            if hasattr(self.combo, "timer") and stats.mult_duree_combo > 1.0:
                self.combo.timer = round(self.combo.timer * stats.mult_duree_combo)

            self.meilleur_combo = max(self.meilleur_combo, self.combo.compteur)
            mult = self.combo.multiplicateur

            points = (mult + plats_chips) * mult_shop
            est_crit = chance_crit > 0 and random.random() < chance_crit
            if est_crit:
                points *= 2

            self.score += points

            if argent_dechet > 0:
                self.etat.money += argent_dechet
                self.pieces_gagnees += argent_dechet

            if self.etat.maj_meilleur_score(self.score):
                if self.record_initial > 0 and not self.record_annonce:
                    self.record_annonce = True
                    self.texte(LARGEUR // 2, 130, "NOUVEAU RECORD !", (255, 225, 90), grand=True)

            self.explosions.append(Explosion(cx, cy))
            self.particules.emettre(cx, cy, 22, FEU, vitesse=(2, 7), taille=(4, 8),
                                    vie=(18, 34), gravite=0.2)
            label_pts = f"+{points} CRIT!" if est_crit else f"+{points}"
            coul_pts = (255, 110, 140) if est_crit else (255, 240, 120)
            self.texte(cx, cy - 10, label_pts, coul_pts)

            nb_pieces = mult + pieces_sac
            for _ in range(nb_pieces):
                if len(self.pieces_lachees) < MAX_PIECES:
                    self.pieces_lachees.append(
                        PieceLachee(cx, cy, random.uniform(-4.5, 4.5), random.uniform(-9, -4)))

            self.tremblement.secouer(4 + mult)
            self.gel = max(self.gel, 3)
            if nouveau > ancien:
                self.effet_palier(nouveau)

        if a_explose:
            self.sons.jouer("explosion")

    def exploser_franchis(self):
        if self.franchis:
            self.detruire_hamecons(list(self.franchis))
            self.franchis.clear()

    def ramasser_pieces(self):
        if self.joueur.hitbox.colliderect(self.piece.rect):
            self.gagner_argent(self.piece.rect.center)
            self.piece.repositionner(self.plateformes)

        cible_aimant = self.joueur.rect.center
        portee_aimant = self.etat.stats.portee_aimant_magnetique

        for p in self.pieces_lachees[:]:
            p.deplacer(cible=cible_aimant, portee_aimant=portee_aimant)
            if self.joueur.hitbox.colliderect(p.rect):
                self.gagner_argent(p.rect.center)
                self.pieces_lachees.remove(p)
            elif p.est_perdue():
                self.pieces_lachees.remove(p)

    def ajouter_wave_boss(self):
        if self._harpon_present() or self.compter_ennemis_hors_harpon() >= self.MAX_ENNEMIS_HORS_HARPON:
            return
        if len(self.waves) < MAX_WAVES_SIMULTANEES:
            mult_ennemis = self.multiplicateur_vitesse_ennemis * self.etat.stats.mult_vitesse_ennemis
            self.waves.append(Wave(self.direction_wave, mult_ennemis))
            self.direction_wave = -self.direction_wave

    def _maj_wave_corail(self, vitesse_ennemis):
        if self.biome_actuel["nom"] in ("Récif corallien", "Fosse marine") and len(self.waves) < MAX_WAVES_SIMULTANEES:
            self.prochain_wave -= 1
            if self.prochain_wave <= 0 and not self._harpon_present() and self.compter_ennemis_hors_harpon() < self.MAX_ENNEMIS_HORS_HARPON:
                self.waves.append(Wave(self.direction_wave, vitesse_ennemis))
                self.direction_wave = -self.direction_wave
                self.prochain_wave = random.randint(WAVE_DELAI_MIN, WAVE_DELAI_MAX)

        for w in self.waves[:]:
            w.mettre_a_jour()
            if not w.en_alerte and self.temps % 2 == 0:
                self.particules.emettre(w.rect.centerx, w.rect.bottom, 2, BLEUS,
                                        vitesse=(1, 3.5), angle=HAUT, taille=(3, 6),
                                        vie=(10, 18), gravite=0.04)
            if w.touche(self.joueur):
                self.encaisser_coup()
                if self.perdu:
                    return
            elif w.est_fini():
                self.waves.remove(w)

    def _maj_ancre_rare(self):
        if self.biome_actuel["nom"] == "Eaux claires":
            self.ancre_rare = None
            return

        if self.ancre_rare is None:
            if (self.temps - self.dernier_spawn_ancre_rare) >= DELAI_MIN_ANCRE_RARE and not self._harpon_present() and self.compter_ennemis_hors_harpon() < self.MAX_ENNEMIS_HORS_HARPON:
                if random.random() < CHANCE_ANCRE_RARE:
                    self.ancre_rare = Ancre()
                    self.dernier_spawn_ancre_rare = self.temps
                    self.texte(LARGEUR // 2, 145, "ANCRE EN CHUTE !", (255, 110, 110))
        else:
            self.ancre_rare.mettre_a_jour()
            if self.ancre_rare.touche(self.joueur):
                self.encaisser_coup()
            elif self.ancre_rare.est_finie():
                self.ancre_rare = None

    def mettre_a_jour(self):
        if self.en_pause or self.victoire_boss_nom is not None:
            self.maj_effets()
            return
        self.maj_effets()
        if self.perdu:
            return
        if self.gel > 0:
            self.gel -= 1
            return

        self.temps += 1

        if self.temps % 60 == 0:
            self.score += 1 * self.etat.stats.multiplicateur_score
            if self.etat.maj_meilleur_score(self.score):
                if self.record_initial > 0 and not self.record_annonce:
                    self.record_annonce = True
                    self.texte(LARGEUR // 2, 130, "NOUVEAU RECORD !", (255, 225, 90), grand=True)

        etait_au_sol = self.joueur.au_sol
        touches = pygame.key.get_pressed()
        self.joueur.deplacer(touches, self.plateformes)
        self.effets_deplacement(etait_au_sol)

        centre_joueur = self.joueur.rect.center
        rayon_lumiere = self.etat.stats.rayon_lumiere
        for hamecon in self.hamecons:
            if isinstance(hamecon, Luminohamecon):
                hamecon.mettre_a_jour_lumiere(centre_joueur, rayon_lumiere)

        if self.etat.stats.pile_active:
            self.timer_pile -= 1
            if self.timer_pile <= 0:
                self._declencher_pile()
                self.timer_pile = self.etat.stats.intervalle_pile

        intervalle, vitesse = self.parametres_difficulte()
        mult_ennemis = self.multiplicateur_vitesse_ennemis * self.etat.stats.mult_vitesse_ennemis

        if self._harpon_present():
            self._purger_hors_harpon()

        if not self._harpon_present():
            self.prochain_hamecon -= 1
            if self.prochain_hamecon <= 0:
                nb_spawns = 1 + (self.bonus_apparitions // 2)
                for _ in range(nb_spawns):
                    self.spawn_hamecon(vitesse, autoriser_bombe=(self.boss is not None))
                self.prochain_hamecon = intervalle

            if self.biome_actuel["nom"] == "Récif corallien":
                self.filet = None
            elif self.filet is None:
                self.prochain_filet -= 1
                if self.prochain_filet <= 0 and self.compter_ennemis_hors_harpon() < self.MAX_ENNEMIS_HORS_HARPON:
                    self.filet = Filet(self.direction_filet, mult_ennemis)
                    self.direction_filet = -self.direction_filet
            else:
                self.filet.mettre_a_jour()
                if not self.filet.en_alerte and self.temps % 2 == 0:
                    self.particules.emettre(self.filet.rect.centerx, HAUTEUR, 2, POUSSIERE,
                                            vitesse=(1, 3), angle=HAUT, taille=(3, 6),
                                            vie=(10, 18), gravite=0.05)
                if self.filet.touche(self.joueur):
                    self.encaisser_coup()
                elif self.filet.est_fini():
                    self.filet = None
                    self.prochain_filet = random.randint(FILET_DELAI_MIN, FILET_DELAI_MAX)

            if not self.perdu:
                self._maj_wave_corail(mult_ennemis)
            if not self.perdu:
                self._maj_ancre_rare()

        if self.boss is not None and not self.perdu:
            self.boss.mettre_a_jour(self)
            if self._harpon_present():
                self._purger_hors_harpon()
            self.gerer_victoire_boss()

        for hamecon in self.hamecons[:]:
            hamecon.deplacer(joueur=self.joueur)
            if isinstance(hamecon, Luminohamecon):
                hamecon.mettre_a_jour_lumiere(centre_joueur, rayon_lumiere)
            if hamecon.touche(self.joueur):
                self.encaisser_coup()
                if self.perdu:
                    break
            elif hamecon.est_sortie():
                self.hamecons.remove(hamecon)
            elif hamecon.condamne and self.temps % 3 == 0:
                self.particules.emettre(hamecon.rect.centerx, hamecon.rect.centery, 1,
                                        ROUGES, vitesse=(0.5, 1.5), taille=(3, 5),
                                        vie=(10, 16), gravite=0.0)

        if not self.perdu and self.victoire_boss_nom is None:
            if not self.joueur.au_sol:
                self.detecter_passages()
            elif not etait_au_sol:
                self.exploser_franchis()

            if self.joueur.au_sol and self.joueur.buffer_saut > 0:
                reussi, _ = self.joueur.sauter()
                if reussi:
                    self.effet_saut(True)
                    self.sons.jouer("saut")
                    self._appliquer_onde_saut()

            self.ramasser_pieces()
            if self.combo.mettre_a_jour():
                self.texte(LARGEUR // 2, 110, "Combo perdu", (170, 170, 190))

    @staticmethod
    def _pos_wave_lumiere(w):
        if w.en_alerte:
            y_fleche = w.y_bas - w.image.get_height() // 2
            x_fleche = 38 if w.direction == 1 else LARGEUR - 38
            return (x_fleche, y_fleche)
        return w.rect.center

    def _dessiner_obscurite(self, surface, centre, rayon):
        rayon_int = max(10, int(rayon))
        alpha_max = 246
        self.calque_obscurite.fill((3, 5, 14, alpha_max))

        self._tamponner_lumiere(centre, rayon_int // 2, alpha_max)

        rayon_wave = max(18, int(rayon_int * 0.55)) // 2
        for w in self.waves:
            self._tamponner_lumiere(self._pos_wave_lumiere(w), rayon_wave, alpha_max)

        rayon_electro = max(16, int(rayon_int * 0.45)) // 2
        electros = [
            h for h in self.hamecons
            if isinstance(h, Luminohamecon) and (h.eclaire or h.est_electro)
        ]
        for h in electros:
            self._tamponner_lumiere((round(h.x), round(h.y)), rayon_electro, alpha_max)

        calque_ecran = pygame.transform.smoothscale(self.calque_obscurite, (LARGEUR, HAUTEUR))
        surface.blit(calque_ecran, (0, 0))

    def _dessiner_victoire_boss(self, surface):
        surface.blit(self.voile, (0, 0))
        souris = pygame.mouse.get_pos()

        if self.fin_demo_active:
            cadre = pygame.Rect(LARGEUR // 2 - 190, HAUTEUR // 2 - 165, 380, 320)
            pygame.draw.rect(surface, (20, 18, 52), cadre, border_radius=12)
            pygame.draw.rect(surface, (110, 235, 255), cadre, 2, border_radius=12)

            t1 = self.police_grande.render("FIN DE LA DÉMO !", True, (255, 225, 90))
            t2 = self.police_petite.render(f"{self.victoire_boss_nom} vaincue (+50 pts) !", True, (130, 255, 170))
            t3 = self.police.render(f"Score final : {self.score}", True, COULEUR_TEXTE)
            t4 = self.police_petite.render("Entre ton nom pour le classement :", True, (190, 225, 255))

            surface.blit(t1, t1.get_rect(centerx=cadre.centerx, top=cadre.top + 18))
            surface.blit(t2, t2.get_rect(centerx=cadre.centerx, top=cadre.top + 60))
            surface.blit(t3, t3.get_rect(centerx=cadre.centerx, top=cadre.top + 90))
            surface.blit(t4, t4.get_rect(centerx=cadre.centerx, top=cadre.top + 124))

            # Champ texte pour le nom
            pygame.draw.rect(surface, (12, 12, 34), self.rect_input_nom, border_radius=6)
            pygame.draw.rect(surface, (255, 225, 90), self.rect_input_nom, 2, border_radius=6)
            curseur = "_" if (pygame.time.get_ticks() // 450) % 2 == 0 and not self.score_enregistre_classement else ""
            texte_saisi = self.nom_joueur_classement + curseur
            surf_nom = self.police.render(texte_saisi if texte_saisi else "Ton nom...", True,
                                          COULEUR_TEXTE if self.nom_joueur_classement else (130, 140, 170))
            surface.blit(surf_nom, surf_nom.get_rect(center=self.rect_input_nom.center))

            # Bouton d'enregistrement
            if self.score_enregistre_classement:
                coul_val = (45, 130, 75)
                lbl_val = "Ajouté au classement !"
            else:
                coul_val = (65, 145, 220) if self.rect_btn_valider_nom.collidepoint(souris) else (45, 110, 180)
                lbl_val = "Ajouter au classement"
            pygame.draw.rect(surface, coul_val, self.rect_btn_valider_nom, border_radius=8)
            surf_val = self.police_petite.render(lbl_val, True, (255, 255, 255))
            surface.blit(surf_val, surf_val.get_rect(center=self.rect_btn_valider_nom.center))

            # Bouton retour au menu
            coul_menu = (90, 90, 150) if self.rect_btn_menu_victoire.collidepoint(souris) else (60, 60, 110)
            pygame.draw.rect(surface, coul_menu, self.rect_btn_menu_victoire, border_radius=8)
            surf_menu = self.police_petite.render("Retour au menu", True, COULEUR_TEXTE)
            surface.blit(surf_menu, surf_menu.get_rect(center=self.rect_btn_menu_victoire.center))
        else:
            cadre = pygame.Rect(LARGEUR // 2 - 180, HAUTEUR // 2 - 110, 360, 235)
            pygame.draw.rect(surface, (20, 18, 52), cadre, border_radius=12)
            pygame.draw.rect(surface, (120, 255, 160), cadre, 2, border_radius=12)

            t1 = self.police_grande.render("VICTOIRE !", True, (120, 255, 160))
            t2 = self.police.render(f"{self.victoire_boss_nom} vaincu !", True, (255, 225, 90))
            t3 = self.police_petite.render("Bonus : +50 pts", True, COULEUR_TEXTE)
            t4 = self.police_petite.render(f"Zone débloquée : {self.biome_actuel['nom']}", True, (150, 225, 255))

            surface.blit(t1, t1.get_rect(centerx=cadre.centerx, top=cadre.top + 18))
            surface.blit(t2, t2.get_rect(centerx=cadre.centerx, top=cadre.top + 64))
            surface.blit(t3, t3.get_rect(centerx=cadre.centerx, top=cadre.top + 98))
            surface.blit(t4, t4.get_rect(centerx=cadre.centerx, top=cadre.top + 126))

            coul_menu = (75, 165, 115) if self.rect_btn_menu_victoire.collidepoint(souris) else (50, 125, 85)
            pygame.draw.rect(surface, coul_menu, self.rect_btn_menu_victoire, border_radius=8)
            surf_menu = self.police_petite.render("Menu principal (Entrée)", True, (255, 255, 255))
            surface.blit(surf_menu, surf_menu.get_rect(center=self.rect_btn_menu_victoire.center))

    def _dessiner_pause(self, surface):
        surface.blit(self.voile, (0, 0))
        cadre = pygame.Rect(LARGEUR // 2 - 140, HAUTEUR // 2 - 75, 280, 150)
        pygame.draw.rect(surface, (20, 18, 52), cadre, border_radius=8)
        pygame.draw.rect(surface, COULEUR_TEXTE, cadre, 2, border_radius=8)

        t1 = self.police_grande.render("PAUSE", True, (255, 225, 90))
        t2 = self.police_petite.render("P : Reprendre", True, COULEUR_TEXTE)
        t3 = self.police_petite.render("Echap : Menu", True, (190, 205, 230))
        surface.blit(t1, t1.get_rect(centerx=cadre.centerx, top=cadre.top + 22))
        surface.blit(t2, t2.get_rect(centerx=cadre.centerx, top=cadre.top + 76))
        surface.blit(t3, t3.get_rect(centerx=cadre.centerx, top=cadre.top + 106))

    def _dessiner_game_over(self, surface):
        surface.blit(self.voile, (0, 0))

        rect_go = self.img_game_over.get_rect(centerx=LARGEUR // 2, top=int(HAUTEUR * 0.10))
        surface.blit(self.img_game_over, rect_go)

        hauteur_cadre = 292 if self.interets_gagnes > 0 else 265
        cadre = pygame.Rect(LARGEUR // 2 - 168, rect_go.bottom + 16, 336, hauteur_cadre)
        pygame.draw.rect(surface, (20, 18, 52), cadre, border_radius=8)
        pygame.draw.rect(surface, COULEUR_TEXTE, cadre, 2, border_radius=8)

        secondes = self.temps // 60
        temps_str = f"{secondes // 60:02d}:{secondes % 60:02d}"
        lignes = [
            (f"Score : {self.score}", (255, 225, 90)),
            (f"Meilleur : {self.etat.score}", COULEUR_TEXTE),
            (f"Zone : {self.biome_actuel['nom']} (G{self.numero_plongee})", (180, 230, 255)),
            (f"Temps : {temps_str}", (210, 225, 245)),
            (f"Hamecons detruits : {self.hamecons_detruits}", (255, 130, 100)),
            (f"Boss battus : {self.boss_battus}", (255, 110, 140)),
            (f"Meilleur combo : {self.meilleur_combo}", (120, 200, 255)),
            (f"Pieces gagnees : +{self.pieces_gagnees} $", (255, 215, 70)),
        ]
        if self.mort_contre_boss:
            lignes.append(("Défaite boss : reset à G1 (Max gardé)", (255, 105, 105)))
        elif self.interets_gagnes > 0:
            lignes.append((f"Interets Pain : +{self.interets_gagnes} $", (240, 195, 110)))

        y = cadre.top + 12
        for txt, coul in lignes:
            surf = self.police_petite.render(txt, True, coul)
            surface.blit(surf, surf.get_rect(centerx=cadre.centerx, top=y))
            y += 29

        msg1 = self.police.render("R : Rejouer", True, (130, 255, 160))
        msg2 = self.police_petite.render("Echap : Menu", True, COULEUR_TEXTE)
        surface.blit(msg1, msg1.get_rect(centerx=LARGEUR // 2, top=cadre.bottom + 18))
        surface.blit(msg2, msg2.get_rect(centerx=LARGEUR // 2, top=cadre.bottom + 48))

    def dessiner(self, surface):
        if self.boss is not None:
            fond_boss = self.fonds_boss.get(getattr(self.boss, "fond_nom", ""))
            if fond_boss is not None and fond_boss.image is not None:
                fond_boss.dessiner(surface)
            elif self.fond_courant is not None:
                self.fond_courant.dessiner(surface)
        elif self.fond_courant is not None:
            self.fond_courant.dessiner(surface)

        obscurite_active = (self.boss is None and self.est_fosse_marine)
        centre_joueur = self.joueur.rect.center
        rayon_lumiere = self.etat.stats.rayon_lumiere

        self.piece.dessiner(surface)
        for p in self.pieces_lachees:
            p.dessiner(surface)

        for hamecon in self.hamecons:
            if obscurite_active and isinstance(hamecon, Luminohamecon) and (hamecon.eclaire or hamecon.est_electro):
                continue
            if obscurite_active:
                dist = math.hypot(hamecon.x - centre_joueur[0], hamecon.y - centre_joueur[1])
                if dist > rayon_lumiere + hamecon.rayon:
                    continue
            hamecon.dessiner(surface)

        if self.filet is not None:
            self.filet.dessiner(surface)

        if self.ancre_rare is not None:
            if not obscurite_active or math.hypot(
                self.ancre_rare.rect.centerx - centre_joueur[0],
                self.ancre_rare.rect.centery - centre_joueur[1],
            ) <= rayon_lumiere + max(self.ancre_rare.rect.width, self.ancre_rare.rect.height) * 0.5:
                self.ancre_rare.dessiner(surface)

        if self.boss is not None:
            self.boss.dessiner(surface)

        for explosion in self.explosions:
            explosion.dessiner(surface)
        self.particules.dessiner(surface)

        if obscurite_active:
            self._dessiner_obscurite(surface, centre_joueur, rayon_lumiere)
            for hamecon in self.hamecons:
                if isinstance(hamecon, Luminohamecon) and (hamecon.eclaire or hamecon.est_electro):
                    hamecon.dessiner(surface)

        for w in self.waves:
            w.dessiner(surface)

        self.joueur.dessiner(surface)

        dx, dy = self.tremblement.decalage()
        if dx or dy:
            copie = surface.copy()
            surface.blit(copie, (dx, dy))

        for t in self.textes:
            t.dessiner(surface)

        zone_hud = f"G{self.numero_plongee} - {self.biome_actuel['nom']}"
        stats_hud = f"{self.score} (Max {self.etat.score}) | {self.etat.money}$"
        if self.boucliers > 0:
            stats_hud += f" | B:{self.boucliers}"

        surface.blit(self.police_petite.render(zone_hud, True, (255, 235, 130)), (12, 10))
        surface.blit(self.police_petite.render(stats_hud, True, COULEUR_TEXTE), (12, 30))

        if self.boss is None:
            self.combo.dessiner(surface)

        if self.victoire_boss_nom is not None:
            self._dessiner_victoire_boss(surface)
        elif self.en_pause:
            self._dessiner_pause(surface)
        elif self.perdu:
            self._dessiner_game_over(surface)
