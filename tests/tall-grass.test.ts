import express from 'express';
import { mkdtempSync, readFileSync, rmSync } from 'node:fs';
import type { AddressInfo } from 'node:net';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { describe, expect, it } from 'vitest';
import { loadMap } from '../server/world/mapData.ts';
import type { StoredUser } from '../server/store/users.ts';
import { startFood, withRpgHp } from '../src/shared/world/food.ts';
import { FRESH_WALK, grassAt, QUIET_STEPS, readGrass, walkGrass, WILD, WILD_REST_MS, WILD_SAFE_HP } from '../src/shared/world/tallGrass.ts';

const ROUTES = ['route_nord', 'route_est', 'route_sud', 'route_ouest'];

describe('hautes herbes', () => {
  it('chaque route a ses zones, hors des chemins, des portes et des obstacles', () => {
    const ids: string[] = [], bloquees: string[] = [];
    for (const room of ROUTES) {
      const map = loadMap(room);
      const zones = map.grass ?? [];
      expect(zones.length, room).toBeGreaterThanOrEqual(3);
      zones.forEach((z, i) => {
        ids.push(z.id);
        expect([z.x, z.y, z.w, z.h].every(v => v % 32 === 0), z.id).toBe(true);
        const libre = (r: { x: number; y: number; w: number; h: number }) => r.x >= z.x + z.w || r.x + r.w <= z.x || r.y >= z.y + z.h || r.y + r.h <= z.y;
        expect(libre({ x: 19 * 32, y: 0, w: 96, h: map.height * 32 }), z.id + ' / chemin vertical').toBe(true);
        expect(libre({ x: 0, y: 13 * 32, w: map.width * 32, h: 96 }), z.id + ' / chemin horizontal').toBe(true);
        for (const d of map.doors) expect(libre(d.rect), z.id + ' / porte').toBe(true);
        for (const s of map.spawns) expect(grassAt([z], s), z.id + ' / arrivée').toBeUndefined();
        for (const autre of zones.slice(i + 1)) expect(libre(autre), z.id + ' / ' + autre.id).toBe(true);
        for (let y = z.y / 32; y < (z.y + z.h) / 32; y++) for (let x = z.x / 32; x < (z.x + z.w) / 32; x++) {
          if (map.collision[y * map.width + x]) bloquees.push(`${z.id} ${x},${y}`);
        }
      });
    }
    expect(bloquees).toEqual([]);
    expect(new Set(ids).size).toBe(ids.length);
  });

  it('chaque créature est dessinée et vit quelque part', () => {
    const planche = JSON.parse(readFileSync('public/assets/sprites/rpg_creatures/rpg_creatures.json', 'utf8'));
    const vues = new Set(ROUTES.flatMap(r => loadMap(r).grass!.flatMap(z => z.creatures)));
    for (const c of Object.values(WILD)) {
      expect(planche.tags[c.skin], c.id).toBeDefined();
      expect(vues.has(c.id), c.id).toBe(true);
    }
  });

  it('une zone mal remplie est ignorée', () => {
    const o = { type: 'tall_grass', x: 0, y: 0, width: 32, height: 32 };
    expect(readGrass(o, { grassId: 'a', creatures: 'botnet,constructor' })?.creatures).toEqual(['botnet']);
    expect(readGrass(o, { grassId: 'a', creatures: 'inconnue' })).toBeNull();
    expect(readGrass(o, { creatures: 'botnet' })).toBeNull();
  });

  it('quelques pas tranquilles, puis une rencontre selon le hasard', () => {
    let walk = FRESH_WALK;
    for (let i = 0; i < QUIET_STEPS; i++) {
      const r = walkGrass(walk, 32, () => 0);
      expect(r.met).toBe(false);
      walk = r.walk;
    }
    expect(walkGrass(walk, 32, () => 0.99).met).toBe(false);
    expect(walkGrass(walk, 32, () => 0)).toEqual({ walk: FRESH_WALK, met: true });
    expect(walkGrass(walk, 5, () => 0).met).toBe(false);
  });
});

it('le serveur vérifie la position, choisit la créature et paie une seule fois', async () => {
  // Le dossier de données est lu au chargement des modules : l'isoler avant de les importer.
  const dir = mkdtempSync(join(tmpdir(), 'kk-herbes-'));
  process.env.DATA_DIR = dir;
  process.env.SESSION_SECRET = 'test-local-herbes';
  const users = await import('../server/store/users.ts');
  const { getWorld } = await import('../server/world/world.ts');
  const { registerHuntRoutes } = await import('../server/http/hunt.ts');
  users.initUsers();
  let clock = 1_000_000;
  const user = {
    id: 'herbe', username: 'herbe', passwordHash: '', createdAt: 0, avatarId: 'tux' as const, title: '', bio: '', color: '#fff',
    preferredShell: 'linux' as const, wins: 0, losses: 0, commandsRun: 0, huntWinsAt: {},
  } as StoredUser;
  users.getUsers().push(user);
  const token = users.signToken(user.id);
  const world = getWorld();
  const zone = world.mapOf('route_sud').grass![0];
  const p = world.addPlayer({ id: user.id, name: user.id, avatar: 'tux', color: '#fff', title: '' }, 'route_sud', clock);
  const app = express();
  app.use(express.json());
  registerHuntRoutes(app, () => clock, () => 0);
  const server = app.listen(0, '127.0.0.1');
  await new Promise<void>(resolve => server.once('listening', resolve));
  const url = `http://127.0.0.1:${(server.address() as AddressInfo).port}/api/hunt`;
  const hunt = async (body: object) => {
    const r = await fetch(url, { method: 'POST', body: JSON.stringify(body), headers: { Authorization: 'Bearer ' + token, 'Content-Type': 'application/json' } });
    return { status: r.status, data: await r.json() };
  };
  const wild = { kind: 'wild', grass: zone.id };
  try {
    Object.assign(p, { x: 640, y: 448 });
    expect((await hunt(wild)).status).toBe(409); // sur le chemin
    Object.assign(p, { x: zone.x + 40, y: zone.y + 40 });
    expect((await hunt({ ...wild, monster: 'botnet' })).status).toBe(400); // la créature ne se choisit pas
    user.food = withRpgHp(startFood(), WILD_SAFE_HP);
    expect((await hunt(wild)).status).toBe(409); // trop faible : tranquille
    user.food = startFood();

    const first = await hunt(wild);
    expect(first.status).toBe(200);
    expect(first.data.monster).toBe(zone.creatures[0]);
    const battle = first.data.battle.battleId;
    expect((await hunt(wild)).data.battle.battleId).toBe(battle); // réponse perdue : même combat

    let last = first;
    for (let i = 0; i < 80 && !last.data.outcome; i++) {
      clock += 1_500;
      last = await hunt({ kind: 'exec', battle, text: 'ps aux | grep ssh | sort | head -5' });
      if (last.status !== 200) last = await hunt({ kind: 'poll', battle });
    }
    expect(last.data.outcome).toBe('won');
    const reward = WILD[zone.creatures[0]].reward;
    expect(last.data.reward).toBe(reward);
    expect(user.food!.credits).toBe(startFood().credits + reward);
    await hunt({ kind: 'poll', battle });
    expect(user.food!.credits).toBe(startFood().credits + reward);
    expect(user.gradeProgress?.kills).toEqual({ 'fantome-bsod': 0, 'golem-rouille': 0 });

    expect((await hunt(wild)).status).toBe(409); // répit
    clock += WILD_REST_MS;
    user.food = startFood();
    const next = await hunt(wild);
    expect(next.data.monster).toBe(zone.creatures[1]); // la première récupère encore
    await hunt({ kind: 'leave', battle: next.data.battle.battleId });
  } finally {
    users.getUsers().splice(users.getUsers().indexOf(user), 1);
    await new Promise<void>(resolve => server.close(() => resolve()));
    rmSync(dir, { recursive: true, force: true });
  }
});
