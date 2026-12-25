// Hautes herbes : deux rangs de touffes par tuile, triés en profondeur avec les personnages (seuls les pieds disparaissent).
import { drawSpriteFrame, type loadSpriteSheet } from '../../engine/spriteManifestLoader';
import type { GrassZone } from '../../shared/world/tallGrass';

export const GRASS_SHEET = 'hautes_herbes';
export interface Tuft { x: number; y: number; frame: number }

export function grassTufts(zones: readonly GrassZone[]): Tuft[] {
  const tufts: Tuft[] = [];
  for (const z of zones) {
    for (let y = z.y + 16; y <= z.y + z.h; y += 16) {
      for (let x = z.x; x < z.x + z.w; x += 32) tufts.push({ x, y, frame: (x / 32 + (y >> 5)) % 2 + (y / 16 % 2) * 2 });
    }
  }
  return tufts;
}

type Walker = { x: number; y: number; anim: string };
export function drawTuft(ctx: CanvasRenderingContext2D, sheet: Awaited<ReturnType<typeof loadSpriteSheet>> | undefined, t: Tuft, walkers: readonly Walker[], now: number) {
  if (!sheet) return;
  const brushed = walkers.some(p => p.anim !== 'idle' && Math.abs(p.x - t.x - 16) < 24 && Math.abs(p.y - t.y + 6) < 14);
  const sway = brushed ? Math.round(Math.sin(now / 60 + t.x) * 2) : 0;
  const { frameW, frameH } = sheet.manifest;
  drawSpriteFrame(ctx, sheet, t.frame, t.x + sway, t.y - frameH, frameW, frameH);
}
