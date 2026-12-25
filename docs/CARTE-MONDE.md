# CARTE DU MONDE — KERNEL KOMBAT RPG

Source : `assets-src/planches-violettes/2026-12-17/carte-monde/Gemini_Generated_Image_31586b7c19f270fe.png`
(1536×1024, importée le 17/12, empreinte dans `tools/import_17dec_carte_monde.json`).
Le poster est affiché dans le **Root Café** (mur est de `central_hall`, décor `carte_monde`).

## La carte se parcourt à pied (25/12/2026)

La salle `monde` a pour sol la carte redessinée en grand (4608×3072 px, 144×96 cases). Chaque bâtiment a sa porte
dessinée et sa sortie : hall, labo, stade, Root Café, parc, deux temples, deux cathédrales, sanctuaire. La sortie de ces
dix salles mène au monde ; les raccourcis intérieurs (parc → temples, temple → cathédrale…) restent.

Tout est produit par `python tools/build_monde.py` : zones où l'on marche, obstacles, portes et points de sortie y sont
écrits dans un repère de 1536×1024 (un tiers de la taille du jeu). Source : `assets-src/monde/commande/carte-du-monde-hd.jpg`. `--apercu image.png` les montre en rouge.
Ne pas modifier `monde.tmj` à la main. La cabane de la plage s'ouvre sur la salle `cabane`
(`tools/build_cabane.py`) ; le café à terrasse mène aussi au Root Café. Pas encore d'intérieur : immeubles, cabane du nord du parc.

## Correspondance carte ↔ salles du jeu

| Label sur la carte | Position carte | roomId | displayName en jeu |
|---|---|---|---|
| Hall d'accueil (point d'apparition) | — (entrée) | `hall` | Hall d'accueil |
| **Le Parc des Daemons** (DÉPART) | sud-ouest | `park` | Le Parc des Daemons (départ) |
| **Bâtiment central (Root Café) = LE SALON** | centre | `central_hall` | Bâtiment central — Root Café (salon) |
| Carrefour central · Tournoi (colisée) | centre, au nord du Root Café | `arena` | Carrefour central — Tournoi (arène) |
| Temple Linux | ouest, Terres du logiciel libre | `temple_linux` | Temple Linux — Terres du logiciel libre |
| Temple Windows | est, Empire propriétaire | `temple_windows` | Temple Windows — Empire propriétaire |
| Cathédrale du Noyau (sombre) | nord-ouest | `cathedrale_linux` | Cathédrale du Noyau |
| Cathédrale du Système (dorée) | nord-est, Avenue du registre | `cathedrale_windows` | Cathédrale du Système |
| Labo Linux — Route 01 (champ de bugs) | sud du hall | `linux_lab` | Labo Linux — Route 01 (champ de bugs) |
| **Sanctuaire du Scripteur Ultime (BOSS FINAL)** | île flottante nord, au nord de la Cathédrale du Noyau | `sanctuaire` | Sanctuaire du Scripteur Ultime (boss final) — maître final Tux (sprite provisoire), défi du cinquième grade |
| `aventure`, `aventure_parc`, `aventure_temple` | hors carte (donjon) | inchangé | inchangé |

## Ponts et routes (portes du jeu)

- **Pont de la compilation** (ouest) = porte `park_northwest` → `temple_linux` (pancarte ajoutée)
- **Pont du runtime** (est) = porte `park_northeast` → `temple_windows` (pancarte ajoutée)
- Sortie du parc : `park_west` → `monde` ; hall sud : `hall_south` → `linux_lab`
- Route nord : `park_north` → `central_hall` (Root Café) ; `central_north` → `arena` (Tournoi) ; `central_south` → `monde`

## Conventions

- Tuile = 32×32 px ; avatar joueur = 96 px (3 tuiles) ; props = multiples de 32 px (arbre 8×8)
- Les décors (`decor`) sont purement visuels ; la collision = couche `collision` du TMJ
- Sources images hors `public/` (`assets-src/`), empreintes SHA-256 dans `tools/import_*.json`
- Le spawn par défaut reste le `hall` (accueil avec le PNJ guide) ; le « DÉPART » de la carte = le `park`, à l'est du hall

## Matière importée le 17/12, pas encore branchée (dans `assets-src/planches-violettes/2026-12-17/`)

- `tilesets-ville/` (9 planches) : tilesets ville/rue/bâtiments, overworld vert (herbe/chemin/eau/pont), tech sombre, UI sombre
- `interieurs-cathedrale/` (4 planches) : props gothiques (orgues, vitraux, autels) → `cathedrale_*` et temples
- `boss/` : planche de boss (DARK_ROOT Lv.42…) → futur `sanctuaire` / boss final
- `ui-combat/` : mock écran de combat (HUD barres/niveaux) → amélioration du HUD d'arène
- `joueurs/` (9 planches Nora) → 12e avatar de salon
