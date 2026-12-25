import { cameraStart } from '../../shared/world/camera.ts';

/** Joueur dessiné sous un clic, ou `null`. Même cadrage que la boucle de rendu de WorldView. */
export function pickPlayer<P extends { x: number; y: number }>(click: { x: number; y: number }, view: {
  /** Rectangle du canvas à l'écran, puis sa taille interne. */
  box: { left: number; top: number; width: number; height: number };
  canvas: { width: number; height: number };
  world: { width: number; height: number };
  center: { x: number; y: number };
  playerHeight: number;
}, players: Iterable<P>): P | null {
  const { box, canvas, world, center, playerHeight } = view;
  if (!box.width || !box.height) return null;
  const x = (click.x - box.left) * canvas.width / box.width + cameraStart(world.width, canvas.width, center.x);
  const y = (click.y - box.top) * canvas.height / box.height + cameraStart(world.height, canvas.height, center.y);
  let picked: P | null = null;
  for (const player of players) {
    // Les pieds sont en (x, y) ; le nom est écrit juste au-dessus de la tête.
    if (Math.abs(x - player.x) > playerHeight / 3 || y > player.y + 6 || y < player.y - playerHeight - 18) continue;
    if (!picked || player.y > picked.y) picked = player; // le plus bas à l'écran est dessiné devant
  }
  return picked;
}
