// Fluidité du monde : une seule demande par planche, cadrage, lissage, réseau qui livre par paquets.
import { describe, expect, it } from 'vitest';
import { loadSpriteSheet } from '../src/engine/spriteManifestLoader.ts';
import { cameraStart } from '../src/shared/world/camera.ts';
import { glide, GLIDE_SNAP_PX } from '../src/shared/world/glide.ts';
import { isBlockedPx, loadAllMaps } from '../server/world/mapData.ts';
import { MOVE_CREDIT_MAX, SPEED_TOLERANCE, WALK_SPEED, World } from '../server/world/world.ts';

const ID = 'usr_aaaaaaaaaaaaaaaa';

/** Joueur du hall posé au début d'une ligne droite libre de `length` px vers la droite. */
function walker(length: number) {
  const w = new World(loadAllMaps());
  const p = w.addPlayer({ id: ID, name: ID, avatar: 'linus', color: '#fff', title: 't' }, 'hall', 0);
  const map = w.mapOf('hall');
  for (let y = 48; y < map.height * map.tileH - 48; y += 16) {
    for (let x = 48; x + length < map.width * map.tileW - 48; x += 16) {
      let free = true;
      for (let d = -12; d <= length + 12 && free; d += 4) free = [-12, 0, 12].every((dy) => !isBlockedPx(map, x + d, y + dy));
      if (free) { p.x = x; p.y = y; return { w, p }; }
    }
  }
  throw new Error('pas de ligne droite libre dans le hall');
}

describe('chargement des planches', () => {
  it('cent demandes pendant le chargement ne font qu’une requête', async () => {
    const before = { fetch: globalThis.fetch, Image: (globalThis as { Image?: unknown }).Image };
    let calls = 0;
    globalThis.fetch = (async () => {
      calls++;
      return { ok: true, json: async () => ({ name: 'test', image: 'sheet.png', frameW: 1, frameH: 1, cols: 1, rows: 1, frames: [{ i: 0, x: 0, y: 0, w: 1, h: 1 }], tags: {} }) };
    }) as unknown as typeof fetch;
    (globalThis as { Image?: unknown }).Image = class { onload?: () => void; set src(_: string) { queueMicrotask(() => this.onload?.()); } };
    try {
      const sheets = await Promise.all(Array.from({ length: 100 }, () => loadSpriteSheet('test_unique')));
      expect(calls).toBe(1);
      expect(new Set(sheets).size).toBe(1);
    } finally {
      globalThis.fetch = before.fetch;
      (globalThis as { Image?: unknown }).Image = before.Image;
    }
  });

  it('une planche absente n’est pas redemandée à chaque image', async () => {
    const before = globalThis.fetch;
    let calls = 0;
    globalThis.fetch = (async () => { calls++; return { ok: false }; }) as unknown as typeof fetch;
    try {
      for (let i = 0; i < 20; i++) await loadSpriteSheet('test_absente').catch(() => {});
      expect(calls).toBe(1);
    } finally { globalThis.fetch = before; }
  });
});

describe('cadrage', () => {
  it('centre une petite salle et borne une grande carte', () => {
    expect(cameraStart(768, 960, 100)).toBe(-96);
    expect(cameraStart(2000, 960, 100)).toBe(0);
    expect(cameraStart(2000, 960, 1000)).toBe(520);
    expect(cameraStart(2000, 960, 1990)).toBe(1040);
  });
});

describe('lissage des autres joueurs', () => {
  it('avance vers la cible sans la dépasser, et saute après une porte', () => {
    expect(glide(undefined, { x: 5, y: 6 }, 0.016)).toEqual({ x: 5, y: 6 });
    let pos = { x: 0, y: 0 };
    for (let i = 0; i < 60; i++) {
      const next = glide(pos, { x: 20, y: 0 }, 1 / 60);
      expect(next.x).toBeGreaterThanOrEqual(pos.x);
      expect(next.x).toBeLessThanOrEqual(20);
      pos = next;
    }
    expect(pos.x).toBe(20);
    expect(glide({ x: 0, y: 0 }, { x: GLIDE_SNAP_PX + 1, y: 0 }, 0.016).x).toBe(GLIDE_SNAP_PX + 1);
  });
});

describe('déplacements reçus par paquets', () => {
  it('quatre pas normaux arrivés ensemble sont acceptés', () => {
    const { w, p } = walker(60);
    const start = p.x;
    w.movePlayer(ID, start, p.y, 'right', false, 1000);
    p.moveCredit = 0;
    for (let i = 1; i <= 4; i++) {
      // 4 envois espacés de 66 ms, retenus par le réseau puis livrés à 1 ms d'écart
      expect(w.movePlayer(ID, start + i * 6, p.y, 'right', false, 1264 + i).status).toBe('ok');
    }
    expect(p.x).toBe(start + 24);
  });

  it('la réserve ne permet pas de courir plus vite que la tolérance', () => {
    const { w, p } = walker(400);
    const start = p.x;
    w.movePlayer(ID, start, p.y, 'right', false, 1000);
    for (let now = 1010; now <= 3000; now += 10) w.movePlayer(ID, p.x + 4, p.y, 'right', false, now);
    expect(p.x - start).toBeLessThanOrEqual(WALK_SPEED * SPEED_TOLERANCE * 2 + MOVE_CREDIT_MAX + 4);
  });
});
