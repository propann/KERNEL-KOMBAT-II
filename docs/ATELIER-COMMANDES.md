# Atelier de commandes

Depuis l’accueil, atelier invité sans compte. Depuis **Ma fiche**, cocher une ou plusieurs affinités puis enregistrer ; l’atelier démarre sur ces systèmes si la liste n’est pas vide. Les autres systèmes restent praticables. Les affinités sont persistées dans le profil, distinctes du combattant, du pack de commandes et du score des duels.

Premier catalogue : 45 exercices, cinq systèmes (Linux, Windows, macOS, Omarchy, Cisco IOS), deux parcours (TSSR et sécurité défensive) et quatre niveaux (débutant, intermédiaire, admin, expert). Les niveaux ordonnent des compétences dans ce catalogue ; ils ne changent pas la difficulté du combat.

## Entraînement

Écran d'ouverture de l'atelier : la commande et sa définition sont affichées, on la tape, et la suivante arrive dès le
dernier caractère, sans Entrée. La commande précédente et sa définition restent lisibles dessous. Une commande ratée ou
passée revient quatre commandes plus tard. Windows et Cisco acceptent les minuscules. Les exercices à trous d'origine
sont dans l'onglet voisin. Accès : accueil, **Ma fiche**, et la borne du Labo Linux (objet `arcade`, `mode: entrainement`).

### Parcours TSSR débutant

L'entraînement s'ouvre sur ce parcours, jamais sur un tirage au hasard. Paliers de huit commandes (`src/data/drillPath.ts`), rangés en cinq thèmes :

| Thème | Linux | Windows | Cisco |
|---|---|---|---|
| Bases | 5 | 3 | 2 |
| Administrer | 3 | 3 | 2 |
| Lire les logs | 4 | 3 | 2 |
| Gérer un parc | 4 | 3 | — |
| Réseau et sécurité | 2 | 2 | 1 |

Le contenu suit l'exploitation quotidienne décrite par la [fiche TSSR de France compétences](https://www.francecompetences.fr/recherche/rncp/37682/), dont le suivi des journaux d'événements. Ce n'est pas le programme officiel.
Les chemins de logs sont ceux de Debian et Ubuntu. Une commande est acquise après deux frappes sans faute ; le palier terminé, le suivant s'ouvre.
Rien n'est verrouillé : un joueur à l'aise choisit son palier. La progression est gardée dans le navigateur (`kk2.drill.v1`), pas dans le compte.

Pour écrire un palier : une idée nouvelle par ligne, chaque option nouvelle expliquée, aucune option au premier palier.

### De mémoire

Même parcours, commande cachée : on lit la définition et on retrouve la commande. Le nom de la commande et ses options sont remplacés par des points,
un par lettre ; les noms inventés pour l'exemple (`marie`, `notes.txt`, une adresse) restent visibles, car on ne peut pas les deviner.
« Voir la commande » la dévoile, sans la compter comme retrouvée. L'ordre est mélangé. Progression séparée : `kk2.drill.recall.v1`.
Un nouveau nom d'exemple dans un palier s'ajoute à `EXAMPLE_NAMES` (`src/shared/drillPath.ts`).

### Listes libres

Plus de 3 100 commandes : exercices, catalogue du jeu et `public/assets/training/commandes.json`, chargé à l'ouverture.
Si ce fichier manque, l'entraînement continue avec les commandes du jeu. Régénérer : `python tools/build_training_commands.py CLONE_TLDR`.

| Source | Contrôle |
|---|---|
| [tldr-pages](https://github.com/tldr-pages/tldr) en français, CC BY 4.0 | relu par sa communauté ; syntaxe vérifiée avec `bash -n` ; échantillon relu |
| `tools/training_windows_cisco.tsv`, Windows | noms et options comparés à la documentation de Microsoft et à tldr |
| `tools/training_windows_cisco.tsv`, Cisco | relu, **sans référence automatique ni essai sur un équipement** |
| Catalogue de combat (524) | relu en entier le 25/12, neuf fiches corrigées |

Écartés : outils d'attaque, exemples de plus de 80 caractères, fiches « Affiche l'aide », définitions qui renvoient à une autre.
L'entraînement ne débloque pas le KernelDex : recopier n'est pas répondre.

## Contrat et extensions

- L’atelier compare uniquement une chaîne saisie à une réponse statique. Aucun shell, serveur d’exécution, scan réseau ni appel à un service depuis une commande tapée. Les exemples « sécurité » enseignent les droits, l’intégrité, les journaux et l’inventaire. Les équipements d’exercice sont fictifs.
- Ajouter les fiches par compétence dans `src/data/training.ts` : identifiant stable, système, parcours, niveau, objectif, réponse, explication. Recette sur la version du système ciblée avant d’élargir une fiche ; traiter variantes et options équivalentes par cas lorsqu’elles sont réellement acceptables.
- Sources de vérification : [CLI Omarchy](https://learn.omacom.io/2/the-omarchy-manual/115/omarchy-cli) ; manuels de la version cible pour les outils généraux. Pour la suite : épisodes de dépannage simulé, réponses équivalentes validées et révision des erreurs d’une session à l’autre.
- Les commandes d’atelier ne sont pas ajoutées au moteur de combat : pas de modification de l’équilibrage ni du protocole WebSocket.

## KernelDex

Le carnet découvre une entrée après un exercice réussi ou une commande de la liste de combat validée par le moteur local pour le joueur 1. Pas d’entrée accordée sur une erreur, une correction affichée ou une action de l’IA. Seuls les identifiants du catalogue sont enregistrés dans le navigateur, jamais la saisie brute ou les arguments du combat. La découverte d’un carnet ne change ni les dégâts ni le profil de duel.

Dans le monde : Root Café → route balisée → rencontres contre des créatures originales → duel de commandes → nouvelle entrée dans le carnet. Le premier tronçon à qualifier est le Champ de Bugs ; ensuite, l’exploration peut introduire des familles de créatures et des défis de diagnostic selon la zone. Il ne faut pas réutiliser les personnages ou l’interface de Pokémon. Le Root Café ouvre désormais l’expédition solo du Champ de Bugs. Les trois rencontres du premier secteur (Fantôme BSOD, Automate Trombone, Golem Rouillé) réemploient nos graphismes et le moteur de combat. Terminer l’affrontement débloque la fiche du bestiaire, même en cas de défaite ; une fuite ne la débloque pas. Les conseils de combat ne modifient pas les dégâts. Les rencontres en multijoueur et les découvertes des duels réseau ne sont pas câblées par ce lot.

### Guide Mistral

Dans une fiche débloquée, le mini-chat propose quatre façons de demander de l’aide : explication, options, exemple, piège fréquent. La question libre est classée dans le navigateur, où elle reste ; seuls la carte et le type de question arrivent au serveur. Mistral reçoit uniquement la fiche pédagogique et cette demande prédéfinie. Le guide est en français, bref, sans outils ni exécution. En invité ou si l’API ne répond pas, la fiche locale répond.

Pour activer l’IA sur les comptes connectés, ajouter **DEX_LLM_ENABLED=true** au runtime Coolify si souhaité. Réutilise **MISTRAL_API_KEY**, le modèle Mistral configuré par le service des PNJ et leur plafond partagé. Indépendant de NPC_LLM_ENABLED. La clé reste côté serveur, aucun appel en ouvrant le carnet, aucun appel payant dans les tests.

Modèle configuré : [Ministral 3B](https://docs.mistral.ai/models/ministral-3-3b-25-12), au tarif standard publié par Mistral.

### Interface KernelDex

Un écran dans le jeu, avec deux vues exclusives : Bestiaire et Commandes.
La liste, la fiche et le Prof du Dex partagent la même disposition ; sur petit écran,
les panneaux s'empilent sans changer de page. Le bestiaire réutilise la première
pose de repos dans les atlas du jeu (BSOD, Clippy, Explorer). Une rencontre
verrouillée ne montre ni sprite ni nom. Dans le bestiaire le Prof affiche les
conseils écrits pour la créature ; les questions au guide restent dans Commandes.
