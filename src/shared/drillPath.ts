// Progression du parcours débutant. Module PUR : la sauvegarde est faite par l'écran.
import { DRILL_PATH, type PathSystem } from '../data/drillPath.ts';
import type { DrillCard } from './drill.ts';

export const PATH_SYSTEMS = Object.keys(DRILL_PATH) as PathSystem[];
/** Une commande est acquise après deux frappes sans faute. */
export const CLEAN_GOAL = 2;
export type PathProgress = Partial<Record<PathSystem, Record<string, number>>>;

export const isPathSystem = (value: unknown): value is PathSystem => PATH_SYSTEMS.includes(value as PathSystem);

export function pathCards(system: PathSystem, level: number): DrillCard[] {
  return (DRILL_PATH[system][level]?.cards ?? []).map(([command, definition]) =>
    ({ system, name: command.split(' ')[0], command, definition, essential: true }));
}

const clean = (progress: PathProgress, system: PathSystem, command: string) => progress[system]?.[command] ?? 0;

export function learned(progress: PathProgress, system: PathSystem, level: number): number {
  return pathCards(system, level).filter((c) => clean(progress, system, c.command) >= CLEAN_GOAL).length;
}

export function levelDone(progress: PathProgress, system: PathSystem, level: number): boolean {
  return learned(progress, system, level) === DRILL_PATH[system][level].cards.length;
}

/** Premier palier non terminé ; le dernier si tout est acquis. */
export function currentLevel(progress: PathProgress, system: PathSystem): number {
  const next = DRILL_PATH[system].findIndex((_, i) => !levelDone(progress, system, i));
  return next < 0 ? DRILL_PATH[system].length - 1 : next;
}

export function recordClean(progress: PathProgress, system: PathSystem, command: string): PathProgress {
  const count = Math.min(CLEAN_GOAL, clean(progress, system, command) + 1);
  return { ...progress, [system]: { ...progress[system], [command]: count } };
}

/** Dans l'ordre du palier : d'abord ce qui a été le moins réussi, jamais deux fois de suite la même. */
export function nextPathCard(system: PathSystem, level: number, progress: PathProgress, last?: string): DrillCard | undefined {
  const cards = pathCards(system, level);
  if (levelDone(progress, system, level)) return cards[(cards.findIndex((c) => c.command === last) + 1) % cards.length]; // révision
  const others = cards.filter((c) => c.command !== last);
  const least = Math.min(...others.map((c) => clean(progress, system, c.command)));
  const after = cards.findIndex((c) => c.command === last);
  const due = others.filter((c) => clean(progress, system, c.command) === least);
  return due.find((c) => cards.indexOf(c) > after) ?? due[0];
}

/** Lit une sauvegarde ; tout ce qui n'est pas reconnu est ignoré. */
export function parseProgress(raw: string | null): PathProgress {
  const out: PathProgress = {};
  try {
    const saved = JSON.parse(raw ?? '{}') as Record<string, Record<string, unknown>> | null;
    for (const system of PATH_SYSTEMS) {
      const commands = new Set(DRILL_PATH[system].flatMap((l) => l.cards.map(([command]) => command)));
      const entries = Object.entries(saved?.[system] ?? {}).filter((e): e is [string, number] =>
        commands.has(e[0]) && Number.isInteger(e[1]) && (e[1] as number) > 0);
      if (entries.length) out[system] = Object.fromEntries(entries.map(([c, n]) => [c, Math.min(CLEAN_GOAL, n)]));
    }
  } catch { /* sauvegarde illisible : on repart du début */ }
  return out;
}
