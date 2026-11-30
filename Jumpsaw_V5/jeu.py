import random
import math
import pygame
from constantes import LARGEUR, HAUTEUR, COULEUR_TEXTE
from sprites import charger

GRAVITE = 0.45
VALEUR_PIECE = 1  # argent gagné par pièce ramassée


class Joueur:
    VITESSE = 4        # vitesse au sol (pixels par image)
    VITESSE_AIR = 5    # vitesse en l'air, un peu plus rapide (entier : un Rect
                       # ne garde pas les décimales)
    NB_SAUTS = 2       # double saut
    DELAI_ANIM = 6     # images d'écran entre deux sprites de l'animation de course
    # Les 2 sauts mis bout à bout montent jusqu'au milieu de la fenêtre : chaque saut
    # fait donc HAUTEUR / 2 / NB_SAUTS. Vitesse de départ : v = racine(2 * g * hauteur).
    HAUTEUR_SAUT = HAUTEUR / 2 / NB_SAUTS
    FORCE_SAUT = math.sqrt(2 * GRAVITE * HAUTEUR_SAUT)

    def __init__(self, x, y):
        """(x, y) = milieu du bas du personnage (ses pieds)."""
        self.img_droite = charger("perso_course_D.png")
        self.img_gauche = charger("perso_course_G.png")
        self.img_immobile = charger("perso_immobile.png")
        self.img_saut = charger("perso_saut.png")
        self.img_mort = charger("perso_mort.png")
        self.img_micourse_D = charger("perso_micourse_D.png")
        self.img_micourse_G = charger("perso_micourse_G.png")
        # animation de course : on alterne "course" et "mi-course"
        self.frames_droite = [self.img_droite, self.img_micourse_D]
        self.frames_gauche = [self.img_gauche, self.img_micourse_G]
        self.anim = 0

        self.image = self.img_immobile
        self.rect = self.image.get_rect(midbottom=(x, y))
        self.mask = pygame.mask.from_surface(self.image)  # hitbox pixel par pixel
        self.vy = 0
        self.au_sol = False
        self.sauts_restants = self.NB_SAUTS
        self.direction = 0  # -1 gauche, 0 immobile, 1 droite
        self.mort = False

    @property
    def hitbox(self):
        # Rectangle un peu plus petit que le sprite (pour ramasser les pièces)
        return self.rect.inflate(-8, -4)

    def aller_gauche(self, vitesse):
        self.rect.x -= vitesse
        if self.rect.left < 0:
            self.rect.left = 0

    def aller_droite(self, vitesse):
        self.rect.x += vitesse
        if self.rect.right > LARGEUR:
            self.rect.right = LARGEUR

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

        # Les images n'ont pas toutes la même taille : on garde les pieds au même endroit
        pieds = self.rect.midbottom
        self.rect = self.image.get_rect(midbottom=pieds)
        if self.rect.left < 0:
            self.rect.left = 0
        if self.rect.right > LARGEUR:
            self.rect.right = LARGEUR
        self.mask = pygame.mask.from_surface(self.image)

    def deplacer(self, touches, plateformes):
        self.direction = 0
        vitesse = self.VITESSE if self.au_sol else self.VITESSE_AIR
        if touches[pygame.K_LEFT] or touches[pygame.K_q]:
            self.aller_gauche(vitesse)
            self.direction = -1
        if touches[pygame.K_RIGHT] or touches[pygame.K_d]:
            self.aller_droite(vitesse)
            self.direction = 1

        self.vy += GRAVITE
        self.rect.y += round(self.vy)
        self.au_sol = False

        # plafond : on ne sort pas de la fenêtre par le haut
        if self.rect.top < 0:
            self.rect.top = 0
            self.vy = 0

        # sol provisoire (à remplacer par les plateformes)
        # ">=" et pas ">" : sinon le joueur est "au sol" une frame sur deux
        # et le saut ne répond qu'une fois sur deux.
        if self.rect.bottom >= HAUTEUR:
            self.rect.bottom = HAUTEUR
            self.vy = 0
            self.au_sol = True
            self.sauts_restants = self.NB_SAUTS  # on retouche le sol : sauts rechargés

        self.choisir_image()

    def dessiner(self, surface):
        surface.blit(self.image, self.rect)


class Hamecon:
    VITESSE_ROTATION = 8  # degrés par image

    def __init__(self, vitesse):
        self.image_base = charger("Hamecon.png")
        self.rayon = self.image_base.get_width() // 2

        self.x = random.randint(self.rayon, LARGEUR - self.rayon)
        self.y = self.rayon
        angle_depart = math.radians(45)
        signe = random.choice([-1, 1])
        self.vx = signe * vitesse * math.sin(angle_depart)
        self.vy = vitesse * math.cos(angle_depart)

        self.angle = 0           # sert uniquement à l'affichage, pas à la trajectoire
        self.a_rebondi = False
        self.cote = 0            # côté du joueur quand il est au-dessus : -1 gauche, 1 droite, 0 inconnu
        self._maj_image()

    def _maj_image(self):
        # On tourne l'image de départ (jamais l'image déjà tournée : elle se déformerait),
        # puis on recalcule le rectangle et le masque pour que la hitbox tourne aussi.
        self.image = pygame.transform.rotate(self.image_base, self.angle)
        self.mask = pygame.mask.from_surface(self.image)
        self.rect = self.image.get_rect(center=(round(self.x), round(self.y)))

    def deplacer(self):
        # Le cap (vx, vy) ne change que par les rebonds : la rotation est visuelle.
        self.x += self.vx
        self.y += self.vy
        self.angle = (self.angle + self.VITESSE_ROTATION) % 360

        # rebond sur les murs latéraux
        if self.x - self.rayon < 0:
            self.x = self.rayon
            self.vx = -self.vx
        elif self.x + self.rayon > LARGEUR:
            self.x = LARGEUR - self.rayon
            self.vx = -self.vx

        # rebond sur le sol (vy > 0 : on ne rebondit que si on descend)
        if self.y + self.rayon >= HAUTEUR and self.vy > 0:
            self.y = HAUTEUR - self.rayon
            self.vy = -self.vy
            self.a_rebondi = True

        self._maj_image()

    def est_sortie(self):
        # après le rebond, il remonte et disparaît par le haut de la fenêtre
        return self.a_rebondi and self.rect.bottom < 0

    def touche(self, joueur):
        # 1) test rapide avec les rectangles
        if not self.rect.colliderect(joueur.rect):
            return False
        # 2) test précis : les pixels visibles des deux sprites se chevauchent ?
        decalage = (joueur.rect.x - self.rect.x, joueur.rect.y - self.rect.y)
        return self.mask.overlap(joueur.mask, decalage) is not None

    def dessiner(self, surface):
        surface.blit(self.image, self.rect)


class Explosion:
    DUREE = 20  # en images (un tiers de seconde)

    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.age = 0
        # quelques éclats projetés dans des directions au hasard
        self.eclats = [(random.uniform(0, 2 * math.pi), random.uniform(1.5, 4.5))
                       for _ in range(12)]

    def mettre_a_jour(self):
        self.age += 1

    def est_finie(self):
        return self.age >= self.DUREE

    def dessiner(self, surface):
        t = self.age / self.DUREE  # 0 au début, 1 à la fin
        centre = (round(self.x), round(self.y))
        # onde de choc qui grandit en s'amincissant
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
        # Sans plateformes : position aléatoire, à portée de saut du joueur
        self.rect.x = random.randint(0, LARGEUR - self.rect.width)
        self.rect.bottom = HAUTEUR - random.randint(0, 50)

    def dessiner(self, surface):
        surface.blit(self.image, self.rect)


class Jeu:
    def __init__(self, etat):
        self.etat = etat  # argent partagé avec le menu et l'arène
        self.police = pygame.font.Font(None, 28)
        self.plateformes = []
        self.reinitialiser()

    def reinitialiser(self):
        self.joueur = Joueur(LARGEUR // 2, HAUTEUR)
        self.hamecons = []
        self.explosions = []
        self.franchis = set()  # hameçons que le joueur a franchis pendant le saut en cours
        self.piece = Piece(self.plateformes)
        self.score = 0
        self.temps = 0
        self.perdu = False

    def gerer_evenement(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_SPACE, pygame.K_UP, pygame.K_z):
                self.joueur.sauter()
            if event.key == pygame.K_r and self.perdu:
                self.reinitialiser()
        return None

    def detecter_passages(self):
        """Repère les hameçons que le joueur franchit : il doit être AU-DESSUS de
        l'hameçon et passer d'un côté à l'autre. Sauter sur place ne compte pas."""
        j = self.joueur.rect
        for h in self.hamecons:
            if j.bottom > h.rect.centery:   # pas au-dessus de lui : on oublie le côté
                h.cote = 0
                continue
            dx = j.centerx - h.rect.centerx
            if dx == 0:
                continue
            cote = 1 if dx > 0 else -1
            if h.cote != 0 and cote != h.cote:
                # changement de côté au-dessus de l'hameçon (si on repasse dans
                # l'autre sens, ça s'annule)
                if h in self.franchis:
                    self.franchis.remove(h)
                else:
                    self.franchis.add(h)
            h.cote = cote

    def exploser_franchis(self):
        """Le joueur retouche le sol : tous les hameçons franchis explosent (+1 chacun)."""
        for h in self.franchis:
            if h in self.hamecons:  # il a pu sortir de l'écran entre-temps
                self.hamecons.remove(h)
                self.explosions.append(Explosion(h.rect.centerx, h.rect.centery))
                self.score += 1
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

        # un nouvel hameçon toutes les 1,5 s environ
        if self.temps % 90 == 0:
            self.hamecons.append(Hamecon(3))

        for hamecon in self.hamecons[:]:
            hamecon.deplacer()
            if hamecon.touche(self.joueur):
                self.perdu = True
                self.joueur.mort = True
                self.joueur.choisir_image()
            elif hamecon.est_sortie():
                self.hamecons.remove(hamecon)

        if not self.perdu:
            if not self.joueur.au_sol:
                self.detecter_passages()
            elif not etait_au_sol:  # on vient de retoucher le sol
                self.exploser_franchis()

        if self.joueur.hitbox.colliderect(self.piece.rect):
            self.etat.money += VALEUR_PIECE   # les pièces donnent de l'argent, pas du score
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
        if self.perdu:
            msg = self.police.render("Perdu ! R pour rejouer, Echap pour le menu", True, COULEUR_TEXTE)
            surface.blit(msg, msg.get_rect(center=(LARGEUR // 2, HAUTEUR // 2)))
