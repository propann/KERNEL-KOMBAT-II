// Loader runtime des manifestes de sprites (public/assets/sprites/<name>/).
// Partie DOM : fetch du JSON + chargement de l'image + drawImage d'une frame.
import { frameAt, parseManifest, type SpriteManifest } from '../shared/spritesManifest.ts';

type LoadedSheet = { manifest: SpriteManifest; image: HTMLImageElement };

/** Délai avant de redemander une planche en échec. */
export const SHEET_RETRY_MS = 3000;
const cache = new Map<string, Promise<LoadedSheet>>();

/**
 * Charge (et met en cache) le manifeste + la planche d'un perso.
 * La promesse est gardée dès la demande : les boucles de rendu appellent cette fonction à chaque
 * image, et sans cela chaque planche en cours de chargement repartait 60 fois par seconde.
 */
export function loadSpriteSheet(name: string): Promise<LoadedSheet> {
  const hit = cache.get(name);
  if (hit) return hit;
  const request = fetchSpriteSheet(name);
  cache.set(name, request);
  request.catch(() => { setTimeout(() => cache.delete(name), SHEET_RETRY_MS); });
  return request;
}

async function fetchSpriteSheet(name: string): Promise<LoadedSheet> {
  const base = `/assets/sprites/${name}`;
  const res = await fetch(`${base}/${name}.json`);
  if (!res.ok) throw new Error(`Manifeste introuvable: ${base}/${name}.json`);
  const manifest = parseManifest(await res.json());
  const image = await new Promise<HTMLImageElement>((resolve, reject) => {
    const img = new Image();
    img.onload = () => resolve(img);
    img.onerror = () => reject(new Error(`Planche introuvable: ${base}/${manifest.image}`));
    img.src = `${base}/${manifest.image}`;
  });
  return { manifest, image };
}

export type SpriteCrop = [x: number, y: number, width: number, height: number];

/** Dessine la frame i de la planche dans le canvas (taille destination dw x dh). */
export function drawSpriteFrame(
  ctx: CanvasRenderingContext2D,
  sheet: { manifest: SpriteManifest; image: HTMLImageElement },
  i: number,
  dx: number,
  dy: number,
  dw: number,
  dh: number,
  crop?: SpriteCrop
): void {
  const f = frameAt(sheet.manifest, i);
  const [x, y, w, h] = crop && crop[0] >= 0 && crop[1] >= 0 && crop[2] > 0 && crop[3] > 0
    && crop[0] + crop[2] <= f.w && crop[1] + crop[3] <= f.h ? crop : [0, 0, f.w, f.h];
  // Forte réduction (planches 256 px affichées à 60 px) : sans lissage, un pixel sur quatre
  // est gardé au hasard et les contours grouillent. À l'échelle 1 et au-delà, pixels nets.
  ctx.imageSmoothingEnabled = dw < w * 0.75;
  if (ctx.imageSmoothingEnabled) ctx.imageSmoothingQuality = 'high';
  ctx.drawImage(sheet.image, f.x + x, f.y + y, w, h, dx, dy, dw, dh);
  ctx.imageSmoothingEnabled = false;
}
