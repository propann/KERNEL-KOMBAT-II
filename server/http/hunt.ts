import { randomUUID } from 'node:crypto';
import type { Express } from 'express';
import { z } from 'zod';
import { createCpu } from '../../src/shared/combat/cpu.ts';
import { ROAM_SLACK } from '../../src/shared/world/roam.ts';
import { monsterAt, nearFood, startFood, rpgHp, withRpgHp, RPG_MAX_HP, RPG_RECOVERY_HP, type FoodPoint } from '../../src/shared/world/food.ts';
import { HUNT_COOLDOWN_MS, ROUTE_MONSTERS, type RouteMonster } from '../../src/shared/world/hunt.ts';
import { grassAt, GRASS_SLACK, isWildId, WILD, WILD_REST_MS, WILD_SAFE_HP, type WildId } from '../../src/shared/world/tallGrass.ts';
import { gradeAfterVictory, masterBlock, masterFor, normalizeGrade } from '../../src/shared/world/grades.ts';
import { getUsers, normalizeShellPack, saveUsersToDisk, type StoredUser } from '../store/users.ts';
import { TableBattle, type V2BattleEvent } from '../tables/battleRuntime.ts';
import { getWorld } from '../world/world.ts';
import { markHuntActive, clearHuntActive } from '../world/huntActivity.ts';
import { getAuthUser } from './auth.ts';

const id = z.string().regex(/^[a-z0-9-]{1,48}$/);
const input = z.discriminatedUnion('kind', [
  z.strictObject({ kind: z.literal('start'), point: id }),
  z.strictObject({ kind: z.literal('wild'), grass: id }),
  z.strictObject({ kind: z.literal('poll'), battle: id }),
  z.strictObject({ kind: z.literal('exec'), battle: id, text: z.string().trim().min(1).max(180) }),
  z.strictObject({ kind: z.literal('leave'), battle: id }),
]);

type MonsterPoint = Extract<FoodPoint, { kind: 'monstre' }>;
type Foe = RouteMonster | WildId;
type HuntPoint = Omit<MonsterPoint, 'monster'> & { monster: Foe };
const foeOf = (id: Foe) => isWildId(id) ? WILD[id] : ROUTE_MONSTERS[id];
interface Hunt {
  point: HuntPoint;
  roomId: string;
  body: TableBattle;
  nextCpu: number;
  lastExec: number;
  touched: number;
  event: V2BattleEvent | null;
  seq: number;
  outcome: 'won' | 'lost' | 'unpaid' | null;
}
const cpuId = 'route-monster';

export function registerHuntRoutes(app: Express, now = Date.now, rand = Math.random) {
  const active = new Map<string, Hunt>();
  const lastWild = new Map<string, number>(); // fin de la dernière rencontre dans l'herbe

  function pay(user: StoredUser, run: Hunt, time: number) {
    const id = run.point.monster;
    const monster = foeOf(id);
    const food = user.food ?? startFood();
    // Les créatures des hautes herbes rapportent des crédits, sans compter dans les quêtes de grade.
    const gradeProgress = isWildId(id) ? normalizeGrade(user.gradeProgress) : gradeAfterVictory(user.gradeProgress, id);
    if (!gradeProgress) return false;
    const update = {
      gradeProgress,
      food: withRpgHp({ ...food, credits: food.credits + monster.reward }, Math.max(1, run.body.rules.p1.hp)),
      huntWinsAt: { ...user.huntWinsAt, [run.point.monster]: time },
    };
    if (!saveUsersToDisk(getUsers().map(entry => entry === user ? { ...user, ...update } : entry))) return false;
    Object.assign(user, update);
    return true;
  }
  function persistHealth(user: StoredUser, hp: number) {
    const current = user.food ?? startFood();
    if (rpgHp(current) === hp) return true;
    const food = withRpgHp(current, hp);
    if (!saveUsersToDisk(getUsers().map(entry => entry === user ? { ...user, food } : entry))) return false;
    user.food = food;
    return true;
  }
  function engage(user: StoredUser, point: HuntPoint, roomId: string, time: number): Hunt {
    const mob = foeOf(point.monster);
    const run: Hunt = {
      point, roomId, touched: time, nextCpu: time + 3800, lastExec: -Infinity, event: null, seq: 0, outcome: null,
      body: new TableBattle('route-' + point.id, 'datacenter',
        { userId: user.id, name: user.username, avatar: user.avatarId, shell: normalizeShellPack(user.preferredShell, user.avatarId), isBot: false },
        { userId: cpuId, name: mob.name, avatar: mob.fighter, shell: mob.shell, isBot: true },
        { now: time, battleId: randomUUID(), baseHp: RPG_MAX_HP, roundTimeSec: 45, roundsToWin: 1, maxRounds: 1 }),
    };
    run.body.rules.p1.hp = rpgHp(user.food ?? startFood());
    active.set(user.id, run);
    markHuntActive(user.id);
    return run;
  }
  app.get('/api/hunt', (req, res) => {
    res.set('Cache-Control', 'no-store');
    const user = getAuthUser(req);
    return user ? res.json(normalizeGrade(user.gradeProgress)) : res.status(401).json({ error: 'Connecte-toi au monde.' });
  });
  app.post('/api/hunt', (req, res) => {
    res.set('Cache-Control', 'no-store');
    const user = getAuthUser(req);
    if (!user) return res.status(401).json({ error: 'Connecte-toi au monde.' });
    const parsed = input.safeParse(req.body);
    if (!parsed.success) return res.status(400).json({ error: 'Action de combat invalide.' });
    const action = parsed.data;
    const time = now();
    for (const [key, run] of active) if (time - run.touched > 90_000) { active.delete(key); clearHuntActive(key); }
    let run = active.get(user.id);
    if (action.kind === 'leave') {
      if (run?.body.battleId === action.battle) { active.delete(user.id); clearHuntActive(user.id); }
      return res.json({ ok: true });
    }
    const world = getWorld();
    const player = world.getPlayer(user.id);
    const room = player?.roomId;
    if (!player || player.seat || !room) return res.status(409).json({ error: 'Rejoins la route et reste debout.' });
    if (action.kind === 'start') {
      const home = world.mapOf(room).food?.find((p): p is MonsterPoint => p.kind === 'monstre' && p.id === action.point);
      // Un combat en cours reste là où la créature a été abordée ; sinon on prend sa position du moment.
      const engaged = run && !run.outcome && run.roomId === room && run.point.id === action.point ? run.point : null;
      const { x, y } = engaged ?? (home ? monsterAt(home, time) : { x: 0, y: 0 });
      const point = home && { ...home, x, y };
      if (!point || !nearFood(player, point, ROAM_SLACK)) return res.status(409).json({ error: 'Approche-toi du monstre.' });
      const master = masterFor(point.monster);
      if (master) {
        if (master.room !== room) return res.status(409).json({ error: 'Maître indisponible dans cette salle.' });
        const blocked = masterBlock(normalizeGrade(user.gradeProgress), master.id);
        if (blocked) return res.status(409).json({ error: blocked });
      }
      if (!master && time - (user.huntWinsAt?.[point.monster] ?? -Infinity) < HUNT_COOLDOWN_MS) {
        return res.status(409).json({ error: 'Ce monstre reprendra des forces une minute après ta victoire.' });
      }
      if (!run || run.outcome || run.roomId !== room || run.point.id !== point.id) {
        run = engage(user, point, room, time);
      }
    } else if (action.kind === 'wild') {
      const zone = grassAt(world.mapOf(room).grass?.filter(z => z.id === action.grass) ?? [], player, GRASS_SLACK);
      if (!zone) return res.status(409).json({ error: 'Tu n’es pas dans les hautes herbes.' });
      // Réponse perdue en route : on rend la rencontre déjà commencée.
      if (!run || run.outcome || run.roomId !== room || run.point.id !== zone.id) {
        const ready = zone.creatures.filter(c => time - (user.huntWinsAt?.[c] ?? -Infinity) >= HUNT_COOLDOWN_MS);
        const resting = time - (lastWild.get(user.id) ?? -Infinity) < WILD_REST_MS;
        if (!ready.length || resting || rpgHp(user.food ?? startFood()) <= WILD_SAFE_HP) return res.status(409).json({ error: 'Rien ne bouge dans l’herbe.' });
        const monster = ready[Math.min(ready.length - 1, Math.floor(rand() * ready.length))];
        lastWild.set(user.id, time);
        run = engage(user, { kind: 'monstre', id: zone.id, x: player.x, y: player.y, monster }, room, time);
      }
    } else if (!run || run.body.battleId !== action.battle) {
      return res.status(409).json({ error: 'Ce combat n’est plus actif.' });
    }
    if (!run || run.roomId !== room || !nearFood(player, run.point, ROAM_SLACK)) {
      active.delete(user.id); clearHuntActive(user.id);
      return res.status(409).json({ error: 'Tu as quitté le combat.' });
    }
    const fight = run;
    fight.touched = time;
    if (isWildId(fight.point.monster)) lastWild.set(user.id, time); // le répit commence à la fin du combat
    if (!fight.outcome) markHuntActive(user.id);
    const record = (events: V2BattleEvent[]) => {
      const visible = events.filter(e => e.k === 'hit' || e.k === 'jab' || e.k === 'round').at(-1);
      if (visible) { fight.event = visible; fight.seq++; }
    };
    if (!fight.outcome) {
      const tick = fight.body.tick(time);
      record(tick.events);
      fight.body.clearRoundBanner(time);
      if (tick.matchWinner !== null) {
        fight.outcome = tick.matchWinner === 1 && tick.matchReason === 'KO'
          ? pay(user, fight, time) ? 'won' : 'unpaid'
          : persistHealth(user, fight.body.rules.p1.hp <= 0 ? RPG_RECOVERY_HP : fight.body.rules.p1.hp) ? 'lost' : 'unpaid';
        clearHuntActive(user.id);
      } else if (fight.body.phase === 'FIGHT') {
        if (time >= fight.nextCpu) {
          const cpu = createCpu('intern', foeOf(fight.point.monster).shell);
          fight.body.applyType(cpuId, '>', time - 560);
          record(fight.body.applyExec(cpuId, cpu.pickCommand(rand), time));
          fight.nextCpu = time + 3300 + Math.floor(rand() * 1500);
        }
        if (action.kind === 'exec' && time - fight.lastExec >= 240 && fight.body.phase === 'FIGHT') {
          fight.lastExec = time;
          record(fight.body.applyExec(user.id, action.text, time));
        }
      }
    }
    if (!fight.outcome) {
      // Ne sauver que si les PV changent ; même registre atomique que l'inventaire.
      const hp = fight.body.rules.p1.hp <= 0 ? RPG_RECOVERY_HP : fight.body.rules.p1.hp;
      if (!persistHealth(user, hp)) return res.status(503).json({ error: 'Points de vie non enregistrés. Réessaie plus tard.' });
    }
    return res.json({
      monster: fight.point.monster, battle: fight.body.toV2State(), event: fight.event, seq: fight.seq, outcome: fight.outcome,
      reward: fight.outcome === 'won' ? foeOf(fight.point.monster).reward : 0,
      inventory: user.food ?? startFood(),
      ...(fight.outcome ? { progress: normalizeGrade(user.gradeProgress) } : {}),
    });
  });
}
