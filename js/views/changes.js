import { esc, externalLink, formatDate, icon } from '../dom.js';
import { matchesAllWords } from '../search.js';
import { CARD, categoryButtons, emptyState, harnessButtons, TARGET_RING } from '../ui.js';

const SIGNAL_TONES = {
  'habit-shift': 'bg-indigo-50 text-indigo-700 border-indigo-200 dark:bg-indigo-950/60 dark:text-indigo-300 dark:border-indigo-800',
  'default-change': 'bg-amber-50 text-amber-800 border-amber-200 dark:bg-amber-950/60 dark:text-amber-300 dark:border-amber-800',
  deprecation: 'bg-rose-50 text-rose-700 border-rose-200 dark:bg-rose-950/60 dark:text-rose-300 dark:border-rose-800',
  'watch-out': 'bg-orange-50 text-orange-800 border-orange-200 dark:bg-orange-950/60 dark:text-orange-300 dark:border-orange-800'
};

function searchText(change, harness) {
  return [change.title, change.oldHabit, change.newHabit, change.evidence, change.signalLabel, change.jumpCmd, harness?.name].join(' ');
}

export function filterChanges({ changes, harnesses }, state) {
  return changes
    .filter(c =>
      (state.selectedHarness === 'all' || c.harness === state.selectedHarness) &&
      (state.selectedSignal === 'all' || c.signal === state.selectedSignal) &&
      matchesAllWords(searchText(c, harnesses[c.harness]), state.searchQuery))
    .sort((a, b) => b.date.localeCompare(a.date));
}

export function renderChangesView(data, state) {
  const results = filterChanges(data, state);
  return `
    <section class="bg-linear-to-r/srgb from-slate-900 to-emerald-950 text-white rounded-2xl p-5 shadow-xs">
      <div class="space-y-1 max-w-3xl">
        <span class="text-[11px] font-semibold uppercase tracking-wider text-emerald-300">High-Signal Workflow Feed</span>
        <h2 class="text-lg font-bold mt-1">Only What Actually Changes How You Work</h2>
        <p class="text-xs sm:text-sm text-slate-300">Most release announcements change nothing about your day. This feed lists only the ones that replace an old habit, change a default, or alter how you operate a harness, each with its source.</p>
      </div>
    </section>
    <section aria-label="Filters" class="${CARD} p-4 space-y-3">
      ${harnessButtons(data.harnesses, data.changes, state.selectedHarness)}
      ${categoryButtons({
        name: 'Signal',
        action: 'set-signal',
        allLabel: 'All Signals',
        labels: data.matrix?.signals,
        present: data.changes.map(c => c.signal),
        selected: state.selectedSignal,
        summary: `${results.length} shift${results.length === 1 ? '' : 's'}`
      })}
    </section>
    ${results.length
      ? `<section aria-label="Workflow changes" class="space-y-4">${results.map(c => renderChange(c, data, c.id === state.selectedChange)).join('')}</section>`
      : emptyState('No workflow shifts match your search and filters.')}`;
}

function renderChange(change, { harnesses, commands }, isTarget) {
  const harness = harnesses[change.harness];
  const canJump = commands?.some(c => c.harness === change.harness && c.cmd === change.jumpCmd);
  return `
    <article data-change="${esc(change.id)}" ${isTarget ? 'data-target tabindex="-1"' : ''} class="${CARD} p-5 space-y-4 ${isTarget ? TARGET_RING : ''}">
      <div class="flex flex-wrap items-center justify-between gap-2">
        <div class="flex items-center gap-2 flex-wrap">
          <span class="text-[11px] font-semibold px-2 py-0.5 rounded-full border ${SIGNAL_TONES[change.signal] ?? ''}">${esc(change.signalLabel)}</span>
          <span class="text-[11px] font-medium px-2 py-0.5 rounded-full border ${esc(harness.badgeClass)}">${esc(harness.short)}</span>
          <time datetime="${esc(change.date)}" class="text-xs text-slate-500 dark:text-slate-400">${formatDate(change.date)}</time>
        </div>
        ${canJump ? `
          <button type="button" data-action="jump-cmd" data-val="${esc(change.jumpCmd)}" data-harness="${esc(change.harness)}" class="text-xs font-semibold text-indigo-600 dark:text-indigo-400 hover:bg-indigo-50 dark:hover:bg-indigo-950/60 px-2.5 py-1 rounded-lg inline-flex items-center gap-1 transition-colors">
            <span>Inspect <code class="mono">${esc(change.jumpCmd)}</code></span>${icon('arrow-right', 'w-3.5 h-3.5')}
          </button>` : ''}
      </div>
      <h3 class="text-sm sm:text-base font-bold text-slate-900 dark:text-white">${esc(change.title)}</h3>
      <div class="grid grid-cols-1 md:grid-cols-2 gap-3 text-xs">
        <div class="p-3.5 rounded-xl bg-rose-50/60 dark:bg-rose-950/25 border border-rose-200/80 dark:border-rose-900/60 space-y-1">
          <h4 class="flex items-center gap-1.5 font-bold text-rose-700 dark:text-rose-300 uppercase tracking-wider text-[10px]">${icon('rotate-ccw-clock', 'w-3.5 h-3.5')}Used to do</h4>
          <p class="text-slate-700 dark:text-slate-300 leading-relaxed">${esc(change.oldHabit)}</p>
        </div>
        <div class="p-3.5 rounded-xl bg-emerald-50/70 dark:bg-emerald-950/25 border border-emerald-200/80 dark:border-emerald-900/60 space-y-1">
          <h4 class="flex items-center gap-1.5 font-bold text-emerald-700 dark:text-emerald-300 uppercase tracking-wider text-[10px]">${icon('circle-check', 'w-3.5 h-3.5')}Do this instead</h4>
          <p class="text-slate-800 dark:text-slate-200 font-medium leading-relaxed">${esc(change.newHabit)}</p>
        </div>
      </div>
      <div class="pt-3 border-t border-slate-100 dark:border-slate-800 flex flex-wrap items-start justify-between gap-2 text-xs text-slate-600 dark:text-slate-400">
        <p class="leading-relaxed flex-1 min-w-[220px]"><strong class="text-slate-800 dark:text-slate-200">Evidence:</strong> ${esc(change.evidence)}</p>
        ${externalLink(change.sourceUrl, change.sourceLabel)}
      </div>
    </article>`;
}
