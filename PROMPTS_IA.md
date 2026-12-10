# Utilisation de l'IA dans Jumpsaw

Jumpsaw est un jeu de plateforme en Python / pygame, développé comme projet d'apprentissage.
Ce document explique **comment j'ai utilisé une IA (Claude, d'Anthropic)**, ce que j'ai demandé,
ce que j'ai appris, et les règles que je me fixe pour l'utiliser de façon responsable.

> **Lecture honnête de ce fichier :**
> - La colonne **« Prompt utilisé »** reprend mes vraies demandes (seules les fautes de frappe sont corrigées).
> - Les **« Versions améliorées »** sont des modèles écrits après coup, pour la suite du projet.
>   Je ne les ai **pas** utilisées telles quelles.
> - Les passages marqués **[à compléter]** sont à remplir par moi : l'IA ne peut pas savoir ce que j'ai vraiment fait.

---

## 1. Déclaration d'usage

| Question | Réponse |
|---|---|
| Outil utilisé | Claude (Anthropic), via l'interface de chat |
| Pour quoi faire | Écrire et expliquer du code pygame, corriger des bugs, proposer des idées de gameplay, aider avec Git/Linux |
| Ce que j'ai décidé moi-même | Toute la direction du gameplay : règles du jeu, combo, façon de franchir un hameçon, difficulté, ressenti du saut et des déplacements |
| Qui a réalisé les sprites | Arthr (ni moi, ni l'IA) |
| Ce que j'ai relu et adapté | Tout le code produit avec l'aide de l'IA a été relu, et certaines parties ont été adaptées par moi |
| Ce qui a été testé | Tout a été testé en jouant |

### Fichiers écrits avec l'aide de l'IA

| Fichier | Rôle | Part de l'IA | Adapté / relu par moi |
|---|---|---|---|
| `jeu.py` | Joueur, hameçons, pièces, combo, effets | Écriture assistée | Relu en entier, certaines parties adaptées |
| `combo.py` | Système de combo et barre | Écriture assistée | Relu en entier, certaines parties adaptées |
| `effets.py` | Particules, textes flottants, tremblement | Écriture assistée | Relu en entier, certaines parties adaptées |
| `transition.py` | Fondus entre les écrans | Écriture assistée | Relu en entier, certaines parties adaptées |
| `police_pixel.py` | Police pixel-art dessinée en code | Écriture assistée | Relu en entier, certaines parties adaptées |
| `menu_V3.py`, `arene_V2.py`, `main.py` | Écrans et boucle principale | Modifications assistées | Relu en entier, certaines parties adaptées |
| `sprites.py`, `fond.py`, `etat.py` | Chargement d'images, fond, état partagé | Écriture assistée | Relu en entier, certaines parties adaptées |

### Crédits

- **Direction du gameplay, décisions de conception, tests :** moi
- **Sprites :** Arthr
- **Code :** moi, avec l'aide de Claude (Anthropic), relu et adapté par moi

---

## 2. Ma charte d'utilisation de l'IA

1. **Comprendre avant d'intégrer.** Si je ne sais pas expliquer une ligne, je la fais expliquer ou je la supprime.
2. **Tester toujours.** Un code qui « a l'air bon » n'est pas un code qui marche : je lance le jeu et je teste le cas limite.
3. **Faire un commit avant chaque grosse modification** pour pouvoir revenir en arrière.
4. **Relire le diff** (`git diff`) avant de valider.
5. **Ne jamais envoyer de secrets** : mots de passe, clés API, clé SSH privée, données personnelles.
6. **Citer l'aide reçue.** Je l'écris dans ce fichier et je peux l'indiquer dans les commits :
   ```
   Assisted-by: Claude (Anthropic)
   ```
7. **Vérifier ce qui doit l'être ailleurs** : la documentation officielle de pygame (<https://www.pygame.org/docs/>)
   et celle de Python pour tout ce qui est important.
8. **Respecter les droits d'auteur** des images, sons et polices (voir la section 6).
9. **L'IA peut se tromper.** Elle peut inventer une fonction qui n'existe pas, oublier un cas, ou casser autre chose.
   Je garde la responsabilité de ce que je publie.

---

## 3. Erreurs réelles et leçons

Les problèmes rencontrés pendant le projet montrent pourquoi relire et tester est indispensable.

| Problème | Cause | Leçon |
|---|---|---|
| `ModuleNotFoundError: menu_V3` | Le fichier s'appelait `menu_v3.py` : sous Linux, majuscules et minuscules comptent | Vérifier la casse des noms ; ne pas supposer que ce qui marche sous Windows marche sous Linux |
| `pip install` refusé (`externally-managed-environment`) | Protection du Python du système (PEP 668) | Utiliser `apt` ou un environnement virtuel ; éviter `--break-system-packages` |
| Fond vidéo qui ne marchait pas | Dépendance (OpenCV) non installée / non nécessaire | Choisir la solution la plus simple (une image) plutôt qu'une dépendance lourde |
| Jeu qui plante après un conflit Git (`NameError`) | « Accept current changes » a supprimé des lignes de l'autre version | Lire chaque bloc de conflit ; lancer `pyflakes3 *.py` après une fusion |
| `Fond introuvable : assets/pecheur 3.png` | Nom de fichier différent du nom écrit dans le code | Vérifier les noms avec `ls` ; éviter les espaces dans les noms |

---

## 4. Journal des prompts

Pour chaque étape : ce que j'ai vraiment demandé, une version améliorée (modèle pour la suite),
et ce que je dois comprendre ou vérifier.

### 4.1 Sprites et hitbox

**Prompt utilisé**
> Fais en sorte que les éléments soient ces sprites et aient une hitbox correspondante *(images jointes)*

**Version améliorée**
```
Contexte : jeu pygame, classes Joueur, Scie et Caisse dans jeu.py (code joint). J'ai 11 sprites de 32x32 px (joints).
Objectif : remplacer les formes dessinées par ces sprites, avec une collision qui suit la forme visible.
D'abord, explique la différence entre une hitbox rectangulaire et un masque (pygame.mask) et quand choisir l'un ou l'autre.
Ensuite, ne donne que les parties de code à modifier, avec un commentaire sur chaque changement,
et dis-moi comment afficher les hitboxes pour vérifier le résultat.
```

**À comprendre / vérifier**
- Ce qu'est un masque de collision et pourquoi il est plus précis qu'un rectangle.
- Afficher temporairement les hitboxes et tester les bords du sprite.

### 4.2 Où est défini quoi ?

**Prompt utilisé**
> Où est le code de l'arène pour déterminer la taille de la fenêtre et des murs ?

**Version améliorée**
```
Dans mes fichiers (constantes.py, main.py, arene.py), montre-moi où sont définies la taille de la fenêtre et les limites de l'arène.
Explique le chemin des valeurs d'un fichier à l'autre (qui définit, qui importe, qui utilise) et ce que je dois changer
si je veux une arène plus petite que la fenêtre. Cite les noms de variables et de fonctions exacts.
```

**À comprendre / vérifier**
- Suivre moi-même les `import` pour retrouver l'origine d'une valeur.
- Changer `LARGEUR` et `HAUTEUR` et vérifier ce qui s'adapte.

### 4.3 Interface qui s'adapte à la fenêtre

**Prompt utilisé**
> Fais en sorte que les boutons s'accordent avec la taille de la fenêtre

**Version améliorée**
```
Mes boutons du menu ont des positions et tailles écrites en pixels. Je veux qu'ils se calculent à partir de LARGEUR et HAUTEUR.
Propose des proportions (en % de la fenêtre) et explique chaque formule. Évite les « nombres magiques » non expliqués.
Dis-moi comment tester avec deux tailles de fenêtre différentes (800x600 et 414x736).
```

**À comprendre / vérifier**
- Remplacer les constantes de taille par des pourcentages et vérifier que rien ne chevauche.

### 4.4 Organisation des fichiers

**Prompt utilisé**
> Fais en sorte que les sprites soient chargés alors qu'ils sont dans un dossier assets dans le même dossier que le fichier py

**Version améliorée**
```
Mes images sont dans un dossier "assets" à côté de mes fichiers .py. Explique comment construire un chemin fiable à partir de __file__,
pourquoi un chemin relatif simple peut casser selon le dossier de lancement, et ce que je dois changer dans mon chargeur d'images.
Ajoute un message d'erreur clair (nom du fichier et dossier cherché) si une image manque.
```

**À comprendre / vérifier**
- Lancer le jeu depuis un autre dossier pour voir si les images se chargent encore.

### 4.5 Mouvements des obstacles, saut, arrière-plan

**Prompt utilisé**
> Maintenant je veux que les hameçons tournent sur eux-mêmes en gardant leur cap, que les hameçons rebondissent sur le sol,
> que le joueur puisse sauter beaucoup plus haut, genre au milieu de la fenêtre, et que l'arrière-plan soit "background.mp4" dans les assets

**Version améliorée** (une demande par prompt)
```
1) Mes hameçons doivent tourner sur eux-mêmes sans changer de trajectoire. Explique pourquoi on tourne l'image de départ
   à chaque image et jamais l'image déjà tournée, et comment garder une hitbox cohérente pendant la rotation.
2) Quand un hameçon touche le sol, il doit rebondir. Quelle règle de disparition proposes-tu pour éviter qu'ils s'accumulent ?
3) Je veux que le saut atteigne la moitié de la fenêtre. Donne la formule (gravité, vitesse initiale), puis un petit script
   qui simule le saut sans pygame pour vérifier la hauteur obtenue.
4) Pour un fond vidéo : quelles solutions existent avec pygame, avec leurs dépendances et leurs inconvénients ?
   Dis-moi laquelle est la plus simple pour un projet d'apprentissage.
```

**À comprendre / vérifier**
- Pourquoi tourner une image déjà tournée la déforme.
- La hauteur de saut mesurée par le script correspond-elle à ce que je vois en jeu ?

### 4.6 Règles de gameplay : double saut et explosion des hameçons

**Prompt utilisé**
> Divise le saut en deux sauts possibles du coup, améliore le changement de vitesse en l'air, genre rends-le un peu plus rapide,
> et fais en sorte que lorsqu'on passe au-dessus d'un hameçon et qu'on retouche le sol il explose et disparaît et rajoute 1 au score,
> et s'il y en a plusieurs en un saut

**Version améliorée**
```
Règles voulues :
- Double saut : deux sauts possibles avant de retoucher le sol, chacun montant de la moitié de la hauteur totale actuelle.
- Vitesse horizontale légèrement plus élevée en l'air qu'au sol.
- Un hameçon que je survole puis que je dépasse explose quand je retouche le sol : +1 au score par hameçon, même s'il y en a plusieurs dans le même saut.
Pour chaque règle : écris-la d'abord en une phrase précise, liste les cas limites (3e saut, hameçon qui sort de l'écran, atterrissage au même endroit),
puis propose le code et les tests manuels correspondants.
```

**À comprendre / vérifier**
- Tester le cas « je saute sur place » et le cas « je passe de l'autre côté ».
- Vérifier le compteur de sauts restants à chaque atterrissage.

### 4.7 Corriger une règle trop facile

**Prompt utilisé**
> Le background ne marche pas et aussi au fait je veux que l'hameçon ne s'explose que juste si tu es passé de l'autre côté, tu vois, sinon trop facile.

**Version améliorée**
```
Problème 1 : mon fond vidéo ne s'affiche pas. Aide-moi à diagnostiquer avant de corriger : quelles vérifications faire (dépendance installée ?
nom et casse du fichier ? chemin ?), avec les commandes pour chacune. Fais afficher la cause dans la console.
Problème 2 : aujourd'hui un hameçon explose dès que je saute au-dessus de lui. Je veux qu'il explose seulement si je l'ai franchi
(départ d'un côté, arrivée de l'autre). Définis précisément « franchir » (position relative, hauteur) et donne 4 scénarios de test
avec le résultat attendu pour chacun.
```

**À comprendre / vérifier**
- Rejouer les 4 scénarios à la main.

### 4.8 Boutons en images, animation, monnaie

**Prompt utilisé**
> Je veux que tu remplaces les boutons et ajoute une animation de mi-course et remplace les pièces par coin.png, et elles ajoutent de l'argent et pas du score

**Version améliorée**
```
1) Remplacer les boutons dessinés par mes images (menu_ng, menu_continue, menu_shop, menu_exit) : comment les redimensionner sans les déformer ?
2) J'ai des sprites "course" et "mi-course" : explique comment alterner les images avec un compteur et comment régler la vitesse d'animation.
3) Les pièces donnent de l'argent, pas du score. Où ranger l'argent pour que menu, jeu et arène partagent la même valeur ?
   Compare un objet partagé et des valeurs copiées, avec un exemple de bug possible.
```

**À comprendre / vérifier**
- Que se passe-t-il si deux écrans ont chacun leur propre copie de la variable `money` ?

### 4.9 Titre animé

**Prompt utilisé**
> Ajoute titre 128x64, fais le bob et tilt un peu au-dessus du menu

**Version améliorée**
```
Je veux afficher mon titre (128x64) au-dessus du menu, avec un léger mouvement vertical et une légère inclinaison.
Explique comment on obtient ces mouvements avec une fonction sinus (amplitude, période) et pourquoi mettre deux périodes différentes.
Donne les constantes à régler en haut du fichier et comment garder des pixels nets à l'agrandissement.
```

**À comprendre / vérifier**
- Changer amplitude et période pour voir l'effet de chaque valeur.

### 4.10 Plus de feedback, plus de fluidité

**Prompt utilisé**
> Remplace background.mp4 par background.png et fais en sorte que le bouton continue marche, puis que quand un hameçon va se détruire tu le rends rouge et il drop une pièce coin.png

**Version améliorée**
```
1) Que doit faire « Continue » selon toi dans un jeu comme le mien (reprendre la partie en cours ? ouvrir un autre écran ?) ? Compare les deux comportements
   avant de coder, et dis ce que chacun implique pour l'état du jeu.
2) Un hameçon que j'ai franchi doit devenir rouge pour prévenir qu'il va exploser, puis lâcher une pièce.
   Explique comment colorer une image en gardant sa transparence et comment éviter de recalculer l'image rouge à chaque image.
```

**À comprendre / vérifier**
- Reprendre une partie après un retour au menu : l'état du jeu est-il bien conservé ?

### 4.11 Changer l'échelle des sprites

**Prompt utilisé**
> De plus, rends le personnage, les obstacles et les pièces 1,6 fois plus grands

**Version améliorée**
```
Je veux agrandir de 1,6 le personnage, les hameçons et les pièces. Liste tout ce qui dépend de leur taille
(hitbox, rayon de rebond, position de départ, distances écrites en pixels, effets) pour que je ne rate rien.
Explique le compromis entre agrandissement entier (pixels nets) et non entier (pixels irréguliers).
```

**À comprendre / vérifier**
- Y a-t-il des valeurs en pixels restées « en dur » qui ne suivent pas ?

### 4.12 Combo, dynamisme, effets

**Prompt utilisé**
> Rends les déplacements et sauts 1,6 fois plus dynamiques, rajoute des petits effets de tremblements etc., j'ai aussi combo_b et combo_r, je veux un système de combo avec une barre qui montre et tout, donc plus de pièces et de score, des effets de particules

**Version améliorée**
```
Je veux un système de combo. Avant de coder, propose des règles simples et chiffrées : ce qui fait monter le combo, ce qui le fait retomber,
comment le multiplicateur agit sur le score et les pièces, avec 2 exemples de partie. Je validerai les règles.
Ensuite : (a) une barre qui se vide avec le temps, (b) un affichage différent selon le niveau (mes images combo_b et combo_r),
(c) des effets visuels limités en nombre pour ne pas ralentir le jeu. Dis-moi comment mesurer l'impact sur les FPS.
```

**À comprendre / vérifier**
- Calculer à la main le score d'une série de 5 hameçons avec mes règles et comparer avec le jeu.

### 4.13 Régler le ressenti

**Prompt utilisé**
> Rends le saut plus doux et le tremblement uniquement quand on tue un hameçon, et propose quelques améliorations

**Version améliorée**
```
Le saut me paraît brusque. Propose 3 façons de l'adoucir (gravité au sommet, vitesse de chute maximale, durée du saut),
en expliquant l'effet de chacune. Je veux garder la même hauteur. Montre comment garder la hauteur constante quand je change la gravité.
Pour les propositions d'amélioration : classe-les par difficulté et par intérêt pour le joueur, et dis ce que chacune m'apprendrait.
```

**À comprendre / vérifier**
- Changer une seule valeur à la fois et noter l'effet ressenti.

### 4.14 Transitions et police

**Prompt utilisé**
> Fais-moi des fondus pixel ou au noir, bref des transitions entre les menus, et change la police d'écriture en pixel art

**Version améliorée**
```
1) Transition entre écrans : décris la méthode (fermeture, changement d'écran quand tout est noir, ouverture) et ce qu'il faut bloquer pendant
   l'animation (clics, touches, mises à jour du jeu).
2) Je n'ai pas de fichier de police pixel-art. Quelles options ai-je (télécharger une police libre, dessiner une police en code, utiliser une image de lettres) ?
   Compare-les, y compris les licences, et dis-moi laquelle choisir pour un projet public sur GitHub.
```

**À comprendre / vérifier**
- Si je télécharge une police ou une image : sa licence autorise-t-elle l'usage dans un projet public ?

### 4.15 Confort de jeu, fin de partie, difficulté

**Prompt utilisé**
> Pause avec la touche P, écran de fin avec statistiques, personnage qui s'écrase et s'étire. Saut plus indulgent : garder la touche pour sauter plus haut, la relâcher pour un saut court, saut possible un instant après avoir quitté le sol ou juste avant de le toucher. Difficulté progressive : hameçons plus rapides et plus nombreux avec le temps. Et utilise game_ova.png pour le game over.

**Version améliorée** (découpée)
```
1) Saut variable : explique le principe (couper la vitesse montante quand on relâche), le « coyote time » et la « mémoire de saut » (jump buffer),
   avec un schéma en texte de la chronologie d'un saut raté de justesse.
2) Courbe de difficulté : donne une fonction simple temps → vitesse et temps → intervalle d'apparition, avec un tableau de valeurs
   toutes les 15 secondes, et dis comment savoir si c'est trop dur (quoi mesurer en jouant).
3) Écran de fin : liste les statistiques utiles et celles qui seraient inutiles ; indique comment les compter sans alourdir le code.
4) Écrasé / étiré : explique pourquoi on déforme l'image affichée sans toucher à la hitbox.
```

**À comprendre / vérifier**
- Jouer 2 minutes et noter à partir de quand le jeu devient trop difficile.
- Vérifier que la hitbox ne change pas quand l'image est déformée.

### 4.16 Aide pour Git et GitHub

**Prompt utilisé**
> Génère-moi un prompts .md mais invente des prompts d'aide GitHub sur Linux, de debug avec notre jeu, bref des trucs non vibe-codés

**Version améliorée**
```
Je veux un fichier de prompts pour apprendre à utiliser Git et à déboguer mon jeu. Chaque prompt doit demander une explication avant le code,
imposer une façon de vérifier le résultat, et dire quoi ne pas faire (par exemple : « n'exécute rien qui efface du travail avant que j'aie compris »).
Classe-les par thème et ajoute une checklist à suivre avant de demander de l'aide.
```

**À comprendre / vérifier**
- Utiliser réellement le fichier pour mon prochain conflit de merge et noter ce qui manquait.

---

## 5. Modèles de prompts responsables

Des formulations réutilisables pour garder le contrôle :

| Objectif | Prompt modèle |
|---|---|
| Comprendre | « Explique ce code ligne par ligne, puis pose-moi 3 questions pour vérifier que j'ai compris. » |
| Rester maître du code | « Ne réécris pas tout : donne seulement les lignes à changer et pourquoi. » |
| Éviter les surprises | « Qu'est-ce que cette modification peut casser ailleurs dans mon projet ? » |
| Tester | « Propose 5 scénarios de test, y compris des cas limites, avec le résultat attendu. » |
| Détecter les erreurs de l'IA | « Relis ta réponse : quelles hypothèses as-tu faites ? Qu'est-ce qui pourrait être faux ? » |
| Vérifier ailleurs | « Indique la page de la documentation officielle à lire pour confirmer cette fonction. » |
| Sécurité | « N'inclus aucun mot de passe, aucune clé ni donnée personnelle dans ton exemple. » |
| Droits d'auteur | « Cette solution s'inspire-t-elle d'un motif classique ? Que dois-je vérifier côté licence ? » |
| Apprendre plutôt que copier | « Donne-moi un indice, pas la solution. Je dirai quand je veux la réponse complète. » |
| Garder une trace | « Résume en 5 lignes ce que nous avons changé, pour que je le note dans mon journal. » |

---

## 6. Origine des ressources

Jumpsaw est un projet d'apprentissage, non commercial, inspiré du jeu *A Slight Chance of Sawblades*.
Je note ici l'origine de chaque ressource pour respecter les droits d'auteur.

| Ressource | Auteur / source | Licence | Remarques |
|---|---|---|---|
| Sprites du personnage, hameçon, pièce, pique... | Arthr | [à compléter] | Réalisés par Arthr |
| Fond (`background.png`) | [à confirmer : Arthr ?] | [à compléter] | |
| Titre, boutons, combo_b / combo_r, game_ova | [à confirmer : Arthr ?] | [à compléter] | |
| Police pixel-art | Dessinée en code (`police_pixel.py`), écrite avec l'aide de l'IA | Même licence que le projet | |
| Code | Moi, avec l'aide de Claude | [à compléter : MIT, etc.] | |

---

## 7. Journal à remplir pour la suite

Je copie une ligne par échange important avec l'IA.

| Date | Objectif | Prompt (résumé) | Ce que l'IA a proposé | Ce que j'ai changé ou refusé | Comment j'ai vérifié |
|---|---|---|---|---|---|
| [jj/mm] | | | | | |
