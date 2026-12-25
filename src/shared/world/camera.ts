// Cadrage du monde sur un axe. Module PUR, partagé par le rendu et le clic sur un joueur.

/** Bord gauche (ou haut) de la vue : suit le joueur sans sortir de la carte ; une petite salle est centrée. */
export function cameraStart(worldSize: number, viewSize: number, center: number): number {
  if (worldSize <= viewSize) return (worldSize - viewSize) / 2;
  return Math.max(0, Math.min(worldSize - viewSize, center - viewSize / 2));
}
