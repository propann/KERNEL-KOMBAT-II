// Ronde des créatures : hors des villes, en mouvement, toujours abordables là où on les voit.
import { expect, it } from 'vitest';
import { loadAllMaps, isBlockedPx } from '../server/world/mapData.ts';
import { FOOD_REACH, monsterAt } from '../src/shared/world/food.ts';
import { masterFor } from '../src/shared/world/grades.ts';
import { roamAt, ROAM_SLACK } from '../src/shared/world/roam.ts';

const maps = [...loadAllMaps().values()];
const creatures = maps.flatMap((map) => (map.food ?? []).flatMap((p) => p.kind === 'monstre' ? [{ map, p }] : []));

it('les créatures sauvages vivent sur les routes, jamais en ville', () => {
  const rooms = new Set(creatures.filter(({ p }) => !masterFor(p.monster)).map(({ map }) => map.roomId));
  expect([...rooms].sort()).toEqual(['route_est', 'route_nord', 'route_ouest', 'route_sud']);
});

it('la ronde avance sans à-coup, reste à portée et ne traverse aucun obstacle', () => {
  for (const { map, p } of creatures) {
    let before = monsterAt(p, 0);
    let moved = 0;
    let steepest = 0, farthest = 0, blocked = 0;
    for (let t = 50; t < 60_000; t += 50) {
      const now = monsterAt(p, t);
      const step = Math.hypot(now.x - before.x, now.y - before.y);
      steepest = Math.max(steepest, step);
      farthest = Math.max(farthest, Math.hypot(now.x - p.x, now.y - p.y));
      if (isBlockedPx(map, now.x, now.y)) blocked++;
      moved += step;
      before = now;
    }
    expect(steepest, p.id).toBeLessThan(ROAM_SLACK / 4);
    expect(farthest, p.id).toBeLessThan(FOOD_REACH);
    expect(blocked, p.id).toBe(0);
    if (masterFor(p.monster)) expect(moved, p.id).toBe(0);
    else expect(moved, p.id).toBeGreaterThan(300);
  }
});

it('deux créatures ne marchent pas au même pas', () => {
  expect(roamAt({ id: 'a', x: 0, y: 0 }, 1000)).not.toEqual(roamAt({ id: 'b-loin', x: 0, y: 0 }, 1000));
});
