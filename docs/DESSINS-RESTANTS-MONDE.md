# Dessins à commander

Liste refaite le 25/12/2026, après le tri des images. Elle remplace les listes précédentes.
Ce qui existe déjà est dans le [catalogue des sprites](CATALOGUE-SPRITES.md) : y regarder avant toute nouvelle commande.

## Règles pour toutes les images

- PNG, 8 bits par couleur, aux dimensions exactes. Nom de fichier exactement comme écrit.
- Fond vraiment transparent quand c’est demandé. Jamais de fond violet, vert ou en damier : le violet laisse un liseré autour du dessin.
- Pixel art 16 bits, contour foncé d’environ 2 px, lumière en haut à gauche, pas de flou.
- Un dessin par case, entier, avec au moins 8 px de vide tout autour. Rien ne dépasse dans la case voisine.
- Pas de texte, de numéro, de grille ni de signature, sauf texte demandé.
- Couleurs : côté Linux vert, ambre et bois ; côté Windows bleu, or et marbre blanc.
- Personnages et marques : caricature gentille, aucun logo officiel.

## Priorité 1 : à faire en premier

### La carte du monde, redessinée en grand

| | |
|---|---|
| Fichier | `carte-du-monde-hd.png` |
| Dimensions | 4608 × 3072 px |
| Découpage | Une seule image, 3 fois la carte actuelle |
| Fond | Opaque : la mer remplit tout, sans bord vide |
| Sert à | Sol du monde extérieur. Aujourd’hui la petite carte est agrandie 3 fois, donc un peu douce. |

- Même vue, mêmes îles, mêmes bâtiments, exactement aux mêmes places que la carte actuelle (multiplier les positions par 3).
- Aucun texte, aucune étiquette, aucune boussole, aucun titre.
- Portes visibles et dégagées, hautes de 90 à 110 px : le joueur mesure 70 px.
- Chemins, ponts et escaliers larges d’au moins 80 px.
- Sur l’enseigne du café, écrire lisiblement ROOT CAFÉ.

### Les étiquettes de la carte, à part

| | |
|---|---|
| Fichier | `monde-etiquettes.png` |
| Dimensions | 1536 × 1024 px |
| Découpage | 4 colonnes × 4 rangées, cases de 384 × 256 px |
| Fond | Transparent |
| Sert à | Posées par-dessus la carte HD. À livrer en même temps qu’elle. |

- Une étiquette centrée par case, dans le style parchemin actuel, bleu pâle pour les lieux Windows.
- Rangée 1 : Cathédrale du Noyau, Cathédrale du Système, Sanctuaire du Scripteur Ultime, Temple Linux.
- Rangée 2 : Temple Windows, Root Café, Hall d’accueil, Labo Linux.
- Rangée 3 : Tournoi, Parc des Daemons, Terres du logiciel libre, Empire propriétaire.
- Rangée 4 : Pont de la Compilation, Pont du Runtime, Route 01 – Champ de bugs, Escalier de la Syntaxe.

### Les objets derrière lesquels on passe

| | |
|---|---|
| Fichier | `monde-objets-devant.png` |
| Dimensions | 1536 × 1024 px |
| Découpage | 6 colonnes × 4 rangées, cases de 256 × 256 px. Pied de l’objet au point (128, 236) |
| Fond | Transparent, sans ombre qui déborde |
| Sert à | Même dessin que sur la carte. Permet au joueur de passer derrière au lieu de buter dessus. |

- Rangée 1 : trois arbres ronds, un sapin, un cyprès, un buisson.
- Rangée 2 : lampadaire de ville, lampadaire à boule bleue, feu tricolore, panneau en bois, barrière en bois, poteau de pont.
- Rangée 3 : gargouille, menhir gravé, cristal vert sur socle, pilier bleu, pilier doré, statue de verre.
- Rangée 4 : fontaine du parc, haie droite, haie en angle, banc, table du café, tour de serveurs.

### Arène : Cathédrale du Noyau

| | |
|---|---|
| Fichier | `arene-cathedrale-noyau.png` |
| Dimensions | 1920 × 960 px |
| Découpage | Une seule image. Le sol commence vers y = 640, les pieds des combattants sont à y = 824 |
| Fond | Opaque |
| Sert à | Combat dans la cathédrale Linux. Son pendant Windows (marbre bleu) existe déjà. |

- Nef gothique sombre, vitraux verts, orgue de serveurs, bougies.
- Centre dégagé, rien d’important dans les 120 px de gauche et de droite.
- Aucun texte, aucun personnage, aucun cadre.

### Arène : Sanctuaire du boss final

| | |
|---|---|
| Fichier | `arene-sanctuaire.png` |
| Dimensions | 1920 × 960 px |
| Découpage | Une seule image. Sol vers y = 640, pieds à y = 824 |
| Fond | Opaque |
| Sert à | Combat contre le Scripteur Ultime. |

- Île flottante la nuit, grand tourbillon vert et bleu au fond, deux monolithes gravés, piliers verts, bleus et dorés.
- Centre dégagé. Aucun texte, aucun personnage, aucun cadre.

## Priorité 2 : ensuite

### Arène : stade du tournoi

| | |
|---|---|
| Fichier | `arene-stade.png` |
| Dimensions | 1920 × 960 px |
| Découpage | Une seule image. Sol vers y = 640, pieds à y = 824 |
| Fond | Opaque |
| Sert à | Combats du carrefour central. |

- Intérieur du stade rond de la carte : sable doré, bordure rouge, gradins en pierre, drapeaux bleus et orange.
- Public en silhouettes simples, sans visage reconnaissable. Aucun texte.

### Arène : champ de bugs

| | |
|---|---|
| Fichier | `arene-champ-de-bugs.png` |
| Dimensions | 1920 × 960 px |
| Découpage | Une seule image. Sol vers y = 640, pieds à y = 824 |
| Fond | Opaque |
| Sert à | Rencontres de la Route 01 et du parc. |

- Plein jour : chemin de terre, hautes herbes, cabane en bois, plage et mer au fond.
- Centre dégagé. Aucun texte, aucun personnage.

### Intérieur des cabanes

| | |
|---|---|
| Fichier | `interieur-cabane.png` |
| Dimensions | 1536 × 1024 px |
| Découpage | 6 colonnes × 4 rangées, cases de 256 × 256 px. Pied au point (128, 236) |
| Fond | Transparent |
| Sert à | Les trois cabanes de la carte. Une seule s’ouvre aujourd’hui : elle mène au parc. |

- Rangée 1 : lit, table et deux chaises, poêle à bois, étagère de livres, coffre, tapis vu de dessus.
- Rangée 2 : vieil ordinateur sur bureau, lampe à huile, caisse de légumes, horloge, fenêtre de face, porte de face.
- Rangée 3 : tonneau, seau, bûches, plante en pot, tableau encadré, panier du chat.
- Rangée 4 : vide.

### Sols et murs des cabanes

| | |
|---|---|
| Fichier | `sols-cabane.png` |
| Dimensions | 512 × 512 px |
| Découpage | 16 colonnes × 16 rangées, tuiles de 32 × 32 px, sans espace entre elles |
| Fond | Opaque |
| Sert à | Va avec l’intérieur des cabanes. |

- Rangées 1 à 4 : plancher, 8 variantes qui se raccordent bord à bord, répétées en clair et en foncé.
- Rangées 5 à 8 : mur en rondins, face, coins, dessus du mur.
- Rangées 9 à 12 : seuil de porte, bord de tapis, pierre du foyer.
- Rangées 13 à 16 : vides.

### Enseignes et flèches

| | |
|---|---|
| Fichier | `enseignes-exterieur.png` |
| Dimensions | 1536 × 1024 px |
| Découpage | 6 colonnes × 4 rangées, cases de 256 × 256 px. Pied au point (128, 236) |
| Fond | Transparent |
| Sert à | Devantures et carrefours. |

- Rangée 1 : Boutique, Root Café, Hall d’accueil, Labo Linux, Tournoi, Parc des Daemons.
- Rangée 2 : flèches Route 01, Route 02, Parc, Parvis, Mine, Sanctuaire.
- Rangées 3 et 4 : vides.
- Lisible quand l’image est réduite à 64 px de haut.

### Portraits du barista

| | |
|---|---|
| Fichier | `portraits-barista.png` |
| Dimensions | 2048 × 512 px |
| Découpage | 4 colonnes × 1 rangée, cases de 512 × 512 px |
| Fond | Transparent |
| Sert à | Dialogue de la boutique. |

- Buste de face, même tenue que le barista du jeu.
- Dans l’ordre : neutre, sourire, merci, désolé.
- Même taille et même place du visage dans les 4 cases.

## Priorité 3 : quand il reste du temps

### Mer animée

| | |
|---|---|
| Fichier | `mer-animee.png` |
| Dimensions | 512 × 128 px |
| Découpage | 4 colonnes × 1 rangée, cases de 128 × 128 px |
| Fond | Opaque |
| Sert à | Autour des îles. |

- Quatre images d’une petite vague, en boucle.
- Chaque case se raccorde à elle-même sur ses quatre bords.
- Couleur de base : #286EAA.

### Pictos de l’économie

| | |
|---|---|
| Fichier | `pictos-economie.png` |
| Dimensions | 256 × 64 px |
| Découpage | 4 colonnes × 1 rangée, cases de 64 × 64 px |
| Fond | Transparent |
| Sert à | Boutique et inventaire. |

- Dans l’ordre : crédit, achat, revente, sac plein.
- Silhouette lisible quand l’image est réduite à 16 px.

## Ne pas refaire

Combattants, avatars, PNJ, effets, mobilier du café, des temples et des cathédrales, planches K.O., arènes datacenter, laboratoire, bureau, cathédrale bleue et toit sous l’orage : ces dessins existent en version propre.
