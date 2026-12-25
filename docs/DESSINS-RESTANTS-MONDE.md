# Dessins commandés pour le monde

Commande du 25/12/2026 : **les 13 images sont reçues, 12 sont dans le jeu.** Sources : `assets-src/monde/commande/` ;
découpe et mise à l'échelle : `python tools/import_dessins_monde.py`.

| Dessin | Où il sert |
|---|---|
| `carte-du-monde-hd` | Sol de la salle `monde` (`tools/build_monde.py`) |
| `monde-etiquettes` | Noms des lieux sur le monde et sur la carte du menu |
| `monde-objets-devant` | Cinq arbres et un poteau : le joueur passe devant ou derrière. Les autres objets sont prêts dans la planche `monde_objets` |
| `enseignes-exterieur` | Sept panneaux du monde. Prêts mais pas posés : Boutique, Root Café, Parc, Parvis, Mine |
| `arene-cathedrale-noyau` | Arène au choix, et tirée au hasard en ligne |
| `arene-sanctuaire` | Pareil, et combat de boss du mode Arcade |
| `arene-stade` | Pareil, et table classée du tournoi |
| `arene-champ-de-bugs` | Pareil, et combats sauvages de l'Expédition |
| `interieur-cabane`, `sols-cabane` | Salle `cabane` (`tools/build_cabane.py`) |
| `portraits-barista` | Comptoir du Root Café : sourire, neutre, merci, désolé |
| `pictos-economie` | Crédits, acheter, vendre, sac |

## Reste à dessiner

- `mer-animee.png` : l'image reçue montre une vague **vue de côté**, or la mer du monde est vue **de dessus**. Il faut
  512 × 128 px, 4 cases de 128, qui se répètent sans couture dans tous les sens et bouclent : petites rides claires,
  pas de grosse vague, pas d'horizon, couleur de base `#286EAA`. Peu urgent : la carte a déjà une belle mer fixe.
- Pas encore d'intérieur pour les immeubles de l'Empire ni pour la cabane du nord du parc.

## Règles pour les prochaines images

- PNG aux dimensions exactes, fond vraiment transparent quand c'est demandé, jamais de fond violet, vert ou en damier.
- Pixel art 16 bits, contour foncé d'environ 2 px, lumière en haut à gauche, pas de texte sauf demande, aucun logo officiel.
- Un dessin par case, entier, avec au moins 8 px de vide autour.
