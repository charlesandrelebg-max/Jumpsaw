import random
import time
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
        if est_rapide:
            self.vitesse = vitesse * 2.0
        else:
            self.vitesse = vitesse * 0.75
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
            coul = (255, 80, 80) if self.est_rapide else (200, 235, 255)
            pygame.draw.line(
                surface,
                coul,
                (self.rect.centerx, self.rect.bottom),
                (self.rect.centerx, HAUTEUR),
                1,
            )
        surface.blit(self.image, self.rect)


class Filet:
    """Filet de pêche tombant verticalement sur une portion de l'écran."""

    DUREE_ALERTE = 40

    def __init__(self, x_centre, largeur, vitesse):
        self.largeur = largeur
        self.hauteur = 90
        self.vitesse = max(2.0, vitesse * 0.85)
        self.alerte = self.DUREE_ALERTE
        self.age = 0
        self.rect = pygame.Rect(0, 55, self.largeur, self.hauteur)
        self.rect.centerx = round(x_centre)

    @property
    def en_alerte(self):
        return self.alerte > 0

    def mettre_a_jour(self):
        self.age += 1
        if self.alerte > 0:
            self.alerte -= 1
            return
        self.rect.y += round(self.vitesse)

    def est_fini(self):
        return not self.en_alerte and self.rect.top > HAUTEUR

    def touche(self, joueur):
        if self.en_alerte:
            return False
        return self.rect.colliderect(joueur.rect)

    def dessiner(self, surface):
        if self.en_alerte:
            if (self.age // 5) % 2 == 0:
                zone = pygame.Rect(self.rect.left, 55, self.rect.width, HAUTEUR - 55)
                pygame.draw.rect(surface, (235, 210, 120), zone, 2)
            return

        pygame.draw.rect(surface, (215, 195, 130), self.rect, 3, border_radius=6)
        pas_grille = 18
        for x in range(self.rect.left + pas_grille, self.rect.right, pas_grille):
            pygame.draw.line(surface, (215, 195, 130), (x, self.rect.top), (x, self.rect.bottom), 1)
        for y in range(self.rect.top + pas_grille, self.rect.bottom, pas_grille):
            pygame.draw.line(surface, (215, 195, 130), (self.rect.left, y), (self.rect.right, y), 1)


class Ancre:
    """Ancre rare occupant ~68 % de la hauteur de l'écran qui tombe au centre."""

    DUREE_ALERTE = 55
    VITESSE_CHUTE = 14.0

    def __init__(self):
        brut = charger("ancre.png")
        hauteur_cible = round(HAUTEUR * 0.68)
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
    DELAI_MIN_BOMBE = 15.0  # Max 1 bombe toutes les 15 secondes

    def __init__(self, multiplicateur_vitesse=1.0):
        self.pv = self.PV_MAX
        self.multiplicateur_vitesse = multiplicateur_vitesse
        self.police = pygame.font.Font(None, 24)
        self.harpons = []
        self.filets = []
        self.ancre = None
        self.cooldown_pattern = 50
        self.pattern_actuel = None
        self.compteur_patterns = 0
        self.invuln_timer = 0

        # Répétition de l'attaque harpons (2 à 4 fois) avant les deux autres attaques
        self.repetitions_harpons_restantes = random.randint(2, 4)
        self.prochain_autre_attaque = random.choice(["hamecons", "filet"])
        self.dernier_temps_bombe = 0.0

    @property
    def est_vaincu(self):
        return self.pv <= 0

    def subir_degats(self, degats=1):
        if self.invuln_timer > 0 or self.est_vaincu:
            return False
        self.pv = max(0, self.pv - degats)
        self.invuln_timer = 15
        return True

    def _peut_lancer_bombe(self):
        maintenant = time.monotonic()
        if maintenant - self.dernier_temps_bombe < self.DELAI_MIN_BOMBE:
            return False
        # Bombe un poil plus rare même lorsque le délai de 15s est passé
        if random.random() < 0.25:
            self.dernier_temps_bombe = maintenant
            return True
        return False

    def choisir_pattern(self):
        self.compteur_patterns += 1

        # Ancre 4x plus rare qu'auparavant (0.05 au lieu de 0.20)
        if self.compteur_patterns >= 2 and random.random() < 0.05:
            return "ancre"

        if self.repetitions_harpons_restantes > 0:
            self.repetitions_harpons_restantes -= 1
            return "harpons"

        # Après 2 à 4 attaques de harpons, on passe aux deux autres attaques (hameçons et filet)
        choix = self.prochain_autre_attaque
        self.prochain_autre_attaque = "filet" if choix == "hamecons" else "hamecons"
        if self.prochain_autre_attaque == "hamecons":
            self.repetitions_harpons_restantes = random.randint(2, 4)
        return choix

    def lancer_harpons(self):
        self.harpons.clear()
        vitesse_base = 4.2 * self.multiplicateur_vitesse
        largeur_harpon = charger("harpon.png", 1.5).get_width()

        # Un peu plus d'écart entre chaque harpon pour faciliter l'esquive
        pas = max(largeur_harpon + 16, 40)
        positions_x = list(range(pas // 2, LARGEUR, pas))
        if not positions_x:
            return

        nb_rapides = min(len(positions_x), random.randint(2, 4))
        indices_rapides = set(random.sample(range(len(positions_x)), k=nb_rapides))

        # Harpons lents uniquement là où les harpons rapides ne tombent pas
        indices_disponibles_lents = [i for i in range(len(positions_x)) if i not in indices_rapides]
        nb_lents = min(len(indices_disponibles_lents), max(1, len(indices_disponibles_lents) - 1))
        indices_lents = set(random.sample(indices_disponibles_lents, k=nb_lents))

        for idx, x in enumerate(positions_x):
            if idx in indices_rapides:
                self.harpons.append(Harpon(x, vitesse_base, est_rapide=True, delai_chute=32))
            elif idx in indices_lents:
                self.harpons.append(Harpon(x, vitesse_base, est_rapide=False, delai_chute=58))

    def lancer_filet(self, jeu, vit):
        spawn_filet = getattr(jeu, "spawn_filet", None)
        if callable(spawn_filet):
            spawn_filet(vit)
            return

        largeur_filet = max(110, round(LARGEUR * 0.26))
        x_centre = random.randint(largeur_filet // 2 + 20, max(largeur_filet // 2 + 21, LARGEUR - largeur_filet // 2 - 20))
        self.filets.append(Filet(x_centre, largeur_filet, vit))

    def mettre_a_jour(self, jeu):
        if self.invuln_timer > 0:
            self.invuln_timer -= 1

        if self.pattern_actuel is None:
            self.cooldown_pattern -= 1
            if self.cooldown_pattern <= 0:
                choix = self.choisir_pattern()
                self.pattern_actuel = choix
                _, vit = jeu.parametres_difficulte()

                if choix == "hamecons":
                    bombe_deja_placee = False
                    for _ in range(3):
                        autoriser_bombe = (not bombe_deja_placee) and self._peut_lancer_bombe()
                        if autoriser_bombe:
                            bombe_deja_placee = True
                        jeu.spawn_hamecon(vit, autoriser_bombe=autoriser_bombe)
                    self.pattern_actuel = None
                    self.cooldown_pattern = 135
                elif choix == "filet":
                    self.lancer_filet(jeu, vit)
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

        elif self.pattern_actuel == "filet":
            for f in self.filets[:]:
                f.mettre_a_jour()
                if f.touche(jeu.joueur):
                    jeu.mourir()
                    return
                if f.est_fini():
                    self.filets.remove(f)
            if not self.filets:
                self.pattern_actuel = None
                self.cooldown_pattern = 110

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
        for f in self.filets:
            f.dessiner(surface)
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

