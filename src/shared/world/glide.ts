// Lissage des positions reçues du serveur (10 par seconde) pour un affichage à 60 images. Module PUR.

/** Au-delà, ce n'est pas de la marche (porte, correction) : on place sans glisser. */
export const GLIDE_SNAP_PX = 96;
const GLIDE_PER_SEC = 12;

/** Rapproche la position affichée de la position reçue. */
export function glide(shown: { x: number; y: number } | undefined, target: { x: number; y: number }, dt: number): { x: number; y: number } {
  if (!shown) return { x: target.x, y: target.y };
  const dx = target.x - shown.x, dy = target.y - shown.y;
  const gap = Math.hypot(dx, dy);
  if (gap > GLIDE_SNAP_PX || gap < 0.5) return { x: target.x, y: target.y };
  const k = 1 - Math.exp(-GLIDE_PER_SEC * dt);
  return { x: shown.x + dx * k, y: shown.y + dy * k };
}
