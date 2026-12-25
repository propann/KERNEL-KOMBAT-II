import { expect, it } from 'vitest';
import fs from 'node:fs';
import path from 'node:path';
import { World } from '../server/world/world.ts';
import { loadMap, loadAllMaps, isTileBlockedPx } from '../server/world/mapData.ts';
import { parseTmj, parseTsj, clientCollision, clientWalkable } from '../src/shared/world/tmj.ts';

const dir = path.join(process.cwd(), 'public/assets/maps');
const map = parseTmj(JSON.parse(fs.readFileSync(path.join(dir, 'central_hall.tmj'), 'utf8')));
const tsj = parseTsj(JSON.parse(fs.readFileSync(path.join(dir, map.tilesetSources[0].source), 'utf8')));
const collision = clientCollision(map, tsj.collides);

it('Root Café : le client et le serveur utilisent les mêmes obstacles', () => {
  const server = loadMap('central_hall');
  expect(collision).toEqual(server.collision);
  expect(map.furniture).toEqual(server.furniture);
  const props = ['canape', 'comptoir', 'arcade_double', 'distributeur', 'table_basse'];
  for (const tag of props) {
    for (const o of map.objects.filter(o => o.properties.tag === tag)) {
      expect(clientWalkable(map, collision, o.x, o.y - 20), tag).toBe(false);
    }
  }
  for (const o of map.objects.filter(o => ['spawn', 'seat', 'npc', 'food_shop'].includes(o.type))) {
    expect(clientWalkable(map, collision, o.x, o.y), String(o.properties.tableId ?? o.properties.spawnId ?? o.properties.npcId)).toBe(true);
  }
  // Passage principal du nord au sud, avec le rayon du joueur.
  for (let y = 16; y < map.height * 32; y += 16) expect(clientWalkable(map, collision, 592, y), String(y)).toBe(true);
});

it('le serveur refuse un saut à travers une table après une pause réseau', () => {
  const world = new World(loadAllMaps());
  const p = world.addPlayer({ id: 'salon-test', name: 'Test', avatar: 'tux', color: '#fff', title: '' }, 'central_hall', 0);
  p.x = 412; p.y = 496;
  expect(world.movePlayer(p.user.id, 412, 384, 'up', true, 2000).status).toBe('corrected');
});

it('le plan du café a des murs solides et tous les espaces praticables sont reliés', () => {
  const walls = map.layers.find(l => l.name === 'architecture')!;
  expect(walls.data.filter(Boolean).length).toBeGreaterThan(100);
  walls.data.forEach((gid, i) => { if (gid) expect(collision[i], 'mur '+i).toBe(1); });
  const start = 10 * map.width + 18;
  const visited = new Set([start]), queue = [start];
  for (let i = 0; i < queue.length; i++) {
    const cell = queue[i], x = cell % map.width, y = Math.floor(cell / map.width);
    for (const [dx,dy] of [[0,1],[0,-1],[1,0],[-1,0]]) {
      const col = x+dx, row = y+dy, next = row * map.width + col;
      if (col < 0 || col >= map.width || row < 0 || row >= map.height || visited.has(next)) continue;
      if (!clientWalkable(map, collision, col*32+16, row*32+16)) continue;
      visited.add(next); queue.push(next);
    }
  }
  expect(visited.size).toBe(collision.filter((_v, i) => clientWalkable(map, collision,
    (i % map.width) * 32 + 16, Math.floor(i / map.width) * 32 + 16)).length);
  expect(map.objects.filter(o => o.type === 'door')).toHaveLength(2);
});

it('le mobilier est cadré sur sa silhouette et la collision suit les emprises au sol', () => {
  const decor = map.objects.filter(o => o.type === 'decor');
  const byTag = (tag: string) => decor.filter(o => o.properties.tag === tag);
  expect(byTag('arcade_double').map(o => o.properties.renderWidth)).toEqual(Array(8).fill(128));
  expect(byTag('fauteuil_mur_gauche').map(o => o.properties.renderWidth)).toEqual([47]);
  expect(byTag('fauteuil_mur_droit').map(o => o.properties.renderWidth)).toEqual([47]);
  expect(byTag('lanterne_murale').map(o => o.properties.renderWidth)).toEqual([16, 16, 16, 16]);
  for (const o of decor) {
    const { sheet, tag, renderCrop, solidWidth, solidDepth } = o.properties;
    const spriteDir = path.join(process.cwd(), 'public/assets/sprites', String(sheet));
    const atlas = JSON.parse(fs.readFileSync(path.join(spriteDir, sheet + '.json'), 'utf8'));
    const f = atlas.frames[atlas.tags[tag as string].from];
    const [x, y, w, h] = String(renderCrop).split(',').map(Number);
    expect(x + w, String(tag)).toBeLessThanOrEqual(f.w);
    expect(y + h, String(tag)).toBeLessThanOrEqual(f.h);
    expect(w * h, String(tag)).toBeGreaterThan(0);
    if (!solidWidth || !solidDepth) continue;
    const footprint = { left: o.x - Number(solidWidth) / 2, right: o.x + Number(solidWidth) / 2,
      top: o.y - Number(solidDepth), bottom: o.y };
    expect(map.furniture, String(tag)).toContainEqual(footprint);
    expect(clientWalkable(map, collision, o.x, o.y - Number(solidDepth) / 2), String(tag)).toBe(false);
  }
  expect(clientWalkable(map, collision, 944, 254), 'le tapis de détente reste praticable').toBe(true);
});

it('les huit tables gardent deux accès depuis l’allée et une façade solide', () => {
  const tables = map.objects.filter(o => o.type === 'table');
  expect(tables).toHaveLength(8);
  for (const table of tables) {
    const seats = map.objects.filter(o => o.type === 'seat' && o.properties.tableId === table.properties.tableId);
    expect(seats.map(o => Number(o.properties.side)).sort()).toEqual([1, 2]);
    for (const seat of seats) expect(clientWalkable(map, collision, seat.x, seat.y)).toBe(true);
    expect(clientWalkable(map, collision, table.x + table.width / 2, table.y + table.height - 18)).toBe(false);
  }
  // On circule d'un mur à l'autre devant chaque rangée.
  for (const y of [320, 536, 744]) for (let x = 48; x <= 1136; x += 16) expect(clientWalkable(map, collision, x, y), x + ',' + y).toBe(true);
});


it('le café n’a qu’un seul sol', () => {
  const ground = map.layers.find(l => l.name === 'ground')!;
  // Les quatre cases du même motif de parquet, et rien d'autre.
  expect([...new Set(ground.data)].sort((x, y) => x - y)).toEqual([58, 59, 106, 107]);
});

it('les pots du Café bloquent sous leur silhouette, pas sur toute la case voisine', () => {
  const cafe = loadMap('central_hall');
  const pot = map.objects.find(o => o.properties.tag === 'plante')!; // emprise 30 × 26, joueur de rayon 10
  expect(isTileBlockedPx(cafe, pot.x, pot.y - 8)).toBe(false);
  expect(clientWalkable(map, collision, pot.x, pot.y - 35)).toBe(false); // 9 px au-dessus
  expect(clientWalkable(map, collision, pot.x, pot.y + 11)).toBe(true);
  expect(clientWalkable(map, collision, pot.x + 23, pot.y + 8)).toBe(true); // coin : 8 px en X et Y
  expect(clientWalkable(map, collision, pot.x + 22, pot.y + 7)).toBe(false);

  const world = new World(loadAllMaps());
  const p = world.addPlayer({ id: 'testing-pot', name: 'Test', avatar: 'tux', color: '#fff', title: '' }, 'central_hall', 0);
  p.x = pot.x + 40; p.y = pot.y;
  expect(world.movePlayer(p.user.id, pot.x - 40, pot.y, 'left', false, 2000).status).toBe('corrected');
  p.x = pot.x + 36; p.y = pot.y + 11;
  expect(world.movePlayer(p.user.id, pot.x, pot.y + 11, 'left', false, 3000).status).toBe('ok');
});

it('les planches d’une autre salle restent sur les collisions à tuiles', () => {
  expect(loadMap('linux_lab').furniture).toBeUndefined();
});
