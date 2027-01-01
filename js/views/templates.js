import { esc, icon, rich } from '../dom.js';
import { matchesAllWords } from '../search.js';
import { CARD, choiceButton, emptyState } from '../ui.js';

const MODES = {
  'same-model': { label: 'Use Own Model', card: 'bg-blue-50/70 dark:bg-blue-950/30 border-blue-200 dark:border-blue-900', title: 'text-blue-900 dark:text-blue-200' },
  'cross-model': { label: 'Use Cross-Model', card: 'bg-indigo-50/70 dark:bg-indigo-950/30 border-indigo-200 dark:border-indigo-900', title: 'text-indigo-900 dark:text-indigo-200' }
};

export function filterTemplates({ templates }, state) {
  return templates.filter(t =>
    (state.templateFilter === 'all' || t.cat === state.templateFilter) &&
    matchesAllWords(`${t.title} ${t.tag} ${t.when} ${t.body}`, state.searchQuery));
}

export function renderTemplatesView(data, state) {
  const { templates, matrix, nuances } = data;
  const results = filterTemplates(data, state);
  const filters = [
    { id: 'all', label: `All (${templates.length})` },
    ...[...new Set(templates.map(t => t.cat))].map(id => ({ id, label: matrix.templateCategories[id] ?? id }))
  ];
  return `
    ${renderMetaPrompting(nuances.metaPrompting, state.metaPromptMode)}
    <section class="space-y-4">
      <div class="flex flex-wrap items-center justify-between gap-2">
        <h2 class="text-base font-bold">${templates.length} Copy-Pasteable General-Purpose Prompt Templates</h2>
        <div role="group" aria-label="Template category" class="flex flex-wrap gap-1.5">
          ${filters.map(f => choiceButton({
            action: 'set-tfilter',
            value: f.id,
            label: esc(f.label),
            active: state.templateFilter === f.id,
            classes: 'px-2.5 py-1 rounded-lg text-xs font-medium transition-colors',
            activeClasses: 'bg-slate-900 text-white dark:bg-indigo-600',
            idleClasses: 'bg-white dark:bg-slate-900 text-slate-600 dark:text-slate-300 border border-slate-200 dark:border-slate-800 hover:bg-slate-100 dark:hover:bg-slate-800'
          })).join('')}
        </div>
      </div>
      ${results.length
        ? `<div class="grid grid-cols-1 lg:grid-cols-2 gap-4">${results.map(renderTemplate).join('')}</div>`
        : emptyState('No templates match your search and filters.')}
    </section>`;
}

function renderMetaPrompting(modes, selected) {
  const style = MODES[selected];
  return `
    <section class="${CARD} p-5 space-y-4">
      <div class="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h2 class="text-base sm:text-lg font-bold">Meta-Prompting: Own Model vs. Cross-Model</h2>
          <p class="text-xs sm:text-sm text-slate-500 dark:text-slate-400">When to let a harness refine its own prompts vs. bringing in a second model family.</p>
        </div>
        <div role="group" aria-label="Meta-prompting mode" class="inline-flex rounded-xl p-1 bg-slate-100 dark:bg-slate-800 border border-slate-200 dark:border-slate-700">
          ${Object.entries(MODES).map(([id, m]) => choiceButton({
            action: 'set-metaprompt',
            value: id,
            label: m.label,
            active: id === selected,
            classes: 'px-3 py-1.5 rounded-lg text-xs font-semibold transition-colors',
            activeClasses: 'bg-white dark:bg-slate-900 text-slate-900 dark:text-white shadow-xs',
            idleClasses: 'text-slate-600 dark:text-slate-400'
          })).join('')}
        </div>
      </div>
      <div class="grid grid-cols-1 md:grid-cols-3 gap-3 text-xs">
        ${modes[selected].map((m, i) => `
          <div class="p-4 rounded-xl border space-y-1.5 ${style.card}">
            <h3 class="font-bold ${style.title}">${i + 1}. ${esc(m.title)}</h3>
            <p class="text-slate-700 dark:text-slate-300 leading-relaxed">${rich(m.body)}</p>
          </div>`).join('')}
      </div>
    </section>`;
}

function renderTemplate(t) {
  return `
    <article class="${CARD} p-5 space-y-2.5">
      <div class="flex items-start justify-between gap-2">
        <div>
          <span class="text-[11px] font-semibold px-2 py-0.5 rounded-full bg-indigo-50 text-indigo-700 dark:bg-indigo-950/60 dark:text-indigo-300">${esc(t.tag)}</span>
          <h3 class="text-sm sm:text-base font-bold mt-1.5">${esc(t.title)}</h3>
        </div>
        <button type="button" data-action="copy" data-copy="${esc(t.body)}" data-label="${esc(t.title)}" aria-label="Copy ${esc(t.title)}" class="px-3 py-1.5 rounded-lg text-xs font-semibold bg-slate-900 dark:bg-indigo-600 text-white hover:bg-slate-800 dark:hover:bg-indigo-500 flex items-center gap-1.5 shrink-0 transition-colors">
          ${icon('copy', 'w-3.5 h-3.5')}
          <span>Copy</span>
        </button>
      </div>
      <p class="text-xs text-slate-500 dark:text-slate-400">${esc(t.when)}</p>
      <pre class="mono text-[11px] sm:text-xs bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800 rounded-xl p-3.5 overflow-x-auto whitespace-pre-wrap text-slate-800 dark:text-slate-200 leading-relaxed sm:leading-4">${esc(t.body)}</pre>
    </article>`;
}
