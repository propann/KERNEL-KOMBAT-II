// Parcours débutant : il commence vraiment simple, et la progression avance puis se retrouve.
import { spawnSync } from 'node:child_process';
import { expect, it } from 'vitest';
import { DRILL_PATH, PATH_THEMES } from '../src/data/drillPath';
import {
  CLEAN_GOAL, currentLevel, hiddenChars, learned, levelDone, nextPathCard, parseProgress, PATH_SYSTEMS, pathCards, recallQuestion, recordClean, type PathProgress,
} from '../src/shared/drillPath';

it.each(PATH_SYSTEMS)('%s : premier palier court, sans option, puis difficulté croissante', (system) => {
  const levels = DRILL_PATH[system];
  const mean = (i: number) => levels[i].cards.reduce((n, [c]) => n + c.length, 0) / levels[i].cards.length;
  for (const [command] of levels[0].cards) expect(command, command).not.toMatch(/\s[-/]|\|/);
  expect(mean(0)).toBeLessThan(12);
  expect(mean(levels.length - 1)).toBeGreaterThan(mean(0) * 2);
  const all = levels.flatMap((l) => l.cards.map(([c]) => c));
  expect(new Set(all.map((c) => c.toLowerCase())).size).toBe(all.length);
  for (const level of levels) {
    expect(level.cards).toHaveLength(8);
    for (const [command, definition] of level.cards) {
      expect(command).toMatch(/^[\x21-\x7e]+( [\x21-\x7e]+)*$/);
      expect(command.length, command).toBeLessThanOrEqual(level.theme === 'bases' ? 46 : 60);
      expect(definition, command).toMatch(/^[A-ZÀÉÊ].{10,}\.$/);
    }
  }
});

it.each(PATH_SYSTEMS)('%s : les thèmes du TSSR se suivent, logs compris', (system) => {
  const order = DRILL_PATH[system].map((l) => PATH_THEMES.indexOf(l.theme));
  expect(order).toEqual([...order].sort((a, b) => a - b));
  expect(DRILL_PATH[system].filter((l) => l.theme === 'logs').length).toBeGreaterThanOrEqual(2);
});

it('un débutant suit le palier dans l’ordre, puis passe au suivant', () => {
  let progress: PathProgress = {};
  let last: string | undefined;
  const seen: string[] = [];
  for (let i = 0; i < 8 * CLEAN_GOAL; i++) {
    expect(currentLevel(progress, 'linux')).toBe(0);
    const card = nextPathCard('linux', 0, progress, last)!;
    expect(card.command).not.toBe(last);
    seen.push(card.command);
    last = card.command;
    progress = recordClean(progress, 'linux', card.command);
  }
  const order = pathCards('linux', 0).map((c) => c.command);
  expect(seen).toEqual([...order, ...order]);
  expect(levelDone(progress, 'linux', 0)).toBe(true);
  expect(currentLevel(progress, 'linux')).toBe(1);
  expect(currentLevel(progress, 'windows')).toBe(0);
  expect(nextPathCard('linux', 0, progress, 'ls')?.command).toBe('pwd'); // révision d'un palier fini
});

it('une commande ratée ou passée revient sans bloquer les autres', () => {
  const progress = recordClean({}, 'linux', 'ls');
  expect(nextPathCard('linux', 0, progress, 'pwd')?.command).toBe('whoami');
  expect(nextPathCard('linux', 0, progress, 'exit')?.command).toBe('pwd');
  expect(learned(progress, 'linux', 0)).toBe(0);
});

it('relit la sauvegarde et ignore ce qui est abîmé', () => {
  const progress = recordClean(recordClean({}, 'cisco', 'enable'), 'cisco', 'enable');
  expect(parseProgress(JSON.stringify(progress))).toEqual(progress);
  for (const raw of [null, '', '{', 'null', '[]', '{"linux":null}', '{"linux":{"rm -rf":2,"ls":"2","pwd":-1}}', '{"amiga":{"dir":2}}']) {
    expect(parseProgress(raw), String(raw)).toEqual({});
  }
  expect(parseProgress('{"linux":{"ls":99}}')).toEqual({ linux: { ls: CLEAN_GOAL } });
});

it.skipIf(process.platform === 'win32')('les commandes Linux ont une syntaxe valide', () => {
  for (const [command] of DRILL_PATH.linux.flatMap((l) => l.cards)) {
    expect(spawnSync('bash', ['-n', '-c', command]).status, command).toBe(0); // -n : rien n'est exécuté
  }
});

it('de mémoire : la commande et ses options sont cachées, les noms d’exemple restent', () => {
  const masked = (system: 'linux' | 'windows' | 'cisco', command: string) => {
    const hidden = hiddenChars({ system, name: '', command, definition: '', essential: true });
    return [...command].map((c, i) => (hidden[i] ? '•' : c)).join('');
  };
  expect(masked('linux', 'sudo usermod -aG compta marie')).toBe('•••• ••••••• ••• compta marie');
  expect(masked('linux', 'sudo grep "Failed password" /var/log/auth.log')).toBe('•••• •••• "Failed password" /var/log/auth.log');
  expect(masked('linux', 'ls | wc -l')).toBe('•• | •• ••');
  expect(masked('linux', 'cd ..')).toBe('•• ••');
  expect(masked('linux', 'chmod 644 notes.txt')).toBe('••••• ••• notes.txt');
  expect(masked('windows', 'taskkill /PID 1234')).toBe('•••••••• •••• 1234');
  expect(masked('windows', "Get-WinEvent -FilterHashtable @{LogName='System';Id=41}")).toBe("•••••••••••• •••••••••••••••• @{LogName='System';Id=••}");
  expect(masked('cisco', 'ip address 192.168.1.1 255.255.255.0')).toBe('•• ••••••• 192.168.1.1 255.255.255.0');
  for (const system of PATH_SYSTEMS) for (const [i] of DRILL_PATH[system].entries()) for (const card of pathCards(system, i)) {
    const hidden = hiddenChars(card);
    expect(hidden, card.command).toHaveLength(card.command.length);
    expect(hidden.some(Boolean), card.command).toBe(true);
  }
});

it('de mémoire : tirage au hasard, sans répéter ni oublier une commande', () => {
  let progress: PathProgress = {};
  let last: string | undefined;
  for (let i = 0; i < 8 * CLEAN_GOAL; i++) {
    const card = nextPathCard('linux', 0, progress, last, () => 0.99)!;
    expect(card.command).not.toBe(last);
    last = card.command;
    progress = recordClean(progress, 'linux', last);
  }
  expect(levelDone(progress, 'linux', 0)).toBe(true);
});

it('de mémoire : chaque énoncé se comprend seul et ne donne pas le numéro d’événement', () => {
  for (const system of PATH_SYSTEMS) for (const [i] of DRILL_PATH[system].entries()) for (const card of pathCards(system, i)) {
    expect(card.definition, card.command).not.toMatch(/^Même/);
    const id = /Id=(\d+)}/.exec(card.command)?.[1];
    if (id) expect(recallQuestion(card)).not.toContain(id);
    else expect(recallQuestion(card)).toBe(card.definition);
  }
});
