import random
import math
import pygame
from constantes import LARGEUR, HAUTEUR, COULEUR_TEXTE
from sprites import charger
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

        self.frames_droite = [self.img_droite, self.img_micourse_D]
        self.frames_gauche = [self.img_gauche, self.img_micourse_G]
        self.anim = 0

        self.image = self.img_immobile
        self.rect = self.image.get_rect(midbottom=(x, y))
        self.mask = pygame.mask.from_surface(self.image)
        self.vx = 0.0
        self.vy = 0
        self.au_sol = False
        self.sauts_restants = self.NB_SAUTS
        self.direction = 0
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
        bonus = self.stats.bonus_hitbox_piece
        return self.rect.inflate(-8 + bonus, -4 + bonus)

    def sauter(self):
        if self.sauts_restants > 0 and not self.mort:
            self.vy = -self.FORCE_SAUT
            self.sauts_restants -= 1
            self.au_sol = False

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

        pieds = self.rect.midbottom
        self.rect = self.image.get_rect(midbottom=pieds)
        if self.rect.left < 0:
            self.rect.left = 0
        if self.rect.right > LARGEUR:
            self.rect.right = LARGEUR
        self.mask = pygame.mask.from_surface(self.image)

    def deplacer(self, touches, plateformes):
        self.direction = 0
        vitesse_cible = self.VITESSE if self.au_sol else self.VITESSE_AIR
        cible_vx = 0.0

        if touches[pygame.K_LEFT] or touches[pygame.K_q]:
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
            self.vy = 0
            self.au_sol = True
            self.sauts_restants = self.NB_SAUTS

        self.choisir_image()

    def dessiner(self, surface):
        surface.blit(self.image, self.rect)


class Hamecon:
    VITESSE_ROTATION = 8

    def __init__(self, vitesse, echelle=1.0):
        img = charger("Hamecon.png")
        self.image_base = _redimensionner_sprite(img, echelle)
        self.rayon = self.image_base.get_width() // 2

        self.x = random.randint(self.rayon, LARGEUR - self.rayon)
        self.y = self.rayon
        angle_depart = math.radians(45)
        signe = random.choice([-1, 1])
        self.vx = signe * vitesse * math.sin(angle_depart)
        self.vy = vitesse * math.cos(angle_depart)

        self.angle = 0
        self.a_rebondi = False
        self.cote = 0
        self._maj_image()

    def _maj_image(self):
        self.image = pygame.transform.rotate(self.image_base, self.angle)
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
    DUREE = 20

    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.age = 0
        self.eclats = [(random.uniform(0, 2 * math.pi), random.uniform(1.5, 4.5))
                       for _ in range(12)]

    def mettre_a_jour(self):
        self.age += 1

    def est_finie(self):
        return self.age >= self.DUREE

    def dessiner(self, surface):
        t = self.age / self.DUREE
        centre = (round(self.x), round(self.y))
        pygame.draw.circle(surface, (255, 220, 80), centre,
                           round(8 + 30 * t), max(1, round(6 * (1 - t))))
        for angle, vitesse in self.eclats:
            px = self.x + math.cos(angle) * vitesse * self.age
            py = self.y + math.sin(angle) * vitesse * self.age
            pygame.draw.circle(surface, (255, 120, 0), (round(px), round(py)),
                               max(1, round(3 * (1 - t))))


class Piece:
    def __init__(self, plateformes):
        self.image = charger("coin.png")
        self.rect = self.image.get_rect()
        self.repositionner(plateformes)

    def repositionner(self, plateformes):
        self.rect.x = random.randint(0, LARGEUR - self.rect.width)
        self.rect.bottom = HAUTEUR - random.randint(0, 50)

    def dessiner(self, surface):
        surface.blit(self.image, self.rect)


class Jeu:
    def __init__(self, etat):
        self.etat = etat
        self.police = pygame.font.Font(None, 28)
        self.police_petite = pygame.font.Font(None, 18)
        self.plateformes = []

        # Mini-emplacements d'inventaire en haut à droite pendant le jeu
        self.rects_inventaire = [
            pygame.Rect(20 + i * 68, 52, 62, 26) for i in range(4)
        ]
        self.reinitialiser()

    def reinitialiser(self):
        self.joueur = Joueur(LARGEUR // 2, HAUTEUR, self.etat.stats)
        self.hamecons = []
        self.explosions = []
        self.franchis = set()
        self.piece = Piece(self.plateformes)
        self.score = 0
        self.temps = 0
        self.perdu = False

    def gerer_evenement(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_SPACE, pygame.K_UP, pygame.K_z):
                self.joueur.sauter()
            if event.key == pygame.K_r and self.perdu:
                self.etat.stats.reinitialiser_pouvoirs_partie()
                self.reinitialiser()

        # Permet aussi de cliquer sur un objet de l'inventaire en haut pendant la partie
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and not self.perdu:
            for i, rect in enumerate(self.rects_inventaire):
                if rect.collidepoint(event.pos) and i < len(self.etat.stats.inventaire):
                    self.etat.stats.utiliser_objet(i)
                    self.joueur.appliquer_nouveaux_pouvoirs()
                    break
        return None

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
                else:
                    self.franchis.add(h)
            h.cote = cote

    def exploser_franchis(self):
        mult = self.etat.stats.multiplicateur_score
        for h in self.franchis:
            if h in self.hamecons:
                self.hamecons.remove(h)
                self.explosions.append(Explosion(h.rect.centerx, h.rect.centery))
                self.score += 1 * mult
        self.franchis.clear()
        for h in self.hamecons:
            h.cote = 0

    def mettre_a_jour(self):
        if self.perdu:
            return
        self.temps += 1
        etait_au_sol = self.joueur.au_sol
        touches = pygame.key.get_pressed()
        self.joueur.deplacer(touches, self.plateformes)

        if self.temps % 90 == 0:
            self.hamecons.append(Hamecon(3, echelle=self.etat.stats.echelle_scie))

        for hamecon in self.hamecons[:]:
            hamecon.deplacer()
            if hamecon.touche(self.joueur):
                self.perdu = True
                self.joueur.mort = True
                self.joueur.choisir_image()
                self.etat.score = max(self.etat.score, self.score)
                self.etat.stats.reinitialiser_pouvoirs_partie()
            elif hamecon.est_sortie():
                self.hamecons.remove(hamecon)

        if not self.perdu:
            if not self.joueur.au_sol:
                self.detecter_passages()
            elif not etait_au_sol:
                self.exploser_franchis()

        if self.joueur.hitbox.colliderect(self.piece.rect):
            self.etat.money += self.etat.stats.valeur_piece
            self.piece.repositionner(self.plateformes)

        for explosion in self.explosions[:]:
            explosion.mettre_a_jour()
            if explosion.est_finie():
                self.explosions.remove(explosion)

    def dessiner(self, surface):
        self.piece.dessiner(surface)
        self.joueur.dessiner(surface)
        for hamecon in self.hamecons:
            hamecon.dessiner(surface)
        for explosion in self.explosions:
            explosion.dessiner(surface)

        texte = f"Score : {self.score}   |   Argent : {self.etat.money} $"
        surface.blit(self.police.render(texte, True, COULEUR_TEXTE), (20, 20))

        # Affichage de l'inventaire cliquable en haut de l'écran de jeu
        for i, rect in enumerate(self.rects_inventaire):
            if i < len(self.etat.stats.inventaire):
                cle = self.etat.stats.inventaire[i]
                obj = CATALOGUE_OBJETS[cle]
                pygame.draw.rect(surface, (20, 20, 50), rect, border_radius=5)
                pygame.draw.rect(surface, obj["couleur"], rect, 1, border_radius=5)
                t = self.police_petite.render(obj["code"], True, obj["couleur"])
                surface.blit(t, t.get_rect(center=rect.center))

        if self.perdu:
            msg = self.police.render("Perdu ! R pour rejouer, Echap pour le menu", True, COULEUR_TEXTE)
            surface.blit(msg, msg.get_rect(center=(LARGEUR // 2, HAUTEUR // 2)))
