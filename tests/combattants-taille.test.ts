// Planches d'arène : chaque pose est entière, bien numérotée et à la même taille.
import fs from 'node:fs';
import path from 'node:path';
import { describe, expect, it } from 'vitest';
import { FIGHTER_FRAME_H, FIGHTER_FRAME_W, FIGHTER_FEET_Y, FIGHTER_MIN_GAP, FIGHTER_SCALE, FIGHTER_THUMB_CROP, fighterSpread, viewHeight } from '../src/engine/fighterAtlas';
import { FIGHTER_MANIFEST_SHEET } from '../src/engine/spriteSheetLoader';
import { CANVAS_H, GROUND_Y } from '../src/engine/pixelArtRenderer';
import { parseManifest, tagFrames } from '../src/shared/spritesManifest';

const DIR = path.resolve(__dirname, '../public/assets/sprites');

describe('combattants de l’arène', () => {
  it('les 12 planches donnent à chaque pose sa propre rangée', () => {
    const noms = Object.values(FIGHTER_MANIFEST_SHEET);
    expect(noms).toHaveLength(12);
    for (const nom of noms) {
      const m = parseManifest(JSON.parse(fs.readFileSync(path.join(DIR, nom!, `${nom}.json`), 'utf-8')));
      expect([m.frameW, m.frameH], nom).toEqual([FIGHTER_FRAME_W, FIGHTER_FRAME_H]);
      ['idle', 'jab', 'attack', 'shield', 'hit', 'ko', 'victory'].forEach((tag, rangee) => {
        const frames = tagFrames(m, tag);
        expect(frames.length, `${nom} ${tag}`).toBeGreaterThan(0);
        frames.forEach((f, col) => expect([f.x, f.y], `${nom} ${tag} ${col}`).toEqual([col * m.frameW, rangee * m.frameH]));
      });
    }
  });

  it('un combattant debout occupe environ 70 % de la scène sans en sortir', () => {
    const h = 150 * FIGHTER_SCALE;
    expect(h / CANVAS_H).toBeGreaterThan(0.65);
    expect(GROUND_Y - FIGHTER_FEET_Y * FIGHTER_SCALE).toBeGreaterThanOrEqual(-6);
  });

  it('les écarte à l’affichage seulement quand ils sont trop proches', () => {
    expect(fighterSpread(126, 354)).toBe(0);
    const d = fighterSpread(208, 272);
    expect(272 + d - (208 - d)).toBe(FIGHTER_MIN_GAP);
  });

  it('les effets partent du sol et la vignette tient dans la case', () => {
    expect(viewHeight(GROUND_Y, GROUND_Y)).toBe(GROUND_Y);
    expect(viewHeight(GROUND_Y - 50, GROUND_Y)).toBe(GROUND_Y - 70);
    const [x, y, w, h] = FIGHTER_THUMB_CROP;
    expect(x + w).toBeLessThanOrEqual(FIGHTER_FRAME_W);
    expect(y + h).toBeLessThanOrEqual(FIGHTER_FRAME_H);
  });
});
