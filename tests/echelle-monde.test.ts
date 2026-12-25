// Une seule échelle dans tout le monde : un joueur debout mesure ACTOR_H (70 px).
import { describe, expect, it } from 'vitest';
import fs from 'node:fs';
import path from 'node:path';
import { parseTmj } from '../src/shared/world/tmj.ts';
import { ACTOR_H, actorFrameSize } from '../src/shared/world/actorScale.ts';
import { PLAYER_AVATARS } from '../src/shared/playerAvatars.ts';
import { ROUTE_MONSTERS } from '../src/shared/world/hunt.ts';

const ASSETS = path.join(process.cwd(), 'public/assets');
const manifest = (n: string) => JSON.parse(fs.readFileSync(path.join(ASSETS, 'sprites', n, n + '.json'), 'utf8'));
const REFAITES = ['hall', 'linux_lab', 'temple_linux', 'temple_windows', 'cathedrale_linux', 'cathedrale_windows', 'arena', 'sanctuaire'];
const decors = (room: string) => parseTmj(JSON.parse(fs.readFileSync(path.join(ASSETS, 'maps', room + '.tmj'), 'utf8')))
  .objects.filter(o => o.type === 'decor' && o.properties.renderCrop)
  .map(o => {
    const [, , w, h] = String(o.properties.renderCrop).split(',').map(Number);
    return { id: `${o.properties.sheet}/${o.properties.tag}`, h: h * Number(o.properties.renderWidth) / w };
  });

describe('échelle du monde', () => {
  it('les planches joueurs 96×104 sont affichées pixel pour pixel', () => {
    for (const a of PLAYER_AVATARS.filter(a => a.id !== 'chibi')) {
      expect(actorFrameSize(manifest(a.sheet)), a.id).toEqual({ w: 96, h: 104 });
    }
  });
  it('PNJ, maîtres et chibi ont une case proche de celle des joueurs', () => {
    for (const n of ['avatar_chibi', 'tux_mage_world', 'linus_world', 'clippy_world', 'pnj_salon', ...Object.values(ROUTE_MONSTERS).map(m => m.sheet)]) {
      const m = manifest(n);
      expect(m.name, n).toBe(n);
      expect(actorFrameSize(m).h, n).toBeGreaterThanOrEqual(ACTOR_H);
      expect(actorFrameSize(m).h, n).toBeLessThanOrEqual(120);
    }
  });
  it('chaque objet des salles refaites est cadré et garde la même taille partout', () => {
    const vus = new Map<string, number>();
    for (const room of REFAITES) {
      const liste = decors(room);
      expect(liste.length, room).toBeGreaterThan(10);
      for (const d of liste) {
        expect(d.h, `${room} ${d.id}`).toBeGreaterThan(12);
        expect(d.h, `${room} ${d.id}`).toBeLessThan(ACTOR_H * 3);
        if (vus.has(d.id)) expect(Math.abs(d.h - vus.get(d.id)!), `${room} ${d.id}`).toBeLessThan(1);
        vus.set(d.id, d.h);
      }
    }
  });
  it('la planche props_cathedrale_or (jeu de tuiles) ne sert plus de mobilier', () => {
    for (const room of REFAITES) expect(decors(room).some(d => d.id.startsWith('props_cathedrale_or/')), room).toBe(false);
  });
});
