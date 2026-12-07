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
<<<<<<< HEAD
from police import police_pixel
=======
>>>>>>> 381e6f2755803cbe14c28d3ad59bc6c1df558a52
from boss_pecheur import Pecheur

# ---------------------------- réglages ----------------------------
ECHELLE = 1.6          # taille de base du personnage, des hameçons et des pièces
DYNAMISME = 1.6        # vitesse de déplacement du joueur
DYNAMISME_SAUT = 1.15  # plus bas = saut plus doux et plus long
GRAVITE_JOUEUR = GRAVITE * DYNAMISME_SAUT ** 2
GRAVITE_PIECE = 0.6
MAX_PIECES = 40        # pièces lâchées présentes en même temps
JUMP_BUFFER = 7        # images de mémoire de saut avant de toucher le sol (~115 ms)

# difficulté progressive (évolue avec le temps et le score)
INTERVALLE_DEPART = 90   # 1,5 s entre deux hameçons au début
INTERVALLE_MIN = 36      # 0,6 s au rythme maximum
VITESSE_DEPART = 3.0     # vitesse initiale des hameçons
VITESSE_MAX = 5.8        # vitesse maximale des hameçons

# filet qui balaye le sol
FILET_DELAI_MIN = 480    # 8 s minimum entre deux filets
FILET_DELAI_MAX = 840    # 14 s maximum entre deux filets

# couleurs des particules (R, G, B)
POUSSIERE = [(205, 195, 175), (170, 160, 145)]
FEU = [(255, 80, 50), (255, 160, 40), (255, 230, 120)]
OR = [(255, 215, 60), (255, 245, 170), (255, 255, 255)]
BLEUS = [(80, 160, 255), (160, 210, 255), (255, 255, 255)]
ROUGES = [(255, 70, 60), (255, 140, 80), (255, 230, 200)]
HAUT = (1.05 * math.pi, 1.95 * math.pi)  # éventail vers le haut
BAS = (0.1 * math.pi, 0.9 * math.pi)     # éventail vers le bas


class Joueur:
    DELAI_ANIM = round(6 / DYNAMISME)

    def __init__(self, x, y, stats):
        """(x, y) = milieu du bas du personnage (ses pieds)."""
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
        self.impact = 0.0       # vitesse d'arrivée au sol : sert aux effets d'atterrissage
        self.au_sol = False
        self.sauts_restants = self.NB_SAUTS
        self.buffer_saut = 0    # compte à rebours du jump buffer
        self.direction = 0      # -1 gauche, 0 immobile, 1 droite
        self.mort = False

    @property
    def hitbox(self):
        bonus = self.stats.bonus_hitbox_piece
        return self.rect.inflate(-round(8 * ECHELLE) + bonus, -round(4 * ECHELLE) + bonus)

    def sauter(self):
        """Renvoie True si le saut a bien eu lieu."""
        if self.sauts_restants > 0 and not self.mort:
            self.vy = -self.FORCE_SAUT
            self.sauts_restants -= 1
            self.au_sol = False
            self.buffer_saut = 0
            return True
        return False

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
        if self.buffer_saut > 0:
            self.buffer_saut -= 1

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
        self.vy += GRAVITE_JOUEUR
        self.y += self.vy
        self.au_sol = False

        if self.y >= HAUTEUR:
            self.y = HAUTEUR
            self.impact = self.vy
            self.vy = 0.0
            self.au_sol = True
            self.sauts_restants = self.NB_SAUTS
<<<<<<< HEAD
            self.coyote_timer = COYOTE_TIME
            if not etait_au_sol and self.impact > 3.5:
                force = min(0.32, self.impact * 0.025)
                self.scale_x = 1.0 + force
                self.scale_y = 1.0 - force * 0.85
        elif etait_au_sol and self.vy >= 0:
            self.coyote_timer = COYOTE_TIME
=======
>>>>>>> 381e6f2755803cbe14c28d3ad59bc6c1df558a52

        self.choisir_image()

    def dessiner(self, surface):
        surface.blit(self.image, self.rect)


class Hamecon:
    VITESSE_ROTATION = 8  # degrés par image

    def __init__(self, vitesse, echelle=1.0, est_bombe=False):
        self.est_bombe = est_bombe
        nom_sprite = "bombe.png" if est_bombe else "Hamecon.png"
        self.image_base = charger(nom_sprite, ECHELLE * echelle)
        self.rayon = self.image_base.get_width() // 2

        self.x = random.randint(self.rayon, LARGEUR - self.rayon)
        self.y = self.rayon
        angle_depart = math.radians(7)
        signe = random.choice([-1, 1])
        self.vx = signe * vitesse * math.sin(angle_depart)
        self.vy = vitesse * math.cos(angle_depart)

        self.angle = 0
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
        self.condamne = valeur
        self._maj_image()

    def _maj_image(self):
        base = self.image_rouge if self.condamne else self.image_base
        self.image = pygame.transform.rotate(base, self.angle)
        self.mask = pygame.mask.from_surface(self.image)
        self.rect = self.image.get_rect(center=(round(self.x), round(self.y)))

    def deplacer(self):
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


class Filet:
    """Filet qui balaye rapidement le sol après un avertissement par flèches rouges."""
    DUREE_ALERTE = 85
    VITESSE = 10.5

    def __init__(self, direction=None, multiplicateur_vitesse=1.0):
        self.direction = direction if direction in (-1, 1) else random.choice([-1, 1])
        self.vitesse = self.VITESSE * multiplicateur_vitesse
        img = charger("filet.png", ECHELLE * 1.15)
        self.image = pygame.transform.flip(img, True, False) if self.direction == 1 else img
        self.mask = pygame.mask.from_surface(self.image)

        self.fleche = charger("Fleche_droite.png" if self.direction == 1 else "Fleche_gauche.png", 1.8)
        self.alerte = self.DUREE_ALERTE
        self.age = 0

        if self.direction == 1:
            self.x = float(-self.image.get_width())
        else:
            self.x = float(LARGEUR)
        self.rect = self.image.get_rect(bottomleft=(round(self.x), HAUTEUR))

    @property
    def en_alerte(self):
        return self.alerte > 0

    def mettre_a_jour(self):
        self.age += 1
        if self.alerte > 0:
            self.alerte -= 1
            return
        self.x += self.vitesse * self.direction
        self.rect.bottomleft = (round(self.x), HAUTEUR)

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
                y_fleche = HAUTEUR - self.image.get_height() // 2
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


class Explosion:
    """Onde de choc (les éclats sont gérés par les particules)."""
    DUREE = 20

    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.age = 0

    def mettre_a_jour(self):
        self.age += 1

    def est_finie(self):
        return self.age >= self.DUREE

    def dessiner(self, surface):
        t = self.age / self.DUREE
        pygame.draw.circle(surface, (255, 220, 80), (round(self.x), round(self.y)),
                           round((8 + 30 * t) * ECHELLE), max(1, round(6 * (1 - t) * ECHELLE)))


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
    """Pièce lâchée par un hameçon qui explose."""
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

    def deplacer(self):
        self.age += 1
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
    def __init__(self, etat):
        self.etat = etat
<<<<<<< HEAD
        self.police = police_pixel(22)
        self.police_petite = police_pixel(20)
        self.police_grande = police_pixel(34)
        self.plateformes = []
        self.combo = Combo()
        self.sons = Sons()

        # Fond spécifique affiché durant le combat contre le boss
        self.fond_boss = Fond("pecheur 3.png", LARGEUR, HAUTEUR)

        # Image Game Over (game_ova.png)
        img_go = charger("game_ova.png")
        w, h = img_go.get_size()
        echelle = max(1, min(int(LARGEUR * 0.80) // max(1, w), 4))
        self.img_game_over = pygame.transform.scale(img_go, (w * echelle, h * echelle))

        self.voile = pygame.Surface((LARGEUR, HAUTEUR), pygame.SRCALPHA)
        self.voile.fill((0, 0, 0, 175))

        self.reinitialiser(compter_game=False)
=======
        self.police = pygame.font.Font(None, 28)
        self.police_petite = pygame.font.Font(None, 24)
        self.police_grande = pygame.font.Font(None, 40)
        self.plateformes = []
        self.combo = Combo()
        self.sons = Sons()
        self.reinitialiser()
>>>>>>> 381e6f2755803cbe14c28d3ad59bc6c1df558a52

    def reinitialiser(self, compter_game=True):
        self.joueur = Joueur(LARGEUR // 2, HAUTEUR, self.etat.stats)
        self.hamecons = []
        self.filet = None
        self.direction_filet = random.choice([-1, 1])
        self.prochain_filet = random.randint(FILET_DELAI_MIN, FILET_DELAI_MAX)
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
<<<<<<< HEAD
=======
        self.tour = 0
>>>>>>> 381e6f2755803cbe14c28d3ad59bc6c1df558a52
        self.boss = None
        self.multiplicateur_vitesse_ennemis = 1.0
        self.bonus_apparitions = 0
        self.prochain_hamecon = INTERVALLE_DEPART
        self.perdu = False
<<<<<<< HEAD
        self.en_pause = False

        # Statistiques de la partie (écran de fin)
        self.hamecons_detruits = 0
        self.meilleur_combo = 0
        self.pieces_gagnees = 0
        self.boss_battus = 0

        if compter_game:
            self.etat.nb_games += 1
            self.etat.sauvegarder()
            self.verifier_apparition_boss()
=======
>>>>>>> 381e6f2755803cbe14c28d3ad59bc6c1df558a52

    # ------------------------- événements -------------------------
    def gerer_evenement(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_SPACE, pygame.K_UP, pygame.K_z):
                depuis_le_sol = self.joueur.au_sol
                if self.joueur.sauter():
                    self.effet_saut(depuis_le_sol)
                    self.sons.jouer("saut" if depuis_le_sol else "double_saut")
                elif not self.perdu:
                    self.joueur.buffer_saut = JUMP_BUFFER
            if event.key == pygame.K_r and self.perdu:
<<<<<<< HEAD
                self.reinitialiser(compter_game=True)
        elif event.type == pygame.KEYUP and not self.en_pause:
=======
                self.reinitialiser()
        elif event.type == pygame.KEYUP:
>>>>>>> 381e6f2755803cbe14c28d3ad59bc6c1df558a52
            if event.key in (pygame.K_SPACE, pygame.K_UP, pygame.K_z):
                if self.joueur.vy < 0:
                    self.joueur.vy *= 0.55
        return None

    # --------------------------- effets ---------------------------
    def texte(self, x, y, contenu, couleur, grand=False):
        if len(self.textes) < 25:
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

    def gagner_argent(self, position):
        valeur = self.etat.stats.valeur_piece
        self.etat.money += valeur
        self.particules.emettre(position[0], position[1], 8, OR, vitesse=(1, 4),
                                taille=(3, 5), vie=(10, 20), gravite=0.0)
        self.texte(position[0], position[1] - 18, f"+{valeur} $", (255, 225, 90))
        self.sons.jouer("piece")

    def mourir(self):
        self.perdu = True
        self.joueur.mort = True
        self.joueur.choisir_image()
        x, y = self.joueur.rect.center
        self.particules.emettre(x, y, 40, FEU + OR, vitesse=(2, 9), taille=(4, 9),
                                vie=(24, 44), gravite=0.25)
        self.combo.perdre()
        self.sons.jouer("mort")
        self.etat.maj_meilleur_score(self.score)
        # Sauvegarde vierge à l'exception du meilleur score
        self.etat.reinitialiser()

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

    # ------------------------ difficulté & boss ------------------------
    def parametres_difficulte(self):
        secondes = self.temps / 60.0
<<<<<<< HEAD
        progression = min(1.0, secondes / 110.0 + self.score / 220.0)
=======
        progression = min(1.0, secondes / 120.0 + self.score / 250.0)
>>>>>>> 381e6f2755803cbe14c28d3ad59bc6c1df558a52
        facteur_app = 1.0 + self.bonus_apparitions * 0.2
        intervalle = max(
            18,
            round((INTERVALLE_DEPART - (INTERVALLE_DEPART - INTERVALLE_MIN) * progression) / facteur_app),
        )
        vitesse = (VITESSE_DEPART + (VITESSE_MAX - VITESSE_DEPART) * progression) * self.multiplicateur_vitesse_ennemis
        return intervalle, vitesse

    def spawn_hamecon(self, vitesse, autoriser_bombe=False):
        est_bombe = autoriser_bombe and (random.random() < 0.35)
        self.hamecons.append(
            Hamecon(vitesse, echelle=self.etat.stats.echelle_scie, est_bombe=est_bombe)
        )

    def verifier_apparition_boss(self):
<<<<<<< HEAD
        if self.boss is None and self.etat.nb_games > 0 and self.etat.nb_games % 5 == 0:
=======
        if self.boss is None and self.tour > 0 and self.tour % 5 == 0:
>>>>>>> 381e6f2755803cbe14c28d3ad59bc6c1df558a52
            self.boss = Pecheur(multiplicateur_vitesse=self.multiplicateur_vitesse_ennemis)
            self.texte(LARGEUR // 2, HAUTEUR // 3, "LE PÊCHEUR APPROCHE !", (255, 95, 95), grand=True)
            self.tremblement.secouer(8)

    def gerer_victoire_boss(self):
        if self.boss is not None and self.boss.est_vaincu:
            self.boss = None
<<<<<<< HEAD
            self.boss_battus += 1
=======
>>>>>>> 381e6f2755803cbe14c28d3ad59bc6c1df558a52
            self.multiplicateur_vitesse_ennemis *= 1.18
            self.bonus_apparitions += 1
            self.score += 50
            self.etat.maj_meilleur_score(self.score)
            self.tremblement.secouer(10)
<<<<<<< HEAD
            self.texte(LARGEUR // 2, HAUTEUR // 3, "BOSS BATTU ! +50 PTS", (120, 255, 160), grand=True)
=======
            self.texte(LARGEUR // 2, HAUTEUR // 3, "BOSS BATTU ! +VITESSE & +SPAWN", (120, 255, 160), grand=True)
>>>>>>> 381e6f2755803cbe14c28d3ad59bc6c1df558a52

    # ------------------------ règles du jeu ------------------------
    def detecter_passages(self):
        j = self.joueur.rect
        for h in self.hamecons:
            if h in self.franchis:
                continue
            if j.bottom <= h.rect.centery:
                marge = (j.width + h.rect.width) * 0.55
                if abs(j.centerx - h.rect.centerx) <= marge:
                    self.franchis.add(h)
                    h.set_condamne(True)

    def exploser_franchis(self):
        a_explose = False
        mult_shop = self.etat.stats.multiplicateur_score
        for h in self.franchis:
            if h not in self.hamecons:
                continue
            a_explose = True
            self.hamecons.remove(h)
            cx, cy = h.rect.center

            if h.est_bombe and self.boss is not None:
                self.boss.subir_degats(1)
                self.texte(cx, cy - 28, "-1 PV BOSS !", (255, 80, 80), grand=True)

            ancien, nouveau = self.combo.ajouter()
            mult = self.combo.multiplicateur
            points = mult * mult_shop
            self.score += points

            if self.etat.maj_meilleur_score(self.score):
                if self.record_initial > 0 and not self.record_annonce:
                    self.record_annonce = True
                    self.texte(LARGEUR // 2, 130, "NOUVEAU RECORD !", (255, 225, 90), grand=True)

            self.explosions.append(Explosion(cx, cy))
            self.particules.emettre(cx, cy, 22, FEU, vitesse=(2, 7), taille=(4, 8),
                                    vie=(18, 34), gravite=0.2)
            self.texte(cx, cy - 10, f"+{points}", (255, 240, 120))
            for _ in range(mult):
                if len(self.pieces_lachees) < MAX_PIECES:
                    self.pieces_lachees.append(
                        PieceLachee(cx, cy, random.uniform(-4, 4), random.uniform(-9, -4)))

            self.tremblement.secouer(4 + mult)
            self.gel = max(self.gel, 3)
            if nouveau > ancien:
                self.effet_palier(nouveau)

        if a_explose:
            self.sons.jouer("explosion")

        self.franchis.clear()

    def ramasser_pieces(self):
        if self.joueur.hitbox.colliderect(self.piece.rect):
            self.gagner_argent(self.piece.rect.center)
            self.piece.repositionner(self.plateformes)

        for p in self.pieces_lachees[:]:
            p.deplacer()
            if self.joueur.hitbox.colliderect(p.rect):
                self.gagner_argent(p.rect.center)
                self.pieces_lachees.remove(p)
            elif p.est_perdue():
                self.pieces_lachees.remove(p)

    def mettre_a_jour(self):
        self.maj_effets()
        if self.perdu:
            return
        if self.gel > 0:
            self.gel -= 1
            return

        self.temps += 1
        etait_au_sol = self.joueur.au_sol
        touches = pygame.key.get_pressed()
        self.joueur.deplacer(touches, self.plateformes)
        self.effets_deplacement(etait_au_sol)

        intervalle, vitesse = self.parametres_difficulte()

        # Apparition des hameçons (avec possibilité de bombe pendant le boss)
        self.prochain_hamecon -= 1
        if self.prochain_hamecon <= 0:
            nb_spawns = 1 + (self.bonus_apparitions // 2)
            for _ in range(nb_spawns):
                self.spawn_hamecon(vitesse, autoriser_bombe=(self.boss is not None))
            self.prochain_hamecon = intervalle

<<<<<<< HEAD
        # Gestion du filet
=======
        # Gestion du filet et avancement des tours
>>>>>>> 381e6f2755803cbe14c28d3ad59bc6c1df558a52
        if self.filet is None:
            self.prochain_filet -= 1
            if self.prochain_filet <= 0:
                self.filet = Filet(self.direction_filet, self.multiplicateur_vitesse_ennemis)
                self.direction_filet = -self.direction_filet
        else:
            self.filet.mettre_a_jour()
            if not self.filet.en_alerte and self.temps % 2 == 0:
                self.particules.emettre(self.filet.rect.centerx, HAUTEUR, 2, POUSSIERE,
                                        vitesse=(1, 3), angle=HAUT, taille=(3, 6),
                                        vie=(10, 18), gravite=0.05)
            if self.filet.touche(self.joueur):
                self.mourir()
            elif self.filet.est_fini():
                self.filet = None
                self.prochain_filet = random.randint(FILET_DELAI_MIN, FILET_DELAI_MAX)
<<<<<<< HEAD
=======
                if self.boss is None:
                    self.tour += 1
                    self.verifier_apparition_boss()
>>>>>>> 381e6f2755803cbe14c28d3ad59bc6c1df558a52

        if self.boss is not None and not self.perdu:
            self.boss.mettre_a_jour(self)
            self.gerer_victoire_boss()

        for hamecon in self.hamecons[:]:
            hamecon.deplacer()
            if hamecon.touche(self.joueur):
                self.mourir()
            elif hamecon.est_sortie():
                self.hamecons.remove(hamecon)
            elif hamecon.condamne and self.temps % 3 == 0:
                self.particules.emettre(hamecon.rect.centerx, hamecon.rect.centery, 1,
                                        ROUGES, vitesse=(0.5, 1.5), taille=(3, 5),
                                        vie=(10, 16), gravite=0.0)

        if not self.perdu:
            if not self.joueur.au_sol:
                self.detecter_passages()
            elif not etait_au_sol:
                self.exploser_franchis()

            if self.joueur.au_sol and self.joueur.buffer_saut > 0:
                if self.joueur.sauter():
                    self.effet_saut(True)
                    self.sons.jouer("saut")

            self.ramasser_pieces()
            if self.combo.mettre_a_jour():
                self.texte(LARGEUR // 2, 110, "Combo perdu", (170, 170, 190))

    # ------------------------- affichage -------------------------
<<<<<<< HEAD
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

        # Image game_ova.png en haut
        rect_go = self.img_game_over.get_rect(centerx=LARGEUR // 2, top=int(HAUTEUR * 0.12))
        surface.blit(self.img_game_over, rect_go)

        # Panneau de statistiques
        cadre = pygame.Rect(LARGEUR // 2 - 168, rect_go.bottom + 20, 336, 265)
        pygame.draw.rect(surface, (20, 18, 52), cadre, border_radius=8)
        pygame.draw.rect(surface, COULEUR_TEXTE, cadre, 2, border_radius=8)

        secondes = self.temps // 60
        temps_str = f"{secondes // 60:02d}:{secondes % 60:02d}"
        lignes = [
            (f"Score : {self.score}", (255, 225, 90)),
            (f"Meilleur : {self.etat.score}", COULEUR_TEXTE),
            (f"Partie : #{self.etat.nb_games}", (180, 230, 255)),
            (f"Temps : {temps_str}", (210, 225, 245)),
            (f"Hamecons detruits : {self.hamecons_detruits}", (255, 130, 100)),
            (f"Boss battus : {self.boss_battus}", (255, 110, 140)),
            (f"Meilleur combo : {self.meilleur_combo}", (120, 200, 255)),
            (f"Pieces gagnees : +{self.pieces_gagnees} $", (255, 215, 70)),
        ]
        y = cadre.top + 14
        for txt, coul in lignes:
            surf = self.police_petite.render(txt, True, coul)
            surface.blit(surf, surf.get_rect(centerx=cadre.centerx, top=y))
            y += 31

        # Indications en bas
        msg1 = self.police.render("R : Rejouer", True, (130, 255, 160))
        msg2 = self.police_petite.render("Echap : Menu", True, COULEUR_TEXTE)
        surface.blit(msg1, msg1.get_rect(centerx=LARGEUR // 2, top=cadre.bottom + 20))
        surface.blit(msg2, msg2.get_rect(centerx=LARGEUR // 2, top=cadre.bottom + 52))

=======
>>>>>>> 381e6f2755803cbe14c28d3ad59bc6c1df558a52
    def dessiner(self, surface):
        # Fond pecheur 3.png pendant le combat contre le boss
        if self.boss is not None:
            self.fond_boss.dessiner(surface)

        self.piece.dessiner(surface)
        for p in self.pieces_lachees:
            p.dessiner(surface)
        self.joueur.dessiner(surface)
        for hamecon in self.hamecons:
            hamecon.dessiner(surface)
        if self.filet is not None:
            self.filet.dessiner(surface)
        if self.boss is not None:
            self.boss.dessiner(surface)
        for explosion in self.explosions:
            explosion.dessiner(surface)
        self.particules.dessiner(surface)

        dx, dy = self.tremblement.decalage()
        if dx or dy:
            copie = surface.copy()
            surface.blit(copie, (dx, dy))

        # Interface : ne tremble pas
        for t in self.textes:
            t.dessiner(surface)
<<<<<<< HEAD
        texte = f"G{self.etat.nb_games} | Score:{self.score} (Max {self.etat.score}) | {self.etat.money}$"
        surface.blit(self.police.render(texte, True, COULEUR_TEXTE), (14, 18))
        if self.boss is None:
            self.combo.dessiner(surface)
=======
        texte = f"Tour {self.tour}  |  Score : {self.score} (Max {self.etat.score})  |  {self.etat.money} $"
        surface.blit(self.police.render(texte, True, COULEUR_TEXTE), (20, 20))
        self.combo.dessiner(surface)
>>>>>>> 381e6f2755803cbe14c28d3ad59bc6c1df558a52

        if self.perdu:
            msg = self.police.render("Perdu ! R pour rejouer, Echap pour le menu", True, COULEUR_TEXTE)
            surface.blit(msg, msg.get_rect(center=(LARGEUR // 2, HAUTEUR // 2)))