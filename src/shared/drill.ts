// Entraînement de l'atelier : on recopie une commande, sa définition sous les yeux, et la suivante arrive.
// Module PUR : comparaison de texte uniquement, aucune commande n'est exécutée.
import { TRAINING_CARDS } from '../data/training.ts';
import { ALL_COMMANDS } from './combat/commands/multiOsCommands.ts';
import type { TrainingSystem } from './trainingAffinities.ts';

export interface DrillCard {
  system: TrainingSystem;
  /** Nom de la commande ou de la page source, pour les familles. */
  name: string;
  command: string;
  definition: string;
  /** Commande du jeu ou des exercices, ou variante de celles-ci. */
  essential: boolean;
}

export const DRILL_FILE = '/assets/training/commandes.json';
export const DRILL_LISTS = ['essential', 'all', 'git', 'containers'] as const;
export type DrillList = typeof DRILL_LISTS[number];
export const SHORT_MAX = 24;

const SYSTEMS = ['linux', 'windows', 'macos', 'cisco'];
const key = (system: string, text: string) => system + ' ' + text.toLowerCase();

/** Lit la base élargie ; une ligne mal formée est ignorée. */
export function parseDrillFile(raw: unknown): [string, string, string, string][] {
  const rows = (raw as { cartes?: unknown } | null)?.cartes;
  if (!Array.isArray(rows)) throw new Error('Base de commandes illisible');
  return rows.filter((row): row is [string, string, string, string] =>
    Array.isArray(row) && row.length === 4 && row.every((v) => typeof v === 'string' && v.trim() !== '') && SYSTEMS.includes(row[0]));
}

/** Exercices, catalogue du jeu, puis base élargie. Une même commande n'apparaît qu'une fois par système. */
export function buildDrillDeck(extra: readonly (readonly [string, string, string, string])[] = []): DrillCard[] {
  const deck = new Map<string, DrillCard>();
  const add = (card: DrillCard) => {
    const id = key(card.system, card.command);
    if (!deck.has(id)) deck.set(id, card);
  };
  for (const c of TRAINING_CARDS) {
    add({ system: c.system, name: c.command.split(' ')[0], command: c.command, definition: c.question + ' ' + c.explanation, essential: true });
  }
  for (const c of ALL_COMMANDS) {
    add({ system: c.os, name: c.cmd, command: c.example, definition: c.desc.replace(/([^.!?)])$/, '$1.'), essential: true });
  }
  const known = new Set([...deck.values()].map((c) => key(c.system, c.name)));
  for (const [system, name, command, definition] of extra) {
    // Cisco et le complément Windows sont écrits pour la formation : tout y est essentiel.
    const essential = system === 'cisco' || known.has(key(system, name)) || known.has(key(system, name.split(' ')[0]));
    add({ system: system as TrainingSystem, name, command, definition, essential });
  }
  return [...deck.values()];
}

const FAMILY: Record<'git' | 'containers', RegExp> = {
  git: /^(git|gh|glab|tig|lazygit)\b/i,
  containers: /^(docker|podman|kubectl|helm|minikube|k9s|buildah|skopeo|compose)\b/i,
};

export function filterDrill(deck: readonly DrillCard[], filter: {
  systems: readonly TrainingSystem[] | 'all'; list: DrillList; short: boolean;
}): DrillCard[] {
  return deck.filter((c) =>
    (filter.systems === 'all' || filter.systems.includes(c.system)) &&
    (!filter.short || c.command.length <= SHORT_MAX) &&
    (filter.list === 'all' || (filter.list === 'essential' ? c.essential : FAMILY[filter.list].test(c.command))));
}

/** Guillemets et tirets « intelligents » des claviers mobiles, ramenés à ceux d'un terminal. */
export function plainTyping(text: string): string {
  return text.replace(/[\u2018\u2019]/g, "'").replace(/[\u201c\u201d]/g, '"').replace(/\u2014/g, '--').replace(/\u2013/g, '-').replace(/\u00a0/g, ' ');
}

/** Nombre de caractères justes depuis le début. Windows et Cisco ne distinguent pas la casse. */
export function matchedLength(card: DrillCard, typed: string): number {
  const fold = card.system === 'windows' || card.system === 'cisco';
  const a = fold ? card.command.toLowerCase() : card.command;
  const b = fold ? typed.toLowerCase() : typed;
  let i = 0;
  while (i < b.length && i < a.length && a[i] === b[i]) i++;
  return i;
}

export function isTyped(card: DrillCard, typed: string): boolean {
  return typed.length === card.command.length && matchedLength(card, typed) === card.command.length;
}

export interface DrillQueue { recent: readonly string[]; retry: readonly { command: string; in: number }[] }
export const EMPTY_QUEUE: DrillQueue = { recent: [], retry: [] };
/** Une commande ratée ou passée revient après quelques autres. */
export const RETRY_AFTER = 4;

/** Range la commande terminée dans la file. `missed` : au moins une erreur de frappe, ou passée. */
export function afterCard(queue: DrillQueue, command: string, missed: boolean): DrillQueue {
  const retry = queue.retry.filter((r) => r.command !== command).map((r) => ({ ...r, in: r.in - 1 }));
  return {
    recent: [...queue.recent.filter((c) => c !== command), command].slice(-60),
    retry: missed ? [...retry, { command, in: RETRY_AFTER }].slice(-30) : retry,
  };
}

/** Prochaine commande : d'abord une ratée arrivée à échéance, sinon une au hasard pas vue récemment. */
export function nextCard(deck: readonly DrillCard[], queue: DrillQueue, rand: () => number): DrillCard | undefined {
  const last = queue.recent.at(-1);
  for (const due of queue.retry) {
    if (due.in > 0) continue;
    const card = deck.find((c) => c.command === due.command);
    if (card && card.command !== last) return card;
  }
  const skip = new Set(queue.recent.slice(-Math.min(60, Math.floor(deck.length / 2))));
  const fresh = deck.filter((c) => !skip.has(c.command));
  const pool = fresh.length ? fresh : deck;
  return pool[Math.min(pool.length - 1, Math.floor(rand() * pool.length))];
}
