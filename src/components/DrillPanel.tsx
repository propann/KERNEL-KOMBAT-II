// Entraînement : la commande et sa définition sont affichées, on la tape, la suivante arrive toute seule.
import { useEffect, useMemo, useRef, useState } from 'react';
import { t } from '../shared/content/i18n';
import {
  afterCard, buildDrillDeck, DRILL_FILE, DRILL_LISTS, EMPTY_QUEUE, filterDrill, isTyped, matchedLength, nextCard,
  parseDrillFile, plainTyping, type DrillCard, type DrillList,
} from '../shared/drill';
import {
  currentLevel, hiddenChars, isPathSystem, learned, levelDone, nextPathCard, parseProgress, PATH_SYSTEMS, pathCards, recallQuestion, recordClean, type PathProgress,
} from '../shared/drillPath';
import { DRILL_PATH, PATH_THEMES, type PathSystem, type PathTheme } from '../data/drillPath';
import { TRAINING_SYSTEMS, type TrainingSystem } from '../shared/trainingAffinities';

type Filter = 'all' | 'affinities' | TrainingSystem;
const LIST_TEXT: Record<DrillList, string> = {
  essential: t('drill.list_essential'), all: t('drill.list_all'), git: t('drill.list_git'), containers: t('drill.list_containers'),
};
const THEME_TEXT: Record<PathTheme, string> = {
  bases: t('drill.theme_bases'), admin: t('drill.theme_admin'), logs: t('drill.theme_logs'),
  server: t('drill.theme_server'), network: t('drill.theme_network'),
};
const control = 'min-w-0 rounded-md border border-slate-600 bg-slate-900 px-3 py-2 text-sm text-slate-100';
type PathMode = 'copy' | 'recall';
const SAVE_KEY: Record<PathMode, string> = { copy: 'kk2.drill.v1', recall: 'kk2.drill.recall.v1' };
function loadProgress(mode: PathMode): PathProgress {
  try { return parseProgress(window.localStorage.getItem(SAVE_KEY[mode])); } catch { return {}; }
}
function saveProgress(mode: PathMode, progress: PathProgress) {
  try { window.localStorage.setItem(SAVE_KEY[mode], JSON.stringify(progress)); } catch { /* navigation privée : progression de la session seulement */ }
}
/** La copie suit l'ordre du palier ; de mémoire, l'ordre est mélangé pour ne pas apprendre la suite par cœur. */
const pick = (mode: PathMode, system: PathSystem, level: number, progress: PathProgress, last?: string) =>
  nextPathCard(system, level, progress, last, mode === 'recall' ? Math.random : undefined);
const START = { done: 0, streak: 0, best: 0, keys: 0, errors: 0, chars: 0, ms: 0 };

let extraDeck: Promise<DrillCard[]> | null = null;
function loadDeck(): Promise<DrillCard[]> {
  extraDeck ??= fetch(DRILL_FILE).then(async (res) => {
    if (!res.ok) throw new Error('HTTP ' + res.status);
    return buildDrillDeck(parseDrillFile(await res.json()));
  });
  extraDeck.catch(() => { extraDeck = null; }); // nouvel essai à la prochaine ouverture
  return extraDeck;
}

export function DrillPanel({ affinities = [] }: { affinities?: readonly TrainingSystem[] }) {
  const [deck, setDeck] = useState(() => buildDrillDeck());
  const [offline, setOffline] = useState(false);
  const [system, setSystem] = useState<Filter>(affinities.length ? 'affinities' : 'all');
  const [list, setList] = useState<DrillList | 'path'>('path'); // on commence par les bases
  const [short, setShort] = useState(false);
  const [mode, setMode] = useState<PathMode>('copy');
  const [saves, setSaves] = useState(() => ({ copy: loadProgress('copy'), recall: loadProgress('recall') }));
  const progress = saves[mode];
  const pathSystem: PathSystem = isPathSystem(system) ? system : affinities.find(isPathSystem) ?? 'linux';
  const [level, setLevel] = useState(() => currentLevel(progress, pathSystem));
  const [reached, setReached] = useState('');
  const onPath = list === 'path';
  const recall = onPath && mode === 'recall';
  const [revealed, setRevealed] = useState(false);
  const cards = useMemo(() => list === 'path' ? pathCards(pathSystem, level) : filterDrill(deck, {
    systems: system === 'all' ? 'all' : system === 'affinities' ? affinities : [system], list, short,
  }), [deck, system, affinities, list, short, pathSystem, level]);

  const queue = useRef(EMPTY_QUEUE);
  const [card, setCard] = useState<DrillCard | undefined>(() => pick(mode, pathSystem, level, progress));
  const [previous, setPrevious] = useState<DrillCard | null>(null);
  const [typed, setTyped] = useState('');
  const [stats, setStats] = useState(START);
  const missed = useRef(false);
  const startedAt = useRef<number | null>(null);
  const input = useRef<HTMLInputElement>(null);

  useEffect(() => {
    let alive = true;
    loadDeck().then((full) => { if (alive) setDeck(full); }).catch(() => { if (alive) setOffline(true); });
    return () => { alive = false; };
  }, []);

  function show(next: DrillCard | undefined) {
    setCard(next);
    setTyped('');
    setRevealed(false);
    missed.current = false;
    startedAt.current = null;
  }

  // Filtre changé : on ne garde la commande affichée que si elle en fait partie.
  useEffect(() => {
    if (!card || !cards.some((c) => c.command === card.command && c.system === card.system)) {
      show(onPath ? pick(mode, pathSystem, level, progress) : nextCard(cards, queue.current, Math.random));
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [cards]);

  function chooseLevel(next: number) {
    setReached('');
    setLevel(next);
    input.current?.focus({ preventScroll: true });
  }

  function chooseMode(next: PathMode) {
    if (next === mode) return;
    setMode(next);
    setReached('');
    show(pick(next, pathSystem, level, saves[next]));
    input.current?.focus({ preventScroll: true });
  }

  function reveal() {
    missed.current = true; // vue : elle ne compte pas comme retrouvée
    setRevealed(true);
    input.current?.focus({ preventScroll: true });
  }

  function finishPath(done: DrillCard, skipped: boolean) {
    const after = missed.current || skipped ? progress : recordClean(progress, pathSystem, done.command);
    const levels = DRILL_PATH[pathSystem];
    const up = !levelDone(progress, pathSystem, level) && levelDone(after, pathSystem, level);
    const next = up && level + 1 < levels.length ? level + 1 : level;
    if (after !== progress) { setSaves({ ...saves, [mode]: after }); saveProgress(mode, after); }
    if (up) setReached(next > level ? t('drill.level_up', { n: level + 1, title: levels[next].title }) : t('drill.path_done'));
    else if (reached) setReached('');
    setPrevious(done);
    setLevel(next);
    show(pick(mode, pathSystem, next, after, done.command));
    input.current?.focus({ preventScroll: true });
  }

  function finish(done: DrillCard, skipped: boolean) {
    if (onPath) return finishPath(done, skipped);
    queue.current = afterCard(queue.current, done.command, missed.current || skipped);
    setPrevious(done);
    show(nextCard(cards, queue.current, Math.random));
    input.current?.focus({ preventScroll: true });
  }

  function type(raw: string) {
    if (!card) return;
    const text = plainTyping(raw);
    const now = Date.now();
    const elapsed = now - (startedAt.current ??= now);
    const added = Math.max(0, text.length - typed.length);
    const wrong = added > 0 && matchedLength(card, text) < text.length;
    if (wrong) missed.current = true;
    const over = isTyped(card, text);
    const clean = over && !missed.current;
    setStats((s) => {
      const streak = over ? (clean ? s.streak + 1 : 0) : s.streak;
      return {
        done: s.done + (over ? 1 : 0), streak, best: Math.max(s.best, streak),
        keys: s.keys + added, errors: s.errors + (wrong ? added : 0),
        chars: s.chars + (over ? card.command.length : 0), ms: s.ms + (over ? elapsed : 0),
      };
    });
    if (over) finish(card, false);
    else setTyped(text);
  }

  const hidden = recall && card && !revealed ? hiddenChars(card) : [];
  const good = card ? matchedLength(card, typed) : 0;
  const speed = stats.ms > 0 ? Math.round(stats.chars / (stats.ms / 60_000)) : 0;
  const accuracy = stats.keys ? Math.round((1 - stats.errors / stats.keys) * 100) : 100;

  return (
    <div className="space-y-4">
      <div className={`grid gap-3 ${onPath ? 'sm:grid-cols-2' : 'sm:grid-cols-3'}`}>
        <label className="grid min-w-0 gap-1 text-sm">{t('drill.system')}
          <select className={control} value={onPath ? pathSystem : system} onChange={(e) => {
            const next = e.target.value as Filter;
            setSystem(next);
            setReached('');
            if (isPathSystem(next)) setLevel(currentLevel(progress, next));
          }}>
            {!onPath && <option value="all">{t('drill.system_all')}</option>}
            {!onPath && affinities.length > 0 && <option value="affinities">{t('drill.system_affinities')}</option>}
            {TRAINING_SYSTEMS.filter((s) => !onPath || PATH_SYSTEMS.some((id) => id === s.id)).map((s) => <option key={s.id} value={s.id}>{s.label}</option>)}
          </select>
        </label>
        <label className="grid min-w-0 gap-1 text-sm">{t('drill.list')}
          <select className={control} value={list} onChange={(e) => {
            const next = e.target.value as DrillList | 'path';
            setList(next);
            setReached('');
            if (next === 'path') setLevel(currentLevel(progress, pathSystem));
          }}>
            <option value="path">{t('drill.list_path')}</option>
            {DRILL_LISTS.map((id) => <option key={id} value={id}>{LIST_TEXT[id]}</option>)}
          </select>
        </label>
        {!onPath && <label className="grid min-w-0 gap-1 text-sm">{t('drill.length')}
          <select className={control} value={short ? 'short' : 'all'} onChange={(e) => setShort(e.target.value === 'short')}>
            <option value="all">{t('drill.length_all')}</option>
            <option value="short">{t('drill.length_short')}</option>
          </select>
        </label>}
      </div>
      {onPath ? (
        <div className="space-y-3">
          <div role="group" aria-label={t('drill.mode')} className="flex flex-wrap gap-2">
            {(['copy', 'recall'] as const).map((id) => (
              <button key={id} type="button" aria-pressed={mode === id} onClick={() => chooseMode(id)}
                className={`rounded-md border px-3 py-2 text-sm font-semibold ${mode === id ? 'border-amber-300 bg-amber-300 text-slate-950' : 'border-slate-600 text-slate-200 hover:border-amber-300'}`}>
                {id === 'copy' ? t('drill.mode_copy') : t('drill.mode_recall')}
              </button>
            ))}
          </div>
          {recall && <p className="text-sm text-slate-300">{t('drill.recall_help')}</p>}
          <div role="group" aria-label={t('drill.levels')} className="flex flex-wrap gap-x-6 gap-y-3">
            {PATH_THEMES.filter((theme) => DRILL_PATH[pathSystem].some((step) => step.theme === theme)).map((theme) => (
              <div key={theme} role="group" aria-label={THEME_TEXT[theme]}>
                <p aria-hidden="true" className="mb-1 text-xs text-slate-400">{THEME_TEXT[theme]}</p>
                <div className="flex flex-wrap gap-2">
                  {DRILL_PATH[pathSystem].map((step, i) => {
                    if (step.theme !== theme) return null;
                    const done = levelDone(progress, pathSystem, i);
                    return (
                      <button key={step.title} type="button" aria-pressed={i === level} title={step.title} onClick={() => chooseLevel(i)}
                        aria-label={t('drill.level', { n: i + 1, title: step.title }) + (done ? ', ' + t('drill.level_done') : '')}
                        className={`h-10 min-w-10 rounded-md border px-2 font-terminal text-sm font-bold ${i === level ? 'border-amber-300 bg-amber-300 text-slate-950'
                          : done ? 'border-emerald-500 text-emerald-300' : 'border-slate-600 text-slate-300 hover:border-amber-300'}`}>
                        {done ? '✓' : i + 1}
                      </button>
                    );
                  })}
                </div>
              </div>
            ))}
          </div>
          <p role="status" className="text-sm text-slate-300">
            {reached && <strong className="block text-emerald-300">{reached}</strong>}
            {t('drill.level', { n: level + 1, title: DRILL_PATH[pathSystem][level].title })} · {t('drill.learned', { n: learned(progress, pathSystem, level), total: cards.length })}
          </p>
        </div>
      ) : (
        <p className="text-xs text-slate-400" role="status">
          {t('drill.count', { n: cards.length })}{offline && ' · ' + t('drill.offline')}
        </p>
      )}

      {card ? (
        <section aria-label={t('drill.title')} className="overflow-hidden rounded-lg border border-emerald-500/50 bg-[#070c16]" onClick={() => input.current?.focus({ preventScroll: true })}>
          <dl className="grid grid-cols-4 divide-x divide-slate-800 border-b border-slate-800 text-center">
            {([['done', stats.done], ['streak', stats.streak], ['accuracy', accuracy + ' %'], ['speed', speed]] as const).map(([id, value]) => (
              <div key={id} className="px-1 py-2">
                <dt className="text-[11px] text-slate-400">{id === 'done' ? t('drill.done') : id === 'streak' ? t('drill.streak') : id === 'accuracy' ? t('drill.accuracy') : t('drill.speed')}</dt>
                <dd className="font-terminal text-lg font-bold text-slate-100">{value}</dd>
              </div>
            ))}
          </dl>
          <div className="space-y-4 p-4 sm:p-6">
            <div>
              <p className="text-xs text-emerald-300">{TRAINING_SYSTEMS.find((s) => s.id === card.system)?.label}{hidden.length ? '' : ' · ' + card.name}</p>
              <p id="drill-definition" className="mt-1 text-lg font-semibold leading-snug text-slate-50">{hidden.length ? recallQuestion(card) : card.definition}</p>
            </div>
            <p aria-hidden="true" className="break-all font-terminal text-xl leading-relaxed whitespace-pre-wrap sm:text-2xl">
              {[...card.command].map((char, i) => (
                <span key={i} className={i < good ? 'text-emerald-400'
                  : i < typed.length ? 'rounded-sm bg-red-600 text-white'
                    : i === typed.length ? 'border-b-2 border-amber-300 text-amber-200' : 'text-slate-300'}>{hidden[i] && i >= good ? '•' : char}</span>
              ))}
            </p>
            <span id="drill-command" className="sr-only">{hidden.length ? t('drill.recall_hidden') : card.command}</span>
            <div className="flex flex-wrap items-stretch gap-2">
              <label className="flex min-w-40 flex-1 items-center gap-2 rounded-md border border-slate-600 bg-slate-950 px-3 focus-within:border-amber-300">
                <span aria-hidden="true" className="font-terminal text-emerald-400">$</span>
                <input ref={input} autoFocus aria-label={t('drill.input')} aria-describedby="drill-definition drill-command" value={typed}
                  onChange={(e) => type(e.target.value)} onPaste={(e) => e.preventDefault()} onDrop={(e) => e.preventDefault()}
                  autoComplete="off" autoCorrect="off" autoCapitalize="none" spellCheck={false}
                  className="min-w-0 flex-1 bg-transparent py-3 font-terminal text-base text-slate-100 outline-none" />
              </label>
              {recall && <button type="button" disabled={revealed} onClick={reveal} className="rounded-md border border-slate-600 px-3 py-2 text-sm text-slate-200 hover:border-amber-300 disabled:opacity-50">{t('drill.reveal')}</button>}
              <button type="button" onClick={() => finish(card, true)} className="rounded-md border border-slate-600 px-3 py-2 text-sm text-slate-200 hover:border-amber-300">{t('drill.skip')}</button>
            </div>
            <p aria-live="polite" className="min-h-5 text-sm text-red-300">{typed.length > good ? (hidden.length ? t('drill.recall_wrong') : t('drill.wrong')) : ''}</p>
          </div>
          {previous && (
            <div className="border-t border-slate-800 bg-slate-900/60 px-4 py-3 text-sm sm:px-6">
              <span className="text-slate-400">{t('drill.previous')} </span>
              <code className="break-all font-terminal text-amber-200">{previous.command}</code>
              <p className="mt-1 text-slate-300">{previous.definition}</p>
            </div>
          )}
        </section>
      ) : <p role="status" className="rounded border border-slate-700 p-4 text-sm">{t('drill.empty')}</p>}
      <p className="text-xs text-slate-400">
        {t('drill.safe')} {t('drill.credit')}{' '}
        <a className="underline underline-offset-2 hover:text-slate-200" href="https://github.com/tldr-pages/tldr" target="_blank" rel="noreferrer">tldr-pages</a>{' '}
        (<a className="underline underline-offset-2 hover:text-slate-200" href="https://creativecommons.org/licenses/by/4.0/deed.fr" target="_blank" rel="noreferrer">CC BY 4.0</a>).
      </p>
    </div>
  );
}
