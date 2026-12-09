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


class Ancre:
    """Ancre qui tombe à une position horizontale aléatoire."""

    DUREE_ALERTE = 55
    VITESSE_CHUTE = 14.0

    def __init__(self):
        brut = charger("ancre.png")
        hauteur_cible = round(HAUTEUR * 0.1)
        w, h = brut.get_size()
        echelle = hauteur_cible / max(1, h)
        largeur_cible = max(1, round(w * echelle))
        self.image = pygame.transform.smoothscale(brut, (largeur_cible, hauteur_cible))
        self.mask = pygame.mask.from_surface(self.image)

        self.alerte = self.DUREE_ALERTE
        self.age = 0
        demi_largeur = self.image.get_width() // 2
        if demi_largeur < LARGEUR // 2:
            x_centre = random.randint(demi_largeur, LARGEUR - demi_largeur)
        else:
            x_centre = LARGEUR // 2
        self.rect = self.image.get_rect(midbottom=(x_centre, 40))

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
    """Boss 'Le Pêcheur' : un seul panel d'attaque actif à la fois."""

    PV_MAX = 10
    DELAI_MIN_BOMBE = 12.0

    def __init__(self, multiplicateur_vitesse=1.0):
        self.nom = "Le Pêcheur"
        self.fond_nom = "pecheur_3.png"
        self.pv = self.PV_MAX
        self.multiplicateur_vitesse = multiplicateur_vitesse
        self.police = pygame.font.Font(None, 24)

        self.harpons = []
        self.salves_harpons_restantes = 0
        self.delai_prochaine_salve = 0

        self.sequence_hamecons_active = False
        self.hamecons_restants_sequence = 0
        self.bombes_restantes_sequence = 0
        self.delai_prochain_hamecon = 0
        self.ancre_sequence = None

        self.ancre = None
        self.cooldown_pattern = 50
        self.pattern_actuel = None
        self.invuln_timer = 0
        self.dernier_temps_bombe = 0.0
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

    def _peut_lancer_bombe(self):
        maintenant = time.monotonic()
        if maintenant - self.dernier_temps_bombe < self.DELAI_MIN_BOMBE:
            return False
        self.dernier_temps_bombe = maintenant
        return True

    def choisir_pattern(self):
        # Un seul panel d'attaque à la fois : harpons, sequence_hamecons ou ancre
        options = ["harpons", "sequence_hamecons", "ancre"]
        if self._dernier_pattern in options and len(options) > 1:
            candidats = [p for p in options if p != self._dernier_pattern]
        else:
            candidats = options
        choix = random.choice(candidats)
        self._dernier_pattern = choix
        return choix

    def _spawn_salve_harpons(self):
        """Salve contenant au minimum 4 harpons de chaque couleur (normal et flash)."""
        self.harpons.clear()
        vitesse_base = 4.2 * self.multiplicateur_vitesse
        largeur_harpon = charger("harpon.png", 1.5).get_width()
        pas = max(largeur_harpon + 48, 75)
        positions_x = list(range(pas // 2, LARGEUR, pas))
        if not positions_x:
            return

        min_par_couleur = 4
        total_min = min_par_couleur * 2
        if len(positions_x) < total_min:
            positions_x = [
                round((i + 0.5) * LARGEUR / total_min) for i in range(total_min)
            ]

        nb_normaux = random.randint(min_par_couleur, max(min_par_couleur, len(positions_x) - min_par_couleur))
        nb_flash = random.randint(min_par_couleur, max(min_par_couleur, len(positions_x) - nb_normaux))
        choisis = random.sample(positions_x, k=min(len(positions_x), nb_normaux + nb_flash))
        random.shuffle(choisis)

        xs_normaux = choisis[:nb_normaux]
        xs_flash = choisis[nb_normaux:nb_normaux + nb_flash]

        for x in xs_normaux:
            self.harpons.append(Harpon(x, vitesse_base, est_rapide=False, delai_chute=52))
        for x in xs_flash:
            self.harpons.append(Harpon(x, vitesse_base, est_rapide=True, delai_chute=30))

    def _demarrer_sequence_hamecons(self, jeu, vit):
        """Séquence d'hameçons avec 2 à 3 bombes max, et possibilité de filet horizontal + ancre durant cette partie."""
        self.sequence_hamecons_active = True
        self.bombes_restantes_sequence = random.randint(2, 3)
        self.hamecons_restants_sequence = random.randint(5, 8)
        self.delai_prochain_hamecon = 0
        self.ancre_sequence = Ancre()

        # Déclenche un filet horizontal (et non vertical) durant cette partie si disponible
        if jeu.filet is None and hasattr(jeu, "Filet"):
            mult_ennemis = jeu.multiplicateur_vitesse_ennemis * jeu.etat.stats.mult_vitesse_ennemis
            jeu.filet = jeu.Filet(jeu.direction_filet, mult_ennemis)
            jeu.direction_filet = -jeu.direction_filet

        # Spawn immédiat du premier hameçon
        self._spawn_element_sequence(jeu, vit)

    def _spawn_element_sequence(self, jeu, vit):
        if self.hamecons_restants_sequence <= 0:
            return
        self.hamecons_restants_sequence -= 1
        forcer_bombe = False
        if self.bombes_restantes_sequence > 0 and self._peut_lancer_bombe():
            forcer_bombe = True
            self.bombes_restantes_sequence -= 1
        elif self.hamecons_restants_sequence < self.bombes_restantes_sequence:
            forcer_bombe = True
            self.bombes_restantes_sequence -= 1

        if forcer_bombe:
            echelle = jeu.etat.stats.echelle_scie
            jeu.hamecons.append(jeu.Hamecon(vit, echelle=echelle, est_bombe=True))
        else:
            jeu.spawn_hamecon(vit, autoriser_bombe=False)

    def mettre_a_jour(self, jeu):
        if self.invuln_timer > 0:
            self.invuln_timer -= 1

        if self.pattern_actuel is None:
            self.cooldown_pattern -= 1
            if self.cooldown_pattern <= 0:
                choix = self.choisir_pattern()
                self.pattern_actuel = choix
                _, vit = jeu.parametres_difficulte()

                if choix == "harpons":
                    self.salves_harpons_restantes = random.randint(1, 5) - 1
                    self.delai_prochaine_salve = 0
                    self._spawn_salve_harpons()
                elif choix == "sequence_hamecons":
                    self._demarrer_sequence_hamecons(jeu, vit)
                elif choix == "ancre":
                    self.ancre = Ancre()

        if self.pattern_actuel == "harpons":
            for h in self.harpons[:]:
                h.mettre_a_jour()
                if h.touche(jeu.joueur):
                    jeu.encaisser_coup()
                    if jeu.perdu:
                        return
                if h.est_sorti():
                    self.harpons.remove(h)

            if not self.harpons:
                if self.salves_harpons_restantes > 0:
                    if self.delai_prochaine_salve <= 0:
                        self.delai_prochaine_salve = 28
                    else:
                        self.delai_prochaine_salve -= 1
                        if self.delai_prochaine_salve <= 0:
                            self.salves_harpons_restantes -= 1
                            self._spawn_salve_harpons()
                else:
                    self.pattern_actuel = None
                    self.cooldown_pattern = 85

        elif self.pattern_actuel == "sequence_hamecons":
            _, vit = jeu.parametres_difficulte()
            if self.hamecons_restants_sequence > 0:
                if self.delai_prochain_hamecon > 0:
                    self.delai_prochain_hamecon -= 1
                else:
                    self._spawn_element_sequence(jeu, vit)
                    self.delai_prochain_hamecon = 24

            if self.ancre_sequence is not None:
                self.ancre_sequence.mettre_a_jour()
                if self.ancre_sequence.touche(jeu.joueur):
                    jeu.encaisser_coup()
                    if jeu.perdu:
                        return
                if self.ancre_sequence.est_finie():
                    self.ancre_sequence = None

            if self.hamecons_restants_sequence <= 0 and self.ancre_sequence is None:
                self.sequence_hamecons_active = False
                self.pattern_actuel = None
                self.cooldown_pattern = 95

        elif self.pattern_actuel == "ancre" and self.ancre is not None:
            self.ancre.mettre_a_jour()
            if self.ancre.touche(jeu.joueur):
                jeu.encaisser_coup()
                if jeu.perdu:
                    return
            if self.ancre.est_finie():
                self.ancre = None
                self.pattern_actuel = None
                self.cooldown_pattern = 90

    def dessiner(self, surface):
        for h in self.harpons:
            h.dessiner(surface)
        if self.ancre is not None:
            self.ancre.dessiner(surface)
        if self.ancre_sequence is not None:
            self.ancre_sequence.dessiner(surface)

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
