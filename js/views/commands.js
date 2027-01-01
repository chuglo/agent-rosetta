import { commandOnly, esc, externalLink, icon } from '../dom.js';
import { renderHarnessStatus } from '../harness-status.js';
import { searchCommands } from '../search.js';
import { CARD, categoryButtons, choiceButton, copyIconButton, emptyState, harnessButtons, TARGET_RING } from '../ui.js';
import { renderRecommender } from './recommender.js';

export function filterCommands(data, state) {
  const inScope = data.commands.filter(c =>
    (state.selectedHarness === 'all' || c.harness === state.selectedHarness) &&
    (state.selectedCategory === 'all' || c.cat === state.selectedCategory) &&
    (!state.hiddenGemsOnly || c.gem));
  return searchCommands(inScope, state.searchQuery, { harnesses: data.harnesses, categoryLabels: data.matrix?.categories });
}

export function renderCommandsView(data, state, now) {
  const results = filterCommands(data, state);
  const target = state.selectedCommand && results.find(c => c.cmd === state.selectedCommand);
  const harness = data.harnesses[state.selectedHarness];
  return `
    ${state.searchQuery.trim() ? '' : renderRecommender(data, state)}
    ${renderFilters(data, state, results.length)}
    ${harness ? renderSnapshot(harness, data.upstream, now) : ''}
    ${results.length
      ? `<section aria-label="Commands" class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">${results.map(c => renderCard(c, data.harnesses[c.harness], c === target)).join('')}</section>`
      : emptyState('No commands match your search and filters.')}`;
}

function renderFilters({ harnesses, commands, matrix }, state, resultCount) {
  return `
    <section aria-label="Filters" class="${CARD} p-4 space-y-3">
      <div class="flex flex-wrap items-center justify-between gap-2">
        ${harnessButtons(harnesses, commands, state.selectedHarness)}
        ${choiceButton({
          action: 'toggle-gems',
          value: 'gems',
          label: `${icon('star', 'w-3.5 h-3.5')}<span>Hidden Gems Only</span>`,
          active: state.hiddenGemsOnly,
          classes: 'px-3 py-1.5 rounded-full text-xs font-semibold flex items-center gap-1.5 border transition-colors',
          activeClasses: 'bg-amber-500 text-slate-950 border-amber-500 shadow-xs',
          idleClasses: 'bg-amber-50 dark:bg-amber-950/40 text-amber-800 dark:text-amber-300 border-amber-200 dark:border-amber-800 hover:bg-amber-100 dark:hover:bg-amber-900/50'
        })}
      </div>
      ${categoryButtons({
        name: 'Category',
        action: 'set-cat',
        allLabel: 'All Categories',
        labels: matrix?.categories,
        present: commands.map(c => c.cat),
        selected: state.selectedCategory,
        summary: `${resultCount} command${resultCount === 1 ? '' : 's'}`
      })}
    </section>`;
}

function renderCard(command, harness, isTarget) {
  return `
    <article ${isTarget ? 'data-target tabindex="-1"' : ''} class="${CARD} p-4 flex flex-col justify-between gap-3 hover:border-slate-300 dark:hover:border-slate-700 transition-all ${isTarget ? TARGET_RING : ''}">
      <div class="space-y-2.5">
        <div class="flex items-start justify-between gap-2">
          <div class="flex items-center gap-2 flex-wrap min-w-0">
            <code class="mono text-sm font-bold text-slate-900 dark:text-white bg-slate-100 dark:bg-slate-800 px-2 py-0.5 rounded-md break-all">${esc(command.cmd)}</code>
            ${command.gem ? `<span class="inline-flex items-center gap-0.5 text-[10px] font-semibold px-1.5 py-0.5 rounded-sm bg-amber-100 text-amber-800 dark:bg-amber-950 dark:text-amber-300">${icon('star', 'w-2.5 h-2.5')}Gem</span>` : ''}
          </div>
          ${copyIconButton(commandOnly(command.cmd))}
        </div>
        <div class="flex items-center gap-1.5 flex-wrap">
          <span class="text-[11px] font-medium px-2 py-0.5 rounded-full border ${esc(harness.badgeClass)}">${esc(harness.short)}</span>
          <span class="text-[11px] text-slate-500 dark:text-slate-400">${esc(command.surface)} · ${esc(command.tier)}</span>
        </div>
        <p class="text-xs sm:text-sm text-slate-700 dark:text-slate-300 leading-relaxed sm:leading-5">${esc(command.desc)}</p>
      </div>
      <div class="pt-2.5 border-t border-slate-100 dark:border-slate-800 text-xs text-slate-600 dark:text-slate-400 flex items-start gap-1.5">
        ${icon('lightbulb', 'w-3.5 h-3.5 text-amber-500 shrink-0 mt-0.5')}
        <span>${esc(command.tip)}</span>
      </div>
    </article>`;
}

function renderSnapshot(h, upstream, now) {
  const heading = 'font-semibold uppercase tracking-wider text-[11px]';
  const fact = (label, value, classes = '') => `<p class="text-slate-700 dark:text-slate-300 leading-relaxed"><strong class="text-slate-900 dark:text-white">${label}:</strong> <span class="${classes}">${esc(value)}</span></p>`;
  return `
    <section aria-label="${esc(h.name)} snapshot" class="${CARD} p-5 space-y-4">
      <div class="flex flex-wrap items-center justify-between gap-2">
        <div class="flex items-center gap-2.5 flex-wrap">
          <span class="w-3 h-3 rounded-full ${esc(h.dotClass)}"></span>
          <h2 class="text-base font-bold">${esc(h.name)}</h2>
          <span class="text-xs px-2 py-0.5 rounded-full border ${esc(h.badgeClass)}">${esc(h.version)}</span>
        </div>
        <div class="flex flex-wrap gap-3">${h.links.slice(0, 2).map(l => externalLink(l.url, l.label)).join('')}</div>
      </div>
      <div class="pb-3 border-b border-slate-100 dark:border-slate-800">${renderHarnessStatus(h, upstream, now)}</div>
      <div class="grid grid-cols-1 lg:grid-cols-3 gap-4 text-xs">
        <div class="space-y-2">
          <h3 class="${heading} text-slate-500 dark:text-slate-400">Models &amp; Surfaces</h3>
          ${fact('Models', h.models)}
          ${fact('Surfaces', h.surfaces)}
          ${fact('Rules/Config', h.rulesFiles, 'mono text-[11px] break-words')}
        </div>
        <div class="space-y-2">
          <h3 class="${heading} text-slate-500 dark:text-slate-400">Power Shortcuts</h3>
          <ul class="space-y-1.5">
            ${h.shortcuts.map(s => `
              <li class="flex items-start gap-2">
                <kbd class="mono text-[11px] font-semibold px-1.5 py-0.5 rounded-sm bg-slate-100 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 shrink-0">${esc(s.keys)}</kbd>
                <span class="text-slate-700 dark:text-slate-300">${esc(s.desc)}</span>
              </li>`).join('')}
          </ul>
        </div>
        <div class="space-y-2">
          <h3 class="${heading} text-rose-600 dark:text-rose-400">Practitioner Watch-Outs</h3>
          <ul class="space-y-1.5">
            ${h.traps.map(t => `
              <li class="flex items-start gap-1.5 text-slate-700 dark:text-slate-300">
                ${icon('triangle-exclamation-point', 'w-3.5 h-3.5 text-rose-500 shrink-0 mt-0.5')}
                <span>${esc(t)}</span>
              </li>`).join('')}
          </ul>
        </div>
      </div>
    </section>`;
}
