// Échelle unique des personnages du monde (joueurs, PNJ, monstres). Module PUR.
// Chaque planche laisse plus ou moins de vide dans ses cases : caler la CASE sur une
// hauteur fixe donnait des tailles différentes. On cale ici le CORPS dessiné.
// Les tailles du mobilier suivent la même référence : tools/echelle_monde.py.

/** Hauteur affichée d'un personnage debout, en pixels du monde (tuiles de 32 px). */
export const ACTOR_H = 70;

/** Hauteur mesurée du corps debout de face dans la case de la planche source. */
const BODY_H: Readonly<Record<string, number>> = {
  avatar_chibi: 190,
  tux_mage_world: 180,
  tux_world: 165,
  linus_world: 230,
  clippy_world: 152,
  bsod_world: 152,
  explorer_world: 168,
  gates_world: 157,
  stallman_world: 204,
  cortana_world: 176,
  pnj_salon: 234,
};

/** Taille d'affichage de la case entière. Les planches joueurs 96×104 (corps ≈ 70 px) sortent à l'échelle 1. */
export function actorFrameSize(sheet: { name: string; frameW: number; frameH: number }): { w: number; h: number } {
  const body = BODY_H[sheet.name] ?? (sheet.frameH === 104 ? ACTOR_H : sheet.frameH * 0.8);
  const scale = ACTOR_H / body;
  return { w: Math.round(sheet.frameW * scale), h: Math.round(sheet.frameH * scale) };
}
