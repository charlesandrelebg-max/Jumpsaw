import random
import math
import pygame
from constantes import LARGEUR, HAUTEUR, COULEUR_TEXTE
from sprites import charger
<<<<<<< HEAD
from effets import Particules, TexteFlottant, Tremblement
from combo import Combo, SEUIL_ROUGE
from sons import Sons

# ---------------------------- réglages ----------------------------
ECHELLE = 1.6          # taille du personnage, des hameçons et des pièces
DYNAMISME = 1.6        # vitesse de déplacement du joueur
DYNAMISME_SAUT = 1.15  # plus bas = saut plus doux et plus long
GRAVITE_JOUEUR = 0.45 * DYNAMISME_SAUT ** 2
GRAVITE_PIECE = 0.6
VALEUR_PIECE = 1       # argent gagné par pièce ramassée
MAX_PIECES = 40        # pièces lâchées présentes en même temps
JUMP_BUFFER = 7        # images de mémoire de saut avant de toucher le sol (~115 ms)

# difficulté progressive (évolue avec le temps et le score)
INTERVALLE_DEPART = 90   # 1,5 s entre deux hameçons au début
INTERVALLE_MIN = 36      # 0,6 s au rythme maximum
VITESSE_DEPART = 3.0     # vitesse initiale des hameçons
VITESSE_MAX = 5.8        # vitesse maximale des hameçons

# couleurs des particules (R, G, B)
POUSSIERE = [(205, 195, 175), (170, 160, 145)]
FEU = [(255, 80, 50), (255, 160, 40), (255, 230, 120)]
OR = [(255, 215, 60), (255, 245, 170), (255, 255, 255)]
BLEUS = [(80, 160, 255), (160, 210, 255), (255, 255, 255)]
ROUGES = [(255, 70, 60), (255, 140, 80), (255, 230, 200)]
HAUT = (1.05 * math.pi, 1.95 * math.pi)  # éventail vers le haut
BAS = (0.1 * math.pi, 0.9 * math.pi)     # éventail vers le bas


class Joueur:
    VITESSE = 4 * DYNAMISME        # vitesse au sol (pixels par image)
    VITESSE_AIR = 5 * DYNAMISME    # un peu plus rapide en l'air
    NB_SAUTS = 2                   # double saut
    DELAI_ANIM = round(6 / DYNAMISME)  # images entre deux sprites de course
    # Les 2 sauts mis bout à bout montent jusqu'au milieu de la fenêtre : chaque saut
    # fait donc HAUTEUR / 2 / NB_SAUTS. Le jeu avance image par image, donc la vitesse de
    # départ n'est pas tout à fait racine(2gh) : on résout v² - g·v - 2·g·h = 0.
    HAUTEUR_SAUT = HAUTEUR / 2 / NB_SAUTS
    FORCE_SAUT = (GRAVITE_JOUEUR + math.sqrt(GRAVITE_JOUEUR ** 2 + 8 * GRAVITE_JOUEUR * HAUTEUR_SAUT)) / 2

    def __init__(self, x, y):
        """(x, y) = milieu du bas du personnage (ses pieds)."""
        self.img_droite = charger("perso_course_D.png", ECHELLE)
        self.img_gauche = charger("perso_course_G.png", ECHELLE)
        self.img_immobile = charger("perso_immobile.png", ECHELLE)
        self.img_saut = charger("perso_saut.png", ECHELLE)
        self.img_mort = charger("perso_mort.png", ECHELLE)
        self.img_micourse_D = charger("perso_micourse_D.png", ECHELLE)
        self.img_micourse_G = charger("perso_micourse_G.png", ECHELLE)
        # animation de course : on alterne "course" et "mi-course"
=======
from stats import GRAVITE, CATALOGUE_OBJETS


def _redimensionner_sprite(image, echelle):
    if echelle == 1.0:
        return image
    w = max(1, round(image.get_width() * echelle))
    h = max(1, round(image.get_height() * echelle))
    return pygame.transform.smoothscale(image, (w, h))


class Joueur:
    DELAI_ANIM = 6

    def __init__(self, x, y, stats):
        self.stats = stats
        self.VITESSE = stats.vitesse_sol
        self.VITESSE_AIR = stats.vitesse_air
        self.NB_SAUTS = stats.nb_sauts
        self.FORCE_SAUT = stats.force_saut
        self.glissade = stats.glissade_active

        echelle = stats.echelle_joueur
        self.img_droite = _redimensionner_sprite(charger("perso_course_D.png"), echelle)
        self.img_gauche = _redimensionner_sprite(charger("perso_course_G.png"), echelle)
        self.img_immobile = _redimensionner_sprite(charger("perso_immobile.png"), echelle)
        self.img_saut = _redimensionner_sprite(charger("perso_saut.png"), echelle)
        self.img_mort = _redimensionner_sprite(charger("perso_mort.png"), echelle)
        self.img_micourse_D = _redimensionner_sprite(charger("perso_micourse_D.png"), echelle)
        self.img_micourse_G = _redimensionner_sprite(charger("perso_micourse_G.png"), echelle)

>>>>>>> 4d15907b329293a40be8d67bdb4e79a8a03abe21
        self.frames_droite = [self.img_droite, self.img_micourse_D]
        self.frames_gauche = [self.img_gauche, self.img_micourse_G]
        self.anim = 0

        # Position en nombres à virgule (un Rect ne garde que des entiers : à 6.4 pixels
        # par image, on perdrait les décimales). Le rect n'est qu'un affichage arrondi.
        self.x = float(x)
        self.y = float(y)
        self.image = self.img_immobile
<<<<<<< HEAD
        self.rect = self.image.get_rect(midbottom=(round(self.x), round(self.y)))
        self.mask = pygame.mask.from_surface(self.image)  # hitbox pixel par pixel
        self.vy = 0.0
        self.impact = 0.0       # vitesse d'arrivée au sol : sert aux effets d'atterrissage
        self.au_sol = False
        self.sauts_restants = self.NB_SAUTS
        self.buffer_saut = 0    # compte à rebours du jump buffer
        self.direction = 0      # -1 gauche, 0 immobile, 1 droite
=======
        self.rect = self.image.get_rect(midbottom=(x, y))
        self.mask = pygame.mask.from_surface(self.image)
        self.vx = 0.0
        self.vy = 0
        self.au_sol = False
        self.sauts_restants = self.NB_SAUTS
        self.direction = 0
>>>>>>> 4d15907b329293a40be8d67bdb4e79a8a03abe21
        self.mort = False

    def appliquer_nouveaux_pouvoirs(self):
        """Met à jour le joueur si un objet est activé en cours de partie."""
        ancien_max = self.NB_SAUTS
        self.NB_SAUTS = self.stats.nb_sauts
        if self.NB_SAUTS > ancien_max:
            self.sauts_restants += (self.NB_SAUTS - ancien_max)
        self.glissade = self.stats.glissade_active

    @property
    def hitbox(self):
<<<<<<< HEAD
        # Rectangle un peu plus petit que le sprite (pour ramasser les pièces)
        return self.rect.inflate(-round(8 * ECHELLE), -round(4 * ECHELLE))
=======
        bonus = self.stats.bonus_hitbox_piece
        return self.rect.inflate(-8 + bonus, -4 + bonus)
>>>>>>> 4d15907b329293a40be8d67bdb4e79a8a03abe21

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

<<<<<<< HEAD
        # Les images n'ont pas toutes la même taille : on garde les pieds au même endroit
        self.rect = self.image.get_rect(midbottom=(round(self.x), round(self.y)))
        # on reste dans la fenêtre
=======
        pieds = self.rect.midbottom
        self.rect = self.image.get_rect(midbottom=pieds)
>>>>>>> 4d15907b329293a40be8d67bdb4e79a8a03abe21
        if self.rect.left < 0:
            self.rect.left = 0
            self.x = self.rect.centerx
        if self.rect.right > LARGEUR:
            self.rect.right = LARGEUR
            self.x = self.rect.centerx
        if self.rect.top < 0:
            self.rect.top = 0
            self.y = self.rect.bottom
            if self.vy < 0:
                self.vy = 0
        self.mask = pygame.mask.from_surface(self.image)

    def deplacer(self, touches, plateformes):
        if self.buffer_saut > 0:
            self.buffer_saut -= 1

        self.direction = 0
        vitesse_cible = self.VITESSE if self.au_sol else self.VITESSE_AIR
        cible_vx = 0.0

        if touches[pygame.K_LEFT] or touches[pygame.K_q]:
<<<<<<< HEAD
            self.x -= vitesse
            self.direction = -1
        if touches[pygame.K_RIGHT] or touches[pygame.K_d]:
            self.x += vitesse
            self.direction = 1

        self.vy += GRAVITE_JOUEUR
        self.y += self.vy
        self.au_sol = False

        # sol provisoire (à remplacer par les plateformes)
        # ">=" et pas ">" : sinon le joueur est "au sol" une image sur deux
        # et le saut ne répond qu'une fois sur deux.
        if self.y >= HAUTEUR:
            self.y = HAUTEUR
            self.impact = self.vy
=======
            cible_vx = -vitesse_cible
            self.direction = -1
        if touches[pygame.K_RIGHT] or touches[pygame.K_d]:
            cible_vx = vitesse_cible
            self.direction = 1

        # Si le pouvoir "glissade" est actif, le joueur conserve son élan au sol (effet patinoire rapide)
        if self.glissade and self.au_sol:
            if cible_vx != 0:
                self.vx = cible_vx * 1.35
            else:
                self.vx *= 0.92
                if abs(self.vx) < 0.2:
                    self.vx = 0.0
        else:
            self.vx = cible_vx

        self.rect.x += round(self.vx)
        if self.rect.left < 0:
            self.rect.left = 0
            self.vx = 0.0
        elif self.rect.right > LARGEUR:
            self.rect.right = LARGEUR
            self.vx = 0.0

        self.vy += GRAVITE
        self.rect.y += round(self.vy)
        self.au_sol = False

        if self.rect.top < 0:
            self.rect.top = 0
            self.vy = 0

        if self.rect.bottom >= HAUTEUR:
            self.rect.bottom = HAUTEUR
>>>>>>> 4d15907b329293a40be8d67bdb4e79a8a03abe21
            self.vy = 0
            self.au_sol = True
            self.sauts_restants = self.NB_SAUTS

        self.choisir_image()

    def dessiner(self, surface):
        surface.blit(self.image, self.rect)


class Hamecon:
    VITESSE_ROTATION = 8

<<<<<<< HEAD
    def __init__(self, vitesse):
        self.image_base = charger("Hamecon.png", ECHELLE)
=======
    def __init__(self, vitesse, echelle=1.0):
        img = charger("Hamecon.png")
        self.image_base = _redimensionner_sprite(img, echelle)
>>>>>>> 4d15907b329293a40be8d67bdb4e79a8a03abe21
        self.rayon = self.image_base.get_width() // 2

        self.x = random.randint(self.rayon, LARGEUR - self.rayon)
        self.y = self.rayon
        angle_depart = math.radians(45)
        signe = random.choice([-1, 1])
        self.vx = signe * vitesse * math.sin(angle_depart)
        self.vy = vitesse * math.cos(angle_depart)

        self.angle = 0
        self.a_rebondi = False
<<<<<<< HEAD
        self.cote = 0            # côté du joueur quand il est au-dessus : -1 gauche, 1 droite, 0 inconnu
        self.condamne = False    # True = le joueur l'a franchi : il va exploser (affiché en rouge)
        self.image_rouge = self._teinter_rouge(self.image_base)
        self._maj_image()

    @staticmethod
    def _teinter_rouge(image):
        rouge = image.copy()
        rouge.fill((255, 90, 90), special_flags=pygame.BLEND_RGB_MULT)  # retire bleu et vert
        rouge.fill((130, 0, 0), special_flags=pygame.BLEND_RGB_ADD)     # ajoute du rouge
        return rouge

    def set_condamne(self, valeur):
        self.condamne = valeur
        self._maj_image()

    def _maj_image(self):
        # On tourne l'image de départ (jamais l'image déjà tournée : elle se déformerait),
        # puis on recalcule le rectangle et le masque pour que la hitbox tourne aussi.
        base = self.image_rouge if self.condamne else self.image_base
        self.image = pygame.transform.rotate(base, self.angle)
=======
        self.cote = 0
        self._maj_image()

    def _maj_image(self):
        self.image = pygame.transform.rotate(self.image_base, self.angle)
>>>>>>> 4d15907b329293a40be8d67bdb4e79a8a03abe21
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


class Explosion:
<<<<<<< HEAD
    """Onde de choc (les éclats sont gérés par les particules)."""
    DUREE = 20  # en images
=======
    DUREE = 20
>>>>>>> 4d15907b329293a40be8d67bdb4e79a8a03abe21

    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.age = 0
<<<<<<< HEAD
=======
        self.eclats = [(random.uniform(0, 2 * math.pi), random.uniform(1.5, 4.5))
                       for _ in range(12)]
>>>>>>> 4d15907b329293a40be8d67bdb4e79a8a03abe21

    def mettre_a_jour(self):
        self.age += 1

    def est_finie(self):
        return self.age >= self.DUREE

    def dessiner(self, surface):
<<<<<<< HEAD
        t = self.age / self.DUREE  # 0 au début, 1 à la fin
        pygame.draw.circle(surface, (255, 220, 80), (round(self.x), round(self.y)),
                           round((8 + 30 * t) * ECHELLE), max(1, round(6 * (1 - t) * ECHELLE)))
=======
        t = self.age / self.DUREE
        centre = (round(self.x), round(self.y))
        pygame.draw.circle(surface, (255, 220, 80), centre,
                           round(8 + 30 * t), max(1, round(6 * (1 - t))))
        for angle, vitesse in self.eclats:
            px = self.x + math.cos(angle) * vitesse * self.age
            py = self.y + math.sin(angle) * vitesse * self.age
            pygame.draw.circle(surface, (255, 120, 0), (round(px), round(py)),
                               max(1, round(3 * (1 - t))))
>>>>>>> 4d15907b329293a40be8d67bdb4e79a8a03abe21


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
    """Pièce lâchée par un hameçon qui explose : elle jaillit, retombe, rebondit,
    puis attend d'être ramassée (elle clignote avant de disparaître)."""
    DUREE_VIE = 600  # images (10 secondes)
    CLIGNOTE = 120   # elle clignote pendant les 2 dernières secondes

    def __init__(self, x, y, vx=0.0, vy=-5.0):
        self.image = charger("coin.png", ECHELLE)
        self.rect = self.image.get_rect()
        self.x = float(x)
        self.y = float(y)
        self.vx = vx
        self.vy = vy  # négatif = vers le haut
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
                self.vy = -self.vy * 0.5  # rebond amorti
                if abs(self.vy) < 1:
                    self.vy = 0
            self.vx *= 0.85  # frottement au sol

        self.rect.center = (round(self.x), round(self.y))

    def est_perdue(self):
        return self.age >= self.DUREE_VIE

    def dessiner(self, surface):
        if self.age > self.DUREE_VIE - self.CLIGNOTE and (self.age // 6) % 2:
            return  # image sautée : ça fait clignoter
        surface.blit(self.image, self.rect)


class Jeu:
    def __init__(self, etat):
<<<<<<< HEAD
        self.etat = etat  # argent et meilleur score partagés avec le menu et l'arène
        self.police = pygame.font.Font(None, 28)
        self.police_petite = pygame.font.Font(None, 26)
        self.police_grande = pygame.font.Font(None, 40)
        self.plateformes = []
        self.combo = Combo()
        self.sons = Sons()
=======
        self.etat = etat
        self.police = pygame.font.Font(None, 28)
        self.police_petite = pygame.font.Font(None, 18)
        self.plateformes = []

        # Mini-emplacements d'inventaire en haut à droite pendant le jeu
        self.rects_inventaire = [
            pygame.Rect(20 + i * 68, 52, 62, 26) for i in range(4)
        ]
>>>>>>> 4d15907b329293a40be8d67bdb4e79a8a03abe21
        self.reinitialiser()

    def reinitialiser(self):
        self.joueur = Joueur(LARGEUR // 2, HAUTEUR, self.etat.stats)
        self.hamecons = []
        self.explosions = []
<<<<<<< HEAD
        self.pieces_lachees = []
        self.franchis = set()  # hameçons que le joueur a franchis pendant le saut en cours
=======
        self.franchis = set()
>>>>>>> 4d15907b329293a40be8d67bdb4e79a8a03abe21
        self.piece = Piece(self.plateformes)
        self.particules = Particules()
        self.textes = []
        self.tremblement = Tremblement()
        self.combo.perdre()
        self.gel = 0           # images de "pause" après une explosion (impact)
        self.score = 0
        self.record_initial = self.etat.score
        self.record_annonce = False
        self.temps = 0
        self.prochain_hamecon = INTERVALLE_DEPART
        self.perdu = False

    # ------------------------- événements -------------------------
    def gerer_evenement(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_SPACE, pygame.K_UP, pygame.K_z):
                depuis_le_sol = self.joueur.au_sol
                if self.joueur.sauter():
                    self.effet_saut(depuis_le_sol)
                    self.sons.jouer("saut" if depuis_le_sol else "double_saut")
                elif not self.perdu:
                    # Jump buffer : mémorise l'appui juste avant l'atterrissage
                    self.joueur.buffer_saut = JUMP_BUFFER
            if event.key == pygame.K_r and self.perdu:
                self.etat.stats.reinitialiser_pouvoirs_partie()
                self.reinitialiser()
<<<<<<< HEAD
        elif event.type == pygame.KEYUP:
            if event.key in (pygame.K_SPACE, pygame.K_UP, pygame.K_z):
                if self.joueur.vy < 0:
                    self.joueur.vy *= 0.55  # coupe doucement la montée (saut variable)
=======

        # Permet aussi de cliquer sur un objet de l'inventaire en haut pendant la partie
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and not self.perdu:
            for i, rect in enumerate(self.rects_inventaire):
                if rect.collidepoint(event.pos) and i < len(self.etat.stats.inventaire):
                    self.etat.stats.utiliser_objet(i)
                    self.joueur.appliquer_nouveaux_pouvoirs()
                    break
>>>>>>> 4d15907b329293a40be8d67bdb4e79a8a03abe21
        return None

    # --------------------------- effets ---------------------------
    def texte(self, x, y, contenu, couleur, grand=False):
        if len(self.textes) < 25:
            police = self.police_grande if grand else self.police_petite
            self.textes.append(TexteFlottant(x, y, contenu, couleur, police))

    def effet_saut(self, depuis_le_sol):
        x, y = self.joueur.rect.midbottom
        if depuis_le_sol:   # nuage de poussière sous les pieds
            self.particules.emettre(x, y, 8, POUSSIERE, vitesse=(1, 3.5), angle=HAUT,
                                    taille=(4, 8), vie=(14, 24), gravite=0.04)
        else:               # 2e saut : petit souffle bleu vers le bas
            self.particules.emettre(x, y, 10, BLEUS, vitesse=(1.5, 4), angle=BAS,
                                    taille=(3, 6), vie=(10, 20), gravite=0.0)

    def effets_deplacement(self, etait_au_sol):
        j = self.joueur
        x, y = j.rect.midbottom
        if j.au_sol and not etait_au_sol:   # atterrissage
            if j.impact > 7:
                self.particules.emettre(x, y, min(16, int(j.impact)), POUSSIERE,
                                        vitesse=(2, 5), angle=(math.pi, 2 * math.pi),
                                        taille=(4, 8), vie=(14, 26), gravite=0.04)
        elif j.au_sol and j.direction != 0 and self.temps % 5 == 0:   # poussière de course
            self.particules.emettre(x - j.direction * j.rect.width * 0.3, y, 1, POUSSIERE,
                                    vitesse=(0.5, 1.5), angle=HAUT, taille=(3, 6),
                                    vie=(10, 18), gravite=0.02)

    def effet_palier(self, mult):
        """Le multiplicateur de combo vient d'augmenter."""
        x, y = self.joueur.rect.center
        rouge = mult >= SEUIL_ROUGE
        self.particules.emettre(x, y, 28, ROUGES if rouge else BLEUS, vitesse=(3, 8),
                                taille=(4, 8), vie=(20, 36), gravite=0.05)
        self.texte(x, y - 50, f"COMBO x{mult} !", (255, 90, 80) if rouge else (120, 190, 255),
                   grand=True)
        self.sons.jouer("combo")

    def gagner_argent(self, position):
        self.etat.money += VALEUR_PIECE
        self.particules.emettre(position[0], position[1], 8, OR, vitesse=(1, 4),
                                taille=(3, 5), vie=(10, 20), gravite=0.0)
        self.texte(position[0], position[1] - 18, f"+{VALEUR_PIECE} $", (255, 225, 90))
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
        self.etat.sauvegarder()

    def maj_effets(self):
        """Mis à jour même quand la partie est perdue : les effets finissent leur course."""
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

    # ------------------------ difficulté ------------------------
    def parametres_difficulte(self):
        """Renvoie (intervalle_frames, vitesse_hamecon) selon le temps et le score."""
        secondes = self.temps / 60.0
        progression = min(1.0, secondes / 120.0 + self.score / 250.0)
        intervalle = round(INTERVALLE_DEPART - (INTERVALLE_DEPART - INTERVALLE_MIN) * progression)
        vitesse = VITESSE_DEPART + (VITESSE_MAX - VITESSE_DEPART) * progression
        return intervalle, vitesse

    # ------------------------ règles du jeu ------------------------
    def detecter_passages(self):
        j = self.joueur.rect
        for h in self.hamecons:
            if j.bottom > h.rect.centery:
                h.cote = 0
                continue
            dx = j.centerx - h.rect.centerx
            if dx == 0:
                continue
            cote = 1 if dx > 0 else -1
            if h.cote != 0 and cote != h.cote:
                if h in self.franchis:
                    self.franchis.remove(h)
                    h.set_condamne(False)   # redevient normal
                else:
                    self.franchis.add(h)
                    h.set_condamne(True)    # devient rouge : il va exploser à l'atterrissage
            h.cote = cote

    def exploser_franchis(self):
<<<<<<< HEAD
        """Le joueur retouche le sol : chaque hameçon franchi explose.
        Chacun fait monter le combo ; le multiplicateur donne plus de score et plus de pièces."""
        a_explose = False
        for h in self.franchis:
            if h not in self.hamecons:  # il a pu sortir de l'écran entre-temps
                continue
            a_explose = True
            self.hamecons.remove(h)
            cx, cy = h.rect.center

            ancien, nouveau = self.combo.ajouter()
            mult = self.combo.multiplicateur
            self.score += mult

            if self.etat.maj_meilleur_score(self.score):
                if self.record_initial > 0 and not self.record_annonce:
                    self.record_annonce = True
                    self.texte(LARGEUR // 2, 130, "NOUVEAU RECORD !", (255, 225, 90), grand=True)

            self.explosions.append(Explosion(cx, cy))
            self.particules.emettre(cx, cy, 22, FEU, vitesse=(2, 7), taille=(4, 8),
                                    vie=(18, 34), gravite=0.2)
            self.texte(cx, cy - 10, f"+{mult}", (255, 240, 120))
            for _ in range(mult):   # plus le combo est haut, plus il y a de pièces
                if len(self.pieces_lachees) < MAX_PIECES:
                    self.pieces_lachees.append(
                        PieceLachee(cx, cy, random.uniform(-4, 4), random.uniform(-9, -4)))

            self.tremblement.secouer(4 + mult)
            self.gel = max(self.gel, 3)   # mini-pause : l'explosion "claque" davantage
            if nouveau > ancien:
                self.effet_palier(nouveau)

        if a_explose:
            self.sons.jouer("explosion")

=======
        mult = self.etat.stats.multiplicateur_score
        for h in self.franchis:
            if h in self.hamecons:
                self.hamecons.remove(h)
                self.explosions.append(Explosion(h.rect.centerx, h.rect.centery))
                self.score += 1 * mult
>>>>>>> 4d15907b329293a40be8d67bdb4e79a8a03abe21
        self.franchis.clear()
        for h in self.hamecons:
            h.cote = 0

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

<<<<<<< HEAD
        # apparition progressive des hameçons
        self.prochain_hamecon -= 1
        if self.prochain_hamecon <= 0:
            intervalle, vitesse = self.parametres_difficulte()
            self.hamecons.append(Hamecon(vitesse))
            self.prochain_hamecon = intervalle
=======
        if self.temps % 90 == 0:
            self.hamecons.append(Hamecon(3, echelle=self.etat.stats.echelle_scie))
>>>>>>> 4d15907b329293a40be8d67bdb4e79a8a03abe21

        for hamecon in self.hamecons[:]:
            hamecon.deplacer()
            if hamecon.touche(self.joueur):
<<<<<<< HEAD
                self.mourir()
=======
                self.perdu = True
                self.joueur.mort = True
                self.joueur.choisir_image()
                self.etat.score = max(self.etat.score, self.score)
                self.etat.stats.reinitialiser_pouvoirs_partie()
>>>>>>> 4d15907b329293a40be8d67bdb4e79a8a03abe21
            elif hamecon.est_sortie():
                self.hamecons.remove(hamecon)
            elif hamecon.condamne and self.temps % 3 == 0:   # étincelles : il va exploser
                self.particules.emettre(hamecon.rect.centerx, hamecon.rect.centery, 1,
                                        ROUGES, vitesse=(0.5, 1.5), taille=(3, 5),
                                        vie=(10, 16), gravite=0.0)

        if not self.perdu:
            if not self.joueur.au_sol:
                self.detecter_passages()
            elif not etait_au_sol:
                self.exploser_franchis()

<<<<<<< HEAD
            # Jump buffer : déclenche le saut immédiatement si appuyé juste avant l'atterrissage
            if self.joueur.au_sol and self.joueur.buffer_saut > 0:
                if self.joueur.sauter():
                    self.effet_saut(True)
                    self.sons.jouer("saut")
=======
        if self.joueur.hitbox.colliderect(self.piece.rect):
            self.etat.money += self.etat.stats.valeur_piece
            self.piece.repositionner(self.plateformes)
>>>>>>> 4d15907b329293a40be8d67bdb4e79a8a03abe21

            self.ramasser_pieces()
            if self.combo.mettre_a_jour():
                self.texte(LARGEUR // 2, 110, "Combo perdu", (170, 170, 190))

    # ------------------------- affichage -------------------------
    def dessiner(self, surface):
        self.piece.dessiner(surface)
        for p in self.pieces_lachees:
            p.dessiner(surface)
        self.joueur.dessiner(surface)
        for hamecon in self.hamecons:
            hamecon.dessiner(surface)
        for explosion in self.explosions:
            explosion.dessiner(surface)
        self.particules.dessiner(surface)

        # Tremblement : on décale tout ce qui est déjà dessiné (fond compris).
        # Le bord laisse voir l'image non décalée, ça ne se remarque pas.
        dx, dy = self.tremblement.decalage()
        if dx or dy:
            copie = surface.copy()
            surface.blit(copie, (dx, dy))

        # Interface : ne tremble pas
        for t in self.textes:
            t.dessiner(surface)
        texte = f"Score : {self.score} (Max {self.etat.score})  |  {self.etat.money} $"
        surface.blit(self.police.render(texte, True, COULEUR_TEXTE), (20, 20))
<<<<<<< HEAD
        self.combo.dessiner(surface)
=======

        # Affichage de l'inventaire cliquable en haut de l'écran de jeu
        for i, rect in enumerate(self.rects_inventaire):
            if i < len(self.etat.stats.inventaire):
                cle = self.etat.stats.inventaire[i]
                obj = CATALOGUE_OBJETS[cle]
                pygame.draw.rect(surface, (20, 20, 50), rect, border_radius=5)
                pygame.draw.rect(surface, obj["couleur"], rect, 1, border_radius=5)
                t = self.police_petite.render(obj["code"], True, obj["couleur"])
                surface.blit(t, t.get_rect(center=rect.center))

>>>>>>> 4d15907b329293a40be8d67bdb4e79a8a03abe21
        if self.perdu:
            msg = self.police.render("Perdu ! R pour rejouer, Echap pour le menu", True, COULEUR_TEXTE)
            surface.blit(msg, msg.get_rect(center=(LARGEUR // 2, HAUTEUR // 2)))
