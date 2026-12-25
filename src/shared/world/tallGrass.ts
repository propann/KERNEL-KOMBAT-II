// Hautes herbes des routes : zones, créatures sauvages et hasard des rencontres. Module PUR.
// Le client dit seulement « j'ai marché dans cette herbe » ; le serveur vérifie la position et choisit la créature.
import { ROUTE_CREATURES } from '../bestiary';
import { RPG_MAX_HP } from './food';
import type { ShellPack } from '../../types/game';

export type WildId = typeof ROUTE_CREATURES[number]['id'];
const WILD_RULES: Record<WildId, { shell: ShellPack; reward: number }> = {
  'fork-bomb': { shell: 'linux', reward: 5 },
  'spyware': { shell: 'windows', reward: 6 },
  'buffer-overflow': { shell: 'windows', reward: 7 },
  'rootkit-stealth': { shell: 'linux', reward: 8 },
  'cron-demon': { shell: 'linux', reward: 10 },
  'botnet': { shell: 'windows', reward: 12 },
};
export interface WildCreature { id: WildId; name: string; fighter: typeof ROUTE_CREATURES[number]['fighterId']; skin: string; shell: ShellPack; reward: number }
export const WILD: Readonly<Record<WildId, WildCreature>> = Object.fromEntries(ROUTE_CREATURES.map((c) =>
  [c.id, { id: c.id, name: c.name, fighter: c.fighterId, skin: c.artTag, ...WILD_RULES[c.id] }])) as Record<WildId, WildCreature>;

export function isWildId(value: unknown): value is WildId {
  return typeof value === 'string' && Object.hasOwn(WILD, value);
}

export interface GrassZone { id: string; x: number; y: number; w: number; h: number; creatures: WildId[] }

export function readGrass(o: { type?: string; x: number; y: number; width?: number; height?: number }, props: Record<string, unknown>): GrassZone | null {
  if (o.type !== 'tall_grass' || typeof props.grassId !== 'string' || !/^[a-z0-9-]{1,48}$/.test(props.grassId)) return null;
  const creatures = String(props.creatures ?? '').split(',').filter(isWildId);
  if (!creatures.length || !o.width || !o.height) return null;
  return { id: props.grassId, x: o.x, y: o.y, w: o.width, h: o.height, creatures };
}

/** `slack` : tolérance du serveur, dont la position a un peu de retard. */
export function grassAt(zones: readonly GrassZone[], p: { x: number; y: number }, slack = 0): GrassZone | undefined {
  return zones.find((z) => p.x >= z.x - slack && p.x < z.x + z.w + slack && p.y > z.y - slack && p.y <= z.y + z.h + slack);
}

export const GRASS_SLACK = 24;
/** Répit du serveur entre deux rencontres d'un même joueur. */
export const WILD_REST_MS = 8_000;
/** À la moitié de la vie ou en dessous, les créatures laissent passer : un seul bon coup peut en coûter vingt. */
export const WILD_SAFE_HP = RPG_MAX_HP / 2;

const STEP_PX = 32;
/** Pas toujours tranquilles après être entré dans l'herbe ou après une rencontre. */
export const QUIET_STEPS = 4;
export const STEP_CHANCE = 0.14;
export interface GrassWalk { px: number; steps: number }
export const FRESH_WALK: GrassWalk = { px: 0, steps: 0 };

/** Avance de `px` dans l'herbe. `met` : ce pas déclenche une rencontre. */
export function walkGrass(walk: GrassWalk, px: number, rand: () => number): { walk: GrassWalk; met: boolean } {
  const total = walk.px + px;
  if (total < STEP_PX) return { walk: { ...walk, px: total }, met: false };
  const steps = walk.steps + 1;
  if (steps > QUIET_STEPS && rand() < STEP_CHANCE) return { walk: FRESH_WALK, met: true };
  return { walk: { px: total - STEP_PX, steps }, met: false };
}
