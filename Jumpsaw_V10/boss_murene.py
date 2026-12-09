import math
import random
import pygame
from constantes import LARGEUR, HAUTEUR
from sprites import charger


class AncreElecDiagonale:
    """Ancre électrique visant le milieu de la ligne entre son départ et le joueur, orientée selon sa direction (315° = droite par défaut)."""

    DUREE_ALERTE = 36
    ANGLE_SPRITE_DROITE = 315.0

    def __init__(self, direction, multiplicateur_vitesse=1.0, index_dans_salve=0, cible_joueur=None):
        self.direction = 1 if direction >= 0 else -1
        self.base_sprite = charger("ancre_elec.png", 1.6)
        self.multiplicateur_vitesse = multiplicateur_vitesse
        self.vitesse = 7.6 * 3 * multiplicateur_vitesse

        if self.direction == 1:
            start_x = random.randint(20, max(21, LARGEUR // 2)) - index_dans_salve * 22
        else:
            start_x = random.randint(LARGEUR // 2, max(LARGEUR // 2 + 1, LARGEUR - 20)) + index_dans_salve * 22

        start_y = 65 + index_dans_salve * 24
        self.x = float(start_x)
        self.y = float(start_y)

        if cible_joueur is not None:
            jx, jy = cible_joueur
        else:
            jx, jy = LARGEUR * 0.5, HAUTEUR * 0.65

        # Vise le milieu de la ligne entre (self.x, self.y) et (jx, jy)
        milieu_x = (self.x + jx) * 0.5
        milieu_y = (self.y + jy) * 0.5
        dx = milieu_x - self.x
        dy = milieu_y - self.y
        dist = max(1.0, math.hypot(dx, dy))
        self.vx = (dx / dist) * self.vitesse
        self.vy = (dy / dist) * self.vitesse

        self.alerte = self.DUREE_ALERTE + index_dans_salve * 6
        self.age = 0
        self._maj_sprite()

    def _maj_sprite(self):
        # Angle standard vers la droite = 0° (math.atan2(-vy, vx) en degrés)
        # Le sprite pointe à 315° quand il est orienté vers 0°
        angle_direction = math.degrees(math.atan2(-self.vy, self.vx))
        rotation = angle_direction - self.ANGLE_SPRITE_DROITE
        self.image = pygame.transform.rotate(self.base_sprite, rotation)
        self.mask = pygame.mask.from_surface(self.image)
        self.rect = self.image.get_rect(center=(round(self.x), round(self.y)))

    @property
    def en_alerte(self):
        return self.alerte > 0

    def mettre_a_jour(self):
        self.age += 1
        if self.alerte > 0:
            self.alerte -= 1
            return
        self.x += self.vx
        self.y += self.vy
        self.rect.center = (round(self.x), round(self.y))

    def est_finie(self):
        if self.en_alerte:
            return False
        return (
            self.rect.top > HAUTEUR + 40
            or self.rect.bottom < -40
            or self.rect.right < -40
            or self.rect.left > LARGEUR + 40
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
            if (self.age // 4) % 2 == 0:
                end_x = self.x + self.vx * 24
                end_y = self.y + self.vy * 24
                pygame.draw.line(surface, (110, 220, 255), (round(self.x), round(self.y)), (round(end_x), round(end_y)), 2)
            apercu = self.image.copy()
            apercu.set_alpha(135)
            surface.blit(apercu, self.rect)
            return
        surface.blit(self.image, self.rect)


class AntenneSol:
    """Antenne qui sort du sol au début des électrohameçons et y rentre à la fin."""

    def __init__(self, x_centre=None):
        self.image = charger("antenne.png", 1.7)
        self.mask = pygame.mask.from_surface(self.image)
        self.hauteur_totale = self.image.get_height()
        self.x = x_centre if x_centre is not None else LARGEUR // 2
        self.progression = 0.0  # 0.0 = rentrée dans le sol, 1.0 = sortie complète
        self.etat = "sortie"  # "sortie", "actif", "rentree", "termine"
        self.rect = self._calculer_rect()

    def _calculer_rect(self):
        visible_h = max(1, round(self.hauteur_totale * self.progression))
        return pygame.Rect(
            round(self.x - self.image.get_width() // 2),
            HAUTEUR - visible_h,
            self.image.get_width(),
            visible_h,
        )

    def demander_rentree(self):
        if self.etat != "termine":
            self.etat = "rentree"

    def mettre_a_jour(self):
        if self.etat == "sortie":
            self.progression = min(1.0, self.progression + 0.08)
            if self.progression >= 1.0:
                self.etat = "actif"
        elif self.etat == "rentree":
            self.progression = max(0.0, self.progression - 0.07)
            if self.progression <= 0.0:
                self.etat = "termine"
        self.rect = self._calculer_rect()

    def touche_projectile(self, rect_proj, mask_proj):
        if self.progression <= 0.15:
            return False
        visible_h = max(1, round(self.hauteur_totale * self.progression))
        sub_img = self.image.subsurface((0, self.hauteur_totale - visible_h, self.image.get_width(), visible_h))
        sub_mask = pygame.mask.from_surface(sub_img)
        if not self.rect.colliderect(rect_proj):
            return False
        decalage = (rect_proj.x - self.rect.x, rect_proj.y - self.rect.y)
        return sub_mask.overlap(mask_proj, decalage) is not None

    def dessiner(self, surface):
        if self.progression <= 0.02:
            return
        visible_h = max(1, round(self.hauteur_totale * self.progression))
        zone_source = pygame.Rect(0, self.hauteur_totale - visible_h, self.image.get_width(), visible_h)
        surface.blit(self.image, self.rect, area=zone_source)


class Electrohamecon:
    """Électrohameçon qui tourne rapidement en orbite autour du joueur puis fonce vers lui."""

    DELAI_SECURITE_JOUEUR = 180  # 3 secondes à 60 FPS avant de pouvoir toucher/tuer le joueur

    def __init__(self, angle_depart, rayon_orbite=68, duree_orbite=75):
        self.image = charger("electramecon.png", 1.5)
        self.mask = pygame.mask.from_surface(self.image)
        self.angle = angle_depart
        self.rayon = rayon_orbite
        self.vitesse_angulaire = 0.24 / 5.0
        self.duree_orbite = duree_orbite
        self.age = 0
        self.phase = "orbite"  # "orbite" -> "charge"
        self.x = float(LARGEUR // 2)
        self.y = float(HAUTEUR // 2)
        self.vx = 0.0
        self.vy = 0.0
        self.rect = self.image.get_rect(center=(round(self.x), round(self.y)))

    def mettre_a_jour(self, joueur):
        self.age += 1
        jx, jy = joueur.rect.center
        if self.phase == "orbite":
            self.angle += self.vitesse_angulaire
            rayon_actuel = max(34.0, self.rayon - self.age * 0.25)
            self.x = jx + math.cos(self.angle) * rayon_actuel
            self.y = jy + math.sin(self.angle) * rayon_actuel
            if self.age >= self.duree_orbite:
                self.phase = "charge"
                dx = jx - self.x
                dy = jy - self.y
                dist = max(1.0, math.hypot(dx, dy))
                vitesse_charge = 7.8 / 5.0
                self.vx = (dx / dist) * vitesse_charge
                self.vy = (dy / dist) * vitesse_charge
        else:
            self.x += self.vx
            self.y += self.vy

        self.rect = self.image.get_rect(center=(round(self.x), round(self.y)))

    def est_hors_ecran(self):
        return (
            self.rect.right < -60
            or self.rect.left > LARGEUR + 60
            or self.rect.bottom < -60
            or self.rect.top > HAUTEUR + 60
        )

    def touche_joueur(self, joueur):
        if self.age < self.DELAI_SECURITE_JOUEUR:
            return False
        if not self.rect.colliderect(joueur.rect):
            return False
        decalage = (joueur.rect.x - self.rect.x, joueur.rect.y - self.rect.y)
        return self.mask.overlap(joueur.mask, decalage) is not None

    def dessiner(self, surface):
        apercu = self.image
        if self.age < self.DELAI_SECURITE_JOUEUR:
            apercu = self.image.copy()
            apercu.set_alpha(150)
        surface.blit(apercu, self.rect)


class Murene:
    """Boss de la zone 2 : Murène."""

    PV_MAX = 30

    def __init__(self, multiplicateur_vitesse=1.0):
        self.nom = "Murène"
        self.fond_nom = "murene.png"
        self.pv = self.PV_MAX
        self.multiplicateur_vitesse = multiplicateur_vitesse
        self.police = pygame.font.Font(None, 24)
        self.rect_boss = pygame.Rect(LARGEUR // 2 - 40, 72, 80, 40)

        self.pattern_actuel = None
        self.cooldown_pattern = 45
        self.invuln_timer = 0
        self._dernier_pattern = None

        # Attaque 1 : 2 à 4 salves d'ancres élec diagonales (max 4 en même temps)
        self.ancres_elec = []
        self.salves_restantes = 0
        self.delai_prochaine_salve = 0

        # Attaque 2 : électrohameçons + antenne + hameçons normaux + waves
        self.antenne = None
        self.electrohamecons = []
        self.vagues_spawn_restantes = 0
        self.delai_prochaine_vague = 0
        self.hamecons_spawn_restantes = 0
        self.delai_prochain_hamecon = 0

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
        options = ["ancres_elec", "electrohamecons"]
        if self._dernier_pattern in options:
            candidats = [p for p in options if p != self._dernier_pattern]
        else:
            candidats = options
        choix = random.choice(candidats)
        self._dernier_pattern = choix
        return choix

    def _lancer_salve_ancres_elec(self, cible_joueur=None):
        nb_ancres = min(4, random.randint(2, 4))
        direction = random.choice([-1, 1])
        for i in range(nb_ancres):
            if len(self.ancres_elec) < 4:
                self.ancres_elec.append(
                    AncreElecDiagonale(
                        direction,
                        self.multiplicateur_vitesse,
                        index_dans_salve=i,
                        cible_joueur=cible_joueur,
                    )
                )

    def _demarrer_electrohamecons(self, jeu, vit):
        self.antenne = AntenneSol(x_centre=LARGEUR // 2)
        self.electrohamecons.clear()
        nb_electros = 5
        for i in range(nb_electros):
            angle = (2 * math.pi * i) / nb_electros
            self.electrohamecons.append(Electrohamecon(angle, rayon_orbite=70 + i * 6, duree_orbite=68 + i * 8))

        self.hamecons_spawn_restantes = 3
        self.delai_prochain_hamecon = 25
        self.vagues_spawn_restantes = 2
        self.delai_prochaine_vague = 20

    def mettre_a_jour(self, jeu):
        if self.invuln_timer > 0:
            self.invuln_timer -= 1

        if self.pattern_actuel is None:
            self.cooldown_pattern -= 1
            if self.cooldown_pattern <= 0:
                choix = self.choisir_pattern()
                self.pattern_actuel = choix
                _, vit = jeu.parametres_difficulte()
                if choix == "ancres_elec":
                    self.salves_restantes = random.randint(2, 4) - 1
                    self.delai_prochaine_salve = 0
                    self._lancer_salve_ancres_elec(jeu.joueur.rect.center)
                elif choix == "electrohamecons":
                    self._demarrer_electrohamecons(jeu, vit)

        if self.pattern_actuel == "ancres_elec":
            for a in self.ancres_elec[:]:
                a.mettre_a_jour()
                if a.touche(jeu.joueur):
                    jeu.encaisser_coup()
                    if jeu.perdu:
                        return
                if a.est_finie():
                    self.ancres_elec.remove(a)

            if not self.ancres_elec:
                if self.salves_restantes > 0:
                    if self.delai_prochaine_salve <= 0:
                        self.delai_prochaine_salve = 24
                    else:
                        self.delai_prochaine_salve -= 1
                        if self.delai_prochaine_salve <= 0:
                            self.salves_restantes -= 1
                            self._lancer_salve_ancres_elec(jeu.joueur.rect.center)
                else:
                    self.pattern_actuel = None
                    self.cooldown_pattern = 80

        elif self.pattern_actuel == "electrohamecons":
            _, vit = jeu.parametres_difficulte()

            if self.hamecons_spawn_restantes > 0:
                if self.delai_prochain_hamecon > 0:
                    self.delai_prochain_hamecon -= 1
                else:
                    self.hamecons_spawn_restantes -= 1
                    jeu.hamecons.append(jeu.Hamecon(vit, echelle=jeu.etat.stats.echelle_scie, est_bombe=False))
                    self.delai_prochain_hamecon = 45

            if self.vagues_spawn_restantes > 0:
                if self.delai_prochaine_vague > 0:
                    self.delai_prochaine_vague -= 1
                else:
                    self.vagues_spawn_restantes -= 1
                    jeu.ajouter_wave_boss()
                    self.delai_prochaine_vague = 55

            if self.antenne is not None:
                self.antenne.mettre_a_jour()

            for eh in self.electrohamecons[:]:
                eh.mettre_a_jour(jeu.joueur)

                # Si l'électrohameçon rencontre l'antenne, il inflige des dégâts au boss
                if self.antenne is not None and self.antenne.touche_projectile(eh.rect, eh.mask):
                    self.electrohamecons.remove(eh)
                    if self.subir_degats(1):
                        jeu.texte(self.rect_boss.centerx, self.rect_boss.bottom + 10, "ANTENNE ! -1 PV BOSS", (110, 245, 255), grand=True)
                        jeu.tremblement.secouer(6)
                    continue

                if eh.touche_joueur(jeu.joueur):
                    self.electrohamecons.remove(eh)
                    jeu.encaisser_coup()
                    if jeu.perdu:
                        return
                    continue

                if eh.est_hors_ecran():
                    self.electrohamecons.remove(eh)

            if not self.electrohamecons and self.hamecons_spawn_restantes <= 0:
                if self.antenne is not None:
                    self.antenne.demander_rentree()
                    if self.antenne.etat == "termine":
                        self.antenne = None
                        self.pattern_actuel = None
                        self.cooldown_pattern = 90
                else:
                    self.pattern_actuel = None
                    self.cooldown_pattern = 90

    def dessiner(self, surface):
        if self.antenne is not None:
            self.antenne.dessiner(surface)
        for a in self.ancres_elec:
            a.dessiner(surface)
        for eh in self.electrohamecons:
            eh.dessiner(surface)

        barre_w = round(LARGEUR * 0.65)
        barre_h = 14
        x = (LARGEUR - barre_w) // 2
        y = 54
        cadre = pygame.Rect(x, y, barre_w, barre_h)
        pygame.draw.rect(surface, (25, 20, 35), cadre, border_radius=4)

        ratio = max(0.0, self.pv / self.PV_MAX)
        rempli = pygame.Rect(x, y, round(barre_w * ratio), barre_h)
        pygame.draw.rect(surface, (70, 175, 255), rempli, border_radius=4)
        pygame.draw.rect(surface, (230, 240, 255), cadre, 2, border_radius=4)

        label = self.police.render(f"MURÈNE  {self.pv}/{self.PV_MAX} PV", True, (190, 235, 255))
        surface.blit(label, label.get_rect(midbottom=(LARGEUR // 2, y - 2)))
