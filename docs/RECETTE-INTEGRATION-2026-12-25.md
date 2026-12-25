# Recette d'intégration — 25 décembre 2026

Cette fiche consigne une recette **réellement exécutée** sur le candidat d'intégration du 24 décembre,
avant la promotion vers `deploy/coolify`. Elle dit aussi, noir sur blanc, ce qui n'a **pas** été vérifié.

## Candidat et base

| Élément | Valeur |
|---|---|
| Base | `fde9c10` — SHA servi en production le 24/12 (`/api/health` → `build.sha`) |
| Candidat testé | `5f44742` (fusion de `12c94f5`) |
| Candidat après hygiène | `3cd6aba` = `3cd6abad99185bd92c35de4a6948b5d73d3cc220` |
| Branche de recette | `recette/root-cafe-casting-scenario-19dec` |
| Promotion | `deploy/coolify` : `34d5343` → `3cd6aba`, **fast-forward, sans force** |

Le contenu testé est exactement l'arbre `595e14d` : `git diff 5f44742 12c94f5` et `git diff cdac125 3cd6aba`
sont vides, donc les preuves ci-dessous portent sur le SHA promu.

## Ce que contient l'intégration

Les cinq lots du 24/12, plus les lots visuels dont dépend l'Arcade :

| Lot | PR d'origine | Contenu |
|---|---|---|
| Comptes | #69 | codes de secours, mot de passe oublié, export, suppression |
| Santé | #70 | `onlinePlayers` compte les deux salons, adresse publique corrigée |
| Duel | #71 | pause et reconnexion, arène lisible (D6) |
| Arcade | #72 | parcours complet, difficulté, score, continues, 12 fins (J3, F1) |
| Modération | #73 | rôles, sanctions, filtres, signalements (I1 à I3) |
| Visuels | #67, #68 | six monstres, mobilier du Root Café, échelle du Café |

## Automatique, sur le candidat

| Contrôle | Résultat |
|---|---|
| `npm ci` | OK |
| `npm run check` (TypeScript, tests, build) | code retour **0** |
| Tests | **930 / 930**, 65 fichiers |
| Couverture | 97,34 % instructions · 91,32 % branches · 97,16 % fonctions · **98,74 % lignes** |
| `npm audit --omit=dev` | **0 vulnérabilité** |
| CI GitHub (`check`) | verte sur la fusion et sur la PR d'hygiène |
| `docker build` (`node:22-alpine`) | **OK**, image **1,37 Go** |
| Conteneur de production local | *healthy*, `GET /` 200, `/api/health` 200 |
| `build.sha` depuis `SOURCE_COMMIT` | SHA complet → valeur renvoyée ; 7 caractères → `null` (règle des 40 hexadécimaux) |
| Persistance `DATA_DIR` | compte retrouvé après `docker restart`, même volume |

## Navigateur, sur un build de production local

Chromium headless piloté par puppeteer, serveur `NODE_ENV=production PORT=3200 DATA_DIR=<volume de test>`,
trois comptes de test. Captures : [`images/recette-2026-12-25/`](images/recette-2026-12-25/).

| Parcours | Résultat | Capture |
|---|---|---|
| Accueil | titre, 5 entrées, **aucune erreur console** | `01-accueil.jpg` |
| Inscription | règles de conduite affichées, case obligatoire, **8 codes de secours** + « Télécharger » | `02-codes-de-secours.jpg` |
| Monde | `central_hall`, deux navigateurs, présence serveur des deux comptes | — |
| Chat de salle | A → B et B → A, avis d'arrivée et de départ | `03-monde-et-chat.jpg` |
| Modération | `/warn` par un admin → bandeau « Avertissement de la modération : … » chez la cible | — |
| Procédure admin | pseudo d'`ADMIN_USERNAMES` **réservé** tant qu'aucun compte ne l'utilise (400 à l'inscription), promotion **journalisée** au redémarrage suivant | log serveur |
| Arcade | entrée par le menu solo, écran VS **COMBAT 1/7** LINUS – CLIPPY, arène, 140 PV, une commande → **122/140** | `04-arcade-combat.jpg` |

## Ce qui n'a pas été vérifié

À ne pas présenter comme qualifié :

- **Duel v2 à la table** : sièges, compte à rebours, pause et reprise après coupure (D6) — jamais joué dans un
  navigateur, seulement couvert par `tests/tableD6.test.ts` et `tests/tableD6Ws.test.ts`.
- **Les 7 combats du mode Arcade** et l'écran de fin ; seule la première manche a été jouée.
- `/ban`, `/mute`, `/kick`, `/reports` en conditions réelles.
- Récupération de compte par code, export et suppression depuis le navigateur.
- Installation PWA réelle, téléphone, clavier AZERTY.
- Coolify lui-même : aucun réglage modifié, aucun déploiement lancé.

## Avant la mise en ligne

1. Dans Coolify, épingler le SHA **complet** `3cd6abad99185bd92c35de4a6948b5d73d3cc220` (pas `HEAD`).
2. Après le déploiement, relever `build.sha` sur `/api/health` : seule preuve du SHA réellement servi.
3. Créer le compte admin **dans le jeu**, l'ajouter à `ADMIN_USERNAMES`, redémarrer, puis vérifier dans les logs
   la ligne « … est admin (compte créé le …) ». L'ordre inverse est refusé par le serveur, c'est voulu.
4. Domaine sans `www` : certificat invalide constaté le 25/12 (`ssl_verify_result=18`), seul `www.` répond.
5. Inscriptions limitées à 3 par heure et par adresse IP, limiteur **en mémoire** : remis à zéro à chaque
   redémarrage, et une salle de classe derrière la même box sera bloquée.
