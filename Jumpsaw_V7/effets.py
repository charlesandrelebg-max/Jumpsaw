"""Petits effets visuels réutilisables : particules, textes qui montent, tremblement d'écran."""
import math
import random
import pygame


class Particule:
    def __init__(self, x, y, vx, vy, couleur, taille, vie, gravite, frottement):
        self.x, self.y = x, y
        self.vx, self.vy = vx, vy
        self.couleur = couleur
        self.taille = taille
        self.vie = vie
        self.vie_max = vie
        self.gravite = gravite
        self.frottement = frottement

    def mettre_a_jour(self):
        self.vx *= self.frottement
        self.vy = self.vy * self.frottement + self.gravite
        self.x += self.vx
        self.y += self.vy
        self.vie -= 1

    def dessiner(self, surface):
        # le petit carré rétrécit en fin de vie, puis disparaît
        taille = max(1, round(self.taille * self.vie / self.vie_max))
        pygame.draw.rect(surface, self.couleur,
                         (round(self.x - taille / 2), round(self.y - taille / 2), taille, taille))


class Particules:
    MAX = 400  # sécurité : jamais plus de 400 particules en même temps

    def __init__(self):
        self.liste = []

    def emettre(self, x, y, n, couleurs, vitesse=(1, 4), angle=(0, 2 * math.pi),
                taille=(3, 6), vie=(15, 30), gravite=0.15, frottement=0.96):
        """Lance n particules depuis (x, y).
        angle : en radians (écran : 0 = droite, pi/2 = bas, 3pi/2 = haut)."""
        for _ in range(n):
            if len(self.liste) >= self.MAX:
                return
            a = random.uniform(*angle)
            v = random.uniform(*vitesse)
            self.liste.append(Particule(x, y, math.cos(a) * v, math.sin(a) * v,
                                        random.choice(couleurs), random.uniform(*taille),
                                        random.randint(*vie), gravite, frottement))

    def mettre_a_jour(self):
        for p in self.liste:
            p.mettre_a_jour()
        self.liste = [p for p in self.liste if p.vie > 0]

    def dessiner(self, surface):
        for p in self.liste:
            p.dessiner(surface)


class TexteFlottant:
    """Texte qui monte doucement en s'effaçant (+1, COMBO x2 !...)."""

    def __init__(self, x, y, texte, couleur, police, vie=45):
        clair = police.render(texte, True, couleur)
        ombre = police.render(texte, True, (0, 0, 0))
        self.image = pygame.Surface((clair.get_width() + 2, clair.get_height() + 2),
                                    pygame.SRCALPHA)
        self.image.blit(ombre, (2, 2))
        self.image.blit(clair, (0, 0))
        self.x, self.y = x, y
        self.vie = vie

    def mettre_a_jour(self):
        self.y -= 1
        self.vie -= 1

    def est_finie(self):
        return self.vie <= 0

    def dessiner(self, surface):
        self.image.set_alpha(min(255, self.vie * 12))  # s'efface sur les 20 dernières images
        surface.blit(self.image, self.image.get_rect(center=(round(self.x), round(self.y))))


class Tremblement:
    """Tremblement d'écran : secouer(force) puis il s'atténue tout seul."""

    def __init__(self):
        self.force = 0.0

    def secouer(self, force):
        self.force = max(self.force, force)  # on garde la plus forte secousse en cours

    def mettre_a_jour(self):
        self.force *= 0.85
        if self.force < 0.4:
            self.force = 0.0

    def decalage(self):
        if self.force == 0:
            return 0, 0
        return (round(random.uniform(-self.force, self.force)),
                round(random.uniform(-self.force, self.force)))
