// Ronde des créatures sauvages. Module PUR : le temps est fourni par l'appelant.
// Le serveur et tous les clients calculent la même position à partir de l'heure du serveur :
// aucun message réseau, et la créature attaquée est bien celle qu'on voit.

/** Marge entre l'affichage (horloge estimée) et la position calculée par le serveur. */
export const ROAM_SLACK = 16;
const SPEED = 36; // px/s
const REST_MS = 1500;
/** Points de la ronde autour du point de départ ; jamais plus loin que la portée d'interaction. */
const ROUTE = [[0, 0], [48, 0], [48, 24], [0, 24], [-48, 24], [-48, 0]] as const;
const LEGS = ROUTE.map(([x, y], i) => {
  const [toX, toY] = ROUTE[(i + 1) % ROUTE.length];
  return { x, y, dx: toX - x, dy: toY - y, walkMs: Math.hypot(toX - x, toY - y) / SPEED * 1000 };
});
const LOOP_MS = LEGS.reduce((sum, leg) => sum + leg.walkMs + REST_MS, 0);

export interface Roaming { x: number; y: number; dir: 'up' | 'down' | 'left' | 'right'; walking: boolean }

export function roamAt(home: { id: string; x: number; y: number }, timeMs: number): Roaming {
  let seed = 0;
  for (const char of home.id) seed = (seed * 31 + char.charCodeAt(0)) % 100_003; // chacune son rythme
  let t = (timeMs + seed * 97) % LOOP_MS;
  for (const leg of LEGS) {
    const dir = Math.abs(leg.dx) > Math.abs(leg.dy) ? (leg.dx > 0 ? 'right' : 'left') : (leg.dy > 0 ? 'down' : 'up');
    if (t < leg.walkMs) {
      const k = t / leg.walkMs;
      return { x: home.x + leg.x + leg.dx * k, y: home.y + leg.y + leg.dy * k, dir, walking: true };
    }
    t -= leg.walkMs;
    if (t < REST_MS) return { x: home.x + leg.x + leg.dx, y: home.y + leg.y + leg.dy, dir: 'down', walking: false };
    t -= REST_MS;
  }
  return { x: home.x, y: home.y, dir: 'down', walking: false };
}
