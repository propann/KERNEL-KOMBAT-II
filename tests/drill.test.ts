// Entraînement de l'atelier : qualité de la base, comparaison de la frappe, enchaînement des commandes.
import { readFileSync } from 'node:fs';
import { expect, it } from 'vitest';
import {
  afterCard, buildDrillDeck, DRILL_FILE, DRILL_LISTS, EMPTY_QUEUE, filterDrill, isTyped, matchedLength, nextCard,
  parseDrillFile, plainTyping, RETRY_AFTER, SHORT_MAX, type DrillCard,
} from '../src/shared/drill';
import { ALL_COMMANDS } from '../src/shared/combat/commands/multiOsCommands';

const rows = parseDrillFile(JSON.parse(readFileSync('public' + DRILL_FILE, 'utf8')));
const deck = buildDrillDeck(rows);
const card = (command: string, system: DrillCard['system'] = 'linux'): DrillCard =>
  ({ system, name: command.split(' ')[0], command, definition: 'x', essential: true });

it('chaque commande a une définition et peut être tapée sur un clavier', () => {
  expect(rows.length).toBeGreaterThan(2500);
  const untypable = deck.filter((c) => !/^[\x20-\x7e]+$/.test(c.command) || /^\s|\s$|\s{2}/.test(c.command));
  expect(untypable.map((c) => c.command)).toEqual([]);
  expect(deck.filter((c) => c.definition.trim().length < 5).map((c) => c.command)).toEqual([]);
  expect(new Set(deck.map((c) => c.system + ' ' + c.command.toLowerCase())).size).toBe(deck.length);
  for (const { example, os } of ALL_COMMANDS) {
    expect(deck.some((c) => c.system === os && c.command.toLowerCase() === example.toLowerCase()), example).toBe(true);
  }
});

it('les commandes Cisco ne contiennent pas de syntaxe de shell', () => {
  expect(deck.filter((c) => c.system === 'cisco' && /&&|;/.test(c.command)).map((c) => c.command)).toEqual([]);
});

it('chaque système et chaque liste ont de quoi s’entraîner', () => {
  for (const system of ['linux', 'windows', 'macos', 'omarchy', 'cisco'] as const) {
    expect(filterDrill(deck, { systems: [system], list: 'essential', short: false }).length, system).toBeGreaterThan(5);
  }
  for (const list of DRILL_LISTS) expect(filterDrill(deck, { systems: 'all', list, short: false }).length, list).toBeGreaterThan(50);
  expect(filterDrill(deck, { systems: 'all', list: 'all', short: true }).every((c) => c.command.length <= SHORT_MAX)).toBe(true);
});

it('compare la frappe caractère par caractère, avec la casse sous Linux seulement', () => {
  expect(matchedLength(card('ls -la'), 'ls -x')).toBe(4);
  expect(isTyped(card('ls -la'), 'ls -l')).toBe(false);
  expect(isTyped(card('ls -la'), 'ls -la ')).toBe(false);
  expect(isTyped(card('ls -la'), 'LS -la')).toBe(false);
  expect(isTyped(card('Get-Service', 'windows'), 'get-service')).toBe(true);
  expect(isTyped(card('show ip route', 'cisco'), 'SHOW ip route')).toBe(true);
  expect(plainTyping('echo “a” — ‘b’')).toBe("echo \"a\" -- 'b'");
});

it('enchaîne sans répéter, et ramène une commande ratée après quelques autres', () => {
  const small = ['a1', 'b1', 'c1', 'd1', 'e1', 'f1', 'g1', 'h1', 'i1', 'j1'].map((c) => card(c));
  let queue = afterCard(EMPTY_QUEUE, 'a1', true);
  const seen: string[] = [];
  for (let i = 0; i <= RETRY_AFTER; i++) {
    const next = nextCard(small, queue, () => 0)!;
    expect(next.command).not.toBe(queue.recent.at(-1));
    seen.push(next.command);
    queue = afterCard(queue, next.command, false);
  }
  expect(seen.indexOf('a1')).toBe(RETRY_AFTER);
  expect(queue.retry).toEqual([]);
  expect(nextCard([], EMPTY_QUEUE, () => 0)).toBeUndefined();
  expect(nextCard([card('seule')], afterCard(EMPTY_QUEUE, 'seule', false), () => 0.99)?.command).toBe('seule');
});

it('refuse un fichier illisible et ignore une ligne mal formée', () => {
  expect(() => parseDrillFile({})).toThrow();
  expect(parseDrillFile({ cartes: [['linux', 'ls', 'ls', 'Liste.'], ['linux', 'ls'], ['amiga', 'x', 'x', 'x']] })).toHaveLength(1);
});
