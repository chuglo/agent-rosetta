import { esc, externalLink, rich } from '../dom.js';
import { renderHarnessStatus, renderUpstreamCheckNotice } from '../harness-status.js';
import { CARD, copyChip } from '../ui.js';

// A native element, because the Content Security Policy blocks a style attribute for the width.
const PROGRESS = 'block w-full h-2 appearance-none border-0 rounded-full overflow-hidden bg-slate-100 dark:bg-slate-800 [&::-webkit-progress-bar]:bg-transparent [&::-webkit-progress-value]:bg-emerald-500 [&::-moz-progress-bar]:bg-emerald-500';

export function renderUpdatesView({ harnesses, prompting, upstream }, state, now) {
  return `
    <section class="space-y-3">
      <div>
        <h2 class="text-base sm:text-lg font-bold">Changelog and Release Radar</h2>
        <p class="text-xs sm:text-sm text-slate-500 dark:text-slate-400">“Last verified” is when an entry was last reviewed against its official sources. The upstream comparison is automatic.</p>
      </div>
      ${renderUpstreamCheckNotice(upstream, now)}
      <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        ${Object.values(harnesses).map(h => renderRadarCard(h, upstream, now)).join('')}
      </div>
    </section>
    ${renderHygiene(prompting.hygieneItems, state.hygieneChecklist)}`;
}

function renderRadarCard(h, upstream, now) {
  const label = 'text-[11px] font-semibold uppercase tracking-wider text-slate-500 dark:text-slate-400';
  return `
    <article class="${CARD} p-4 space-y-3">
      <div class="space-y-1">
        <div class="flex items-center gap-2">
          <span class="w-2.5 h-2.5 rounded-full ${esc(h.dotClass)}"></span>
          <h3 class="text-sm font-bold">${esc(h.name)}</h3>
        </div>
        <p class="text-[11px] text-slate-500 dark:text-slate-400">${esc(h.version)}</p>
      </div>
      ${renderHarnessStatus(h, upstream, now)}
      <div class="space-y-1.5 pt-2 border-t border-slate-100 dark:border-slate-800">
        <h4 class="${label}">Quick Check Commands</h4>
        <div class="flex flex-wrap gap-1.5">${h.updateCmds.map(copyChip).join('')}</div>
      </div>
      <div class="space-y-1.5 pt-2 border-t border-slate-100 dark:border-slate-800">
        <h4 class="${label}">Primary Links</h4>
        <div class="flex flex-col items-start gap-1">${h.links.map(l => externalLink(l.url, l.label)).join('')}</div>
      </div>
    </article>`;
}

function renderHygiene(items, checklist) {
  const done = items.filter(i => checklist[i.id]).length;
  const percent = Math.round((done / items.length) * 100);
  return `
    <section class="${CARD} p-5 space-y-4">
      <div class="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h2 class="text-base font-bold">Interactive Harness Hygiene Ritual</h2>
          <p class="text-xs text-slate-500 dark:text-slate-400">Check items off as you run your weekly changelog sweep and monthly rule pruning (saved locally).</p>
        </div>
        <div class="flex items-center gap-3">
          <span class="text-xs font-semibold text-slate-700 dark:text-slate-300">${done}/${items.length} (${percent}%)</span>
          <button type="button" data-action="reset-hygiene" class="px-2.5 py-1 rounded-lg text-xs font-medium border border-slate-200 dark:border-slate-700 text-slate-600 dark:text-slate-300 hover:bg-slate-100 dark:hover:bg-slate-800">Reset</button>
        </div>
      </div>
      <progress value="${done}" max="${items.length}" aria-hidden="true" class="${PROGRESS}"></progress>
      <div class="grid grid-cols-1 md:grid-cols-2 gap-3">${items.map(i => renderHygieneItem(i, Boolean(checklist[i.id]))).join('')}</div>
    </section>`;
}

function renderHygieneItem(item, checked) {
  return `
    <label class="flex items-start gap-3 p-3.5 rounded-xl border cursor-pointer transition-all ${checked ? 'bg-emerald-50/60 dark:bg-emerald-950/30 border-emerald-200 dark:border-emerald-800' : 'bg-slate-50/60 dark:bg-slate-800/40 border-slate-200 dark:border-slate-800 hover:bg-slate-100/70 dark:hover:bg-slate-800'}">
      <input type="checkbox" data-action="toggle-hygiene" data-val="${esc(item.id)}" ${checked ? 'checked' : ''} class="mt-1 h-4 w-4 rounded-sm border-slate-300 text-emerald-600 focus:ring-emerald-500 shrink-0" />
      <span class="block space-y-0.5 min-w-0">
        <span class="flex items-center gap-2 flex-wrap">
          <span class="text-xs font-bold ${checked ? 'line-through text-slate-500 dark:text-slate-400' : 'text-slate-900 dark:text-white'}">${esc(item.title)}</span>
          <span class="text-[10px] font-semibold px-1.5 py-0.5 rounded-sm bg-slate-200/80 dark:bg-slate-700 text-slate-600 dark:text-slate-300">${esc(item.cadence)}</span>
        </span>
        <span class="block text-xs text-slate-600 dark:text-slate-400 leading-relaxed">${rich(item.detail)}</span>
      </span>
    </label>`;
}
