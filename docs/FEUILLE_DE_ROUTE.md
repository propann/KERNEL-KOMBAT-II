# KERNEL KOMBAT II — Feuille de route

> On arrive, on se connecte, on apparaît dans un **monde vu de dessus style RPG 16/32 bits** à
> plusieurs salles ; deux joueurs qui s'assoient à une **table de combat** lancent la partie ;
> le **solo** reste jouable, hors ligne ou depuis les bornes d'arcade du monde.
> En ligne sur `https://www.kernel-kombat-ii.duckdns.org` (un seul service Coolify).

## Les documents

| Fichier | Rôle | Pour qui |
|---|---|---|
| `README.md` (dans `docs/`) | sommaire de toute la documentation | tout le monde |
| `VISION.md` | ce qu'on veut (parcours, salles, tables, solo) — **fait foi** | tout le monde |
| `GAMEPLAY.md` | règles exactes du combat (points, étoiles, dégâts, persos) | tout le monde |
| `FEUILLE_DE_ROUTE.md` | les grandes étapes (ce fichier) | toi |
| `TACHES.md` | tâches découpées, dépendances, critères « fini quand » | IA de code |
| `ARCHITECTURE.md` | organisation du code cible, principes non négociables | IA de code |
| `PROTOCOLE_V2.md` | messages réseau v2 (salles, tables, combat, reconnexion) | IA de code |
| `CARTES.md` | format des cartes Tiled (calques, objets, 7 salles) | toi + IA de code |
| `RESEAU.md` | réseau actuel (v1) + **déploiement Coolify / DuckDNS** | toi |
| `CORRECTIONS.md` | toutes les corrections relevées, à cocher | tout le monde |
| `CHARTE_GRAPHIQUE.md` | couleurs, polices, règles du pixel art, boutons | graphismes |
| `SPRITES.md` | liste complète des sprites, images et boutons à fabriquer | graphismes |
| `PROMPTS.md` | prompts prêts à copier pour générer les images | graphismes |
| `SONS.md` | musiques, bruitages, voix à produire | son |
| `TEXTES.md` | tutoriel, dialogues des PNJ, astuces, répliques, messages | tout le monde |
| `ARCADE.md` | parcours du mode Arcade, difficulté, score, 12 fins | tout le monde |
| `CONTROLES.md` | touches, claviers AZERTY/QWERTY, téléphones, accessibilité | tout le monde |
| `MODERATION.md` | rôles, sanctions, commandes de modération, filtres, anti-triche | toi + IA de code |
| `DONNEES_PERSONNELLES.md` | données gardées, mot de passe oublié, suppression de compte, page Confidentialité | toi + IA de code |
| `LICENCE.md` | choix de la licence du code et des contenus | toi |
| `../CLAUDE.md`, `../AGENTS.md` | règles de travail des IA de code dans le dépôt | IA de code |

## État des lieux (25/12/2026)

Le tableau du 15/12 est remplacé : il annonçait « aucun test » et « monde à plusieurs salles à construire ».

| Partie | État |
|---|---|
| Analyse des commandes → dégâts | ✅ un seul moteur, `src/shared/combat/rules.ts` |
| Combat solo vs IA | ✅ jouable, poses d'arène pour tous les combattants |
| Comptes, salon v2, tables, spectateurs | ✅ comptes serveur, 8 codes de secours, export, suppression, duel v1 et v2 |
| Modération | ✅ rôles, sanctions, filtres, signalements — fusionné en recette au `12c94f5` |
| Monde à plusieurs salles et plusieurs tables | ✅ 19 cartes Tiled : hall, salon, parc, routes, temples, cathédrales, mine, sanctuaire |
| Mode Arcade | ✅ 7 combats, bonus, rival, boss, 12 fins — recette en navigateur restante (J3) |
| Intro | ❌ à construire (G1) |
| Sprites | ✅ arène et salon complets, assise fixe réelle par côté |
| Déploiement Coolify | 🟠 image construite et testée sur ALPHA (1,39 Go, conteneur *healthy*) ; la production sert `fde9c10`, `deploy/coolify` est 67 commits derrière |
| Tests | ✅ **930 tests / 65 fichiers**, couverture 98,7 % des lignes |
| Compilation TypeScript | ✅ sans erreur |

Deux conseils de ce document sont historiques : **Phaser 3** (la vue monde est un canvas 2D maison, E2) et le
« candidat courant » figé (voir `../COOLIFY.md`, qui interdit de figer un SHA candidat).

## Les étapes

Les lettres renvoient aux blocs de `TACHES.md`.

| # | Étape | Tâches | Résultat visible |
|---|---|---|---|
| 0 | **Dépôt d'aplomb** | A1 A2 A3 A4 | un clone neuf compile, la CI est verte |
| 1 | **Service Coolify sûr** (v1) | B1 B2 | le jeu actuel tourne proprement sur `www.kernel-kombat-ii.duckdns.org` |
| 2 | **Moteur de combat commun** | C1 → C6 | solo et en ligne donnent exactement les mêmes dégâts, testés |
| 3 | **Serveur v2** : salles, tables, reconnexion | D1 → D6 | plusieurs combats en même temps, reprise après coupure |
| 4 | **Monde vu de dessus** | E1 → E6 | on se promène dans 7 salles, on s'assoit, on combat |
| 5 | **Solo complet** | F1 F2 | mode Arcade jusqu'au boss, bornes dans le monde |
| 6 | **Intro et titre** | G1 G2 | une entrée qui en met plein la vue |
| 7 | **Pipeline graphique** | H1 H2 H3 | les planches Aseprite arrivent dans le jeu sans retouche de code |
| 8 | **Classement** | D7 | ELO, historique, salle des trophées |
| 9 | **Ouverture au public** | I1 → I6, K1, K2, L1 | modération, comptes récupérables et supprimables, AZERTY, mobile spectateur, licence |
| 10 | **Contenu** | J1 → J4, K3 | tutoriel, Arcade complet avec ses fins, PNJ qui parlent, accessibilité |
| ∥ | **Graphismes** (en parallèle de tout) | vagues 0 → 8 de `SPRITES.md` | fiches de référence d'abord, puis intro, Linus + Gates, etc. |

Chaque étape laisse le jeu **jouable** : on ne casse jamais ce qui marche.

```mermaid
gantt
  dateFormat  YYYY-MM-DD
  axisFormat  %d/%m
  section Code
  0 Dépôt d'aplomb          :e0, 2026-12-16, 2d
  1 Coolify sûr             :e1, after e0, 1d
  2 Moteur commun           :e2, after e1, 5d
  3 Serveur v2              :e3, after e2, 7d
  4 Monde vu de dessus      :e4, after e3, 10d
  5 Solo complet            :e5, after e2, 4d
  6 Intro                   :e6, after e0, 3d
  7 Pipeline graphique      :e7, after e2, 3d
  8 Classement              :e8, after e4, 3d
  section Graphismes
  Vague 0 Fiches référence  :g0, 2026-12-16, 7d
  Vague 1 Intro + titre     :g1, after g0, 7d
  Vague 2 Linus + Gates     :g2, after g1, 14d
  Vague 3 HUD + site        :g3, after g2, 7d
  Vague 4-5 10 autres persos:g4, after g3, 60d
  Vague 6 Monde (7 salles)  :g6, after g3, 30d
```

Dates indicatives (quelques heures par jour à côté de la formation). Le code avance vite avec les IA ;
**ce sont les graphismes qui fixent le rythme** : commencer les fiches de référence tout de suite.

## Décisions à prendre

| Question | Options | Conseil |
|---|---|---|
| Moteur du monde | Phaser 3 / canvas maison | **Phaser 3** (cartes Tiled, caméra, animations prêtes) |
| Look de Linus | écran titre (t-shirt vert) / planche (crâne rasé, noir) | **écran titre**, flammes seulement pour les attaques |
| Jeton au rechargement | mémoire / `sessionStorage` / cookie HttpOnly | `sessionStorage` |
| Qui fait les images | IA seule / IA + retouche / à la main | **IA + retouche Aseprite** (`PROMPTS.md` § 0) |
| Stockage | `users.json` / SQLite | SQLite à l'arrivée du classement |
| Public ou privé | amis / formation / public | privé tant que les persos sont des personnes réelles |
| Licence | MIT / GPL / AGPL / aucune | **AGPL-3.0** pour le code, **CC BY-NC-SA 4.0** pour les contenus (`LICENCE.md`) |
| Téléphone | bloquer / spectateur seulement / mode tactile | **spectateur seulement** (+ jeu complet avec clavier branché) |
| Récupération de compte | e-mail / codes de secours | **codes de secours** (aucun e-mail stocké) |
