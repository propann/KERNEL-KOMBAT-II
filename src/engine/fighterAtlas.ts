// Géométrie des planches d'arène (tools/build_fighter_poses.py) et taille des combattants à l'écran.
// Affichage seulement : règles, dégâts, projectiles et IA gardent leurs coordonnées.
import type { SpriteCrop } from './spriteManifestLoader.ts';

/** Case large : le bras ou l'effet d'une attaque déborde devant sans rapetisser le corps. */
export const FIGHTER_FRAME_W = 352;
export const FIGHTER_FRAME_H = 192;
export const FIGHTER_CENTER_X = 128;
export const FIGHTER_FEET_Y = 184;

/** Un corps debout fait ~150 px dans la planche, ~172 px sur les 240 de la scène. */
export const FIGHTER_SCALE = 1.15;

/** Agrandissement de ce qui était calé sur les anciens combattants : aura, ombre, vapeur, secours. */
export const FIGHTER_VIEW = 1.4;

/** Écart minimal affiché entre les deux combattants, pour qu'ils ne se recouvrent pas. */
export const FIGHTER_MIN_GAP = 165;

/** Vignette carrée centrée sur le personnage, hors arène (Dex, repères de l'Expédition). */
export const FIGHTER_THUMB_CROP: SpriteCrop = [32, 0, 192, 192];

/** Décalage d'affichage à appliquer à gauche (−) et à droite (+) quand ils sont trop proches. */
export function fighterSpread(p1x: number, p2x: number): number {
  return Math.max(0, (FIGHTER_MIN_GAP - Math.abs(p2x - p1x)) / 2);
}

/** Hauteur d'un effet, mesurée depuis le sol, mise à la taille des combattants. */
export function viewHeight(y: number, groundY: number): number {
  return groundY + (y - groundY) * FIGHTER_VIEW;
}
