"""Police pixel-art dessinée en code (aucun fichier de police à installer).

Chaque lettre est une petite grille de 5 pixels de large sur 7 de haut, agrandie
d'un nombre ENTIER de fois (échelle 2 = chaque pixel devient un carré 2x2) : les
pixels restent parfaitement nets.

Utilisation, comme pygame.font.Font :
    police = get_police(2)
    image = police.render("Score 12", True, (255, 255, 255))
    largeur, hauteur = police.size("Score 12")
"""
import pygame

# Dans la grille (11 lignes) : les capitales occupent les lignes 2 à 8, les accents
# des capitales les lignes 0-1, les queues des lettres comme g, p, y les lignes 9-10.
HAUTEUR_GRILLE = 11


def G(haut, *lignes):
    """Un caractère : numéro de la première ligne occupée, puis ses lignes ('#' = pixel)."""
    return haut, lignes


GLYPHES = {
    ' ': G(2, ".."),
    # ---------------------------- capitales ----------------------------
    'A': G(2, ".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    'B': G(2, "####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    'C': G(2, ".###.", "#...#", "#....", "#....", "#....", "#...#", ".###."),
    'D': G(2, "####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    'E': G(2, "#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    'F': G(2, "#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    'G': G(2, ".###.", "#...#", "#....", "#.###", "#...#", "#...#", ".###."),
    'H': G(2, "#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    'I': G(2, "###", ".#.", ".#.", ".#.", ".#.", ".#.", "###"),
    'J': G(2, "..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    'K': G(2, "#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    'L': G(2, "#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    'M': G(2, "#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    'N': G(2, "#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"),
    'O': G(2, ".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    'P': G(2, "####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    'Q': G(2, ".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    'R': G(2, "####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    'S': G(2, ".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    'T': G(2, "#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    'U': G(2, "#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    'V': G(2, "#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    'W': G(2, "#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    'X': G(2, "#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"),
    'Y': G(2, "#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    'Z': G(2, "#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    'Ç': G(2, ".###.", "#...#", "#....", "#....", "#....", "#...#", ".###.", "..#..", ".##.."),
    # ------------------------------ chiffres ------------------------------
    '0': G(2, ".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."),
    '1': G(2, "..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    '2': G(2, ".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    '3': G(2, ".###.", "#...#", "....#", "..##.", "....#", "#...#", ".###."),
    '4': G(2, "...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    '5': G(2, "#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    '6': G(2, ".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    '7': G(2, "#####", "....#", "...#.", "..#..", ".#...", ".#...", ".#..."),
    '8': G(2, ".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    '9': G(2, ".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    # ------------------- minuscules sans hampe (5 lignes) -------------------
    'a': G(4, ".###.", "....#", ".####", "#...#", ".####"),
    'c': G(4, ".###.", "#...#", "#....", "#...#", ".###."),
    'e': G(4, ".###.", "#...#", "#####", "#....", ".###."),
    'm': G(4, "##.#.", "#.#.#", "#.#.#", "#.#.#", "#...#"),
    'n': G(4, "####.", "#...#", "#...#", "#...#", "#...#"),
    'o': G(4, ".###.", "#...#", "#...#", "#...#", ".###."),
    'r': G(4, "#.##.", "##..#", "#....", "#....", "#...."),
    's': G(4, ".####", "#....", ".###.", "....#", "####."),
    'u': G(4, "#...#", "#...#", "#...#", "#..##", ".##.#"),
    'v': G(4, "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    'w': G(4, "#...#", "#...#", "#.#.#", "#.#.#", ".#.#."),
    'x': G(4, "#...#", ".#.#.", "..#..", ".#.#.", "#...#"),
    'z': G(4, "#####", "...#.", "..#..", ".#...", "#####"),
    'ı': G(4, "##.", ".#.", ".#.", ".#.", "###"),   # i sans point (sert aux î, ï)
    'ç': G(4, ".###.", "#...#", "#....", "#...#", ".###.", "..#..", ".##.."),
    # ---------------------- minuscules avec hampe (7 lignes) ----------------------
    'b': G(2, "#....", "#....", "####.", "#...#", "#...#", "#...#", "####."),
    'd': G(2, "....#", "....#", ".####", "#...#", "#...#", "#...#", ".####"),
    'f': G(2, "..##", ".#..", ".#..", "###.", ".#..", ".#..", ".#.."),
    'h': G(2, "#....", "#....", "####.", "#...#", "#...#", "#...#", "#...#"),
    'i': G(2, ".#.", "...", "##.", ".#.", ".#.", ".#.", "###"),
    'k': G(2, "#....", "#....", "#..#.", "#.#..", "##...", "#.#..", "#..#."),
    'l': G(2, "##.", ".#.", ".#.", ".#.", ".#.", ".#.", "###"),
    't': G(3, ".#..", "###.", ".#..", ".#..", ".#.#", "..##"),
    # --------------------- minuscules avec queue (g, j, p, q, y) ---------------------
    'g': G(4, ".####", "#...#", "#...#", "#...#", ".####", "....#", ".###."),
    'j': G(2, "..#.", "....", "..#.", "..#.", "..#.", "..#.", "..#.", "..#.", ".##."),
    'p': G(4, "####.", "#...#", "#...#", "#...#", "####.", "#....", "#...."),
    'q': G(4, ".####", "#...#", "#...#", "#...#", ".####", "....#", "....#"),
    'y': G(4, "#...#", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    # ---------------------------- ponctuation ----------------------------
    '!': G(2, "#", "#", "#", "#", "#", ".", "#"),
    '?': G(2, ".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    '.': G(2, ".", ".", ".", ".", ".", ".", "#"),
    ',': G(2, ".", ".", ".", ".", ".", ".", "#", "#"),
    ':': G(2, ".", ".", "#", ".", ".", "#", "."),
    ';': G(2, ".", ".", "#", ".", ".", ".", "#", "#"),
    '-': G(2, "...", "...", "...", "###", "...", "...", "..."),
    '+': G(2, ".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."),
    '=': G(2, ".....", ".....", "#####", ".....", "#####", ".....", "....."),
    '/': G(2, "....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."),
    '$': G(2, "..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."),
    '|': G(2, "#", "#", "#", "#", "#", "#", "#", "#", "#"),
    '(': G(2, "..#", ".#.", "#..", "#..", "#..", ".#.", "..#"),
    ')': G(2, "#..", ".#.", "..#", "..#", "..#", ".#.", "#.."),
    "'": G(2, "#", "#", ".", ".", ".", ".", "."),
    '"': G(2, "#.#", "#.#", "...", "...", "...", "...", "..."),
    '%': G(2, "##..#", "##..#", "...#.", "..#..", ".#...", "#..##", "#..##"),
    '*': G(2, ".....", "#.#.#", ".###.", "#####", ".###.", "#.#.#", "....."),
}

# Accents : 2 lignes dessinées juste au-dessus de la lettre (3 pixels de large)
ACCENTS = {
    'aigu': ("..#", ".#."),
    'grave': ("#..", ".#."),
    'circ': (".#.", "#.#"),
    'trema': ("#.#", "..."),
}

# caractère accentué : (lettre de base, accent)
COMPOSES = {
    'é': ('e', 'aigu'), 'è': ('e', 'grave'), 'ê': ('e', 'circ'), 'ë': ('e', 'trema'),
    'à': ('a', 'grave'), 'â': ('a', 'circ'),
    'ù': ('u', 'grave'), 'û': ('u', 'circ'), 'ü': ('u', 'trema'),
    'ô': ('o', 'circ'), 'ö': ('o', 'trema'),
    'î': ('ı', 'circ'), 'ï': ('ı', 'trema'),
    'É': ('E', 'aigu'), 'È': ('E', 'grave'), 'Ê': ('E', 'circ'),
    'À': ('A', 'grave'), 'Â': ('A', 'circ'), 'Ù': ('U', 'grave'),
    'Ô': ('O', 'circ'), 'Î': ('I', 'circ'),
}

SYNONYMES = {'’': "'", '‘': "'", '“': '"', '”': '"', '«': '"', '»': '"', '\u00a0': ' '}


def pixels_du_caractere(c):
    """Renvoie (largeur, liste des pixels (x, y) allumés) d'un caractère."""
    c = SYNONYMES.get(c, c)
    if c in COMPOSES:
        base, accent = COMPOSES[c]
        haut, lignes = GLYPHES[base]
        largeur = max(len(ligne) for ligne in lignes)
        pixels = [(x, haut + y) for y, ligne in enumerate(lignes)
                  for x, ch in enumerate(ligne) if ch == '#']
        decalage = (largeur - 3) // 2
        for y, ligne in enumerate(ACCENTS[accent]):
            for x, ch in enumerate(ligne):
                if ch == '#':
                    pixels.append((x + decalage, haut - 2 + y))
        return largeur, pixels
    if c not in GLYPHES:
        c = '?'
    haut, lignes = GLYPHES[c]
    largeur = max(len(ligne) for ligne in lignes)
    pixels = [(x, haut + y) for y, ligne in enumerate(lignes)
              for x, ch in enumerate(ligne) if ch == '#']
    return largeur, pixels


class PolicePixel:
    def __init__(self, echelle=2):
        self.echelle = echelle
        self.cache = {}  # (caractère, couleur) -> image : on ne redessine pas à chaque image

    def get_height(self):
        return HAUTEUR_GRILLE * self.echelle

    get_linesize = get_height

    def size(self, texte):
        largeur = sum(pixels_du_caractere(c)[0] + 1 for c in texte) - 1
        return max(0, largeur) * self.echelle, HAUTEUR_GRILLE * self.echelle

    def _image_du_caractere(self, c, couleur):
        cle = (c, tuple(couleur))
        if cle not in self.cache:
            largeur, pixels = pixels_du_caractere(c)
            e = self.echelle
            image = pygame.Surface((largeur * e, HAUTEUR_GRILLE * e), pygame.SRCALPHA)
            for x, y in pixels:
                image.fill(couleur, (x * e, y * e, e, e))
            self.cache[cle] = image
        return self.cache[cle]

    def render(self, texte, antialias, couleur):
        """Même appel que pygame.font.Font.render (antialias est ignoré)."""
        largeur, hauteur = self.size(texte)
        surface = pygame.Surface((max(1, largeur), hauteur), pygame.SRCALPHA)
        x = 0
        for c in texte:
            image = self._image_du_caractere(c, couleur)
            surface.blit(image, (x, 0))
            x += image.get_width() + self.echelle  # 1 pixel de vide entre les lettres
        return surface


_polices = {}


def get_police(echelle=2):
    """Une seule police par échelle (le cache des lettres est ainsi partagé)."""
    if echelle not in _polices:
        _polices[echelle] = PolicePixel(echelle)
    return _polices[echelle]


def texte_ajuste(texte, couleur, largeur_max, echelle_max=2):
    """Dessine le texte avec la plus grande échelle (<= echelle_max) qui tient dans largeur_max."""
    for echelle in range(echelle_max, 0, -1):
        police = get_police(echelle)
        if police.size(texte)[0] <= largeur_max or echelle == 1:
            return police.render(texte, True, couleur)
