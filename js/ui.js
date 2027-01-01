import { esc, icon } from './dom.js';

export const CARD = 'bg-white dark:bg-slate-900 rounded-2xl border border-slate-200 dark:border-slate-800 shadow-sm';
export const TABLE = 'w-full text-left border-collapse text-xs';
export const TABLE_HEAD = 'border-b border-slate-200 dark:border-slate-700 text-slate-500 dark:text-slate-400';
export const TABLE_BODY = 'divide-y divide-slate-100 dark:divide-slate-800 text-slate-700 dark:text-slate-300';

export function cellClass(index, count) {
  if (index === 0) return 'py-2.5 pr-3';
  return index === count - 1 ? 'py-2.5 pl-3' : 'py-2.5 px-3';
}

export function choiceButton({ action, value, label, active, classes, activeClasses, idleClasses }) {
  return `<button type="button" data-action="${action}" data-val="${esc(value)}" aria-pressed="${active}" class="${classes} ${active ? activeClasses : idleClasses}">${label}</button>`;
}

export function copyIconButton(text, size = 'w-3.5 h-3.5') {
  return `<button type="button" data-action="copy" data-copy="${esc(text)}" data-label="${esc(text)}" aria-label="Copy ${esc(text)}" title="Copy ${esc(text)}" class="p-1.5 rounded-lg text-slate-500 dark:text-slate-400 hover:text-slate-700 dark:hover:text-slate-200 hover:bg-slate-100 dark:hover:bg-slate-800 shrink-0 transition-colors">${icon('copy', size)}</button>`;
}

export function copyChip(text) {
  return `<button type="button" data-action="copy" data-copy="${esc(text)}" data-label="${esc(text)}" aria-label="Copy ${esc(text)}" class="mono text-[11px] text-left break-all px-2 py-1 rounded-md bg-slate-100 dark:bg-slate-800 hover:bg-slate-200 dark:hover:bg-slate-700 text-slate-800 dark:text-slate-200 inline-flex items-center gap-1 transition-colors"><span>${esc(text)}</span>${icon('copy', 'w-3 h-3 opacity-60 shrink-0')}</button>`;
}

export function emptyState(message) {
  return `
    <div class="${CARD} p-10 text-center space-y-2">
      ${icon('search-x', 'w-8 h-8 text-slate-400 mx-auto')}
      <p class="text-sm font-medium text-slate-700 dark:text-slate-300">${esc(message)}</p>
      <button type="button" data-action="reset-filters" class="mt-2 px-3 py-1.5 rounded-lg text-xs font-medium bg-indigo-600 text-white hover:bg-indigo-700">Reset Filters</button>
    </div>`;
}

export const TARGET_RING = 'ring-2 ring-indigo-500 focus:outline-none';

export function harnessButtons(harnesses, items, selected) {
  const options = [
    { id: 'all', label: 'All Harnesses', count: items.length },
    ...Object.values(harnesses).map(h => ({ id: h.id, label: h.short, count: items.filter(i => i.harness === h.id).length }))
  ];
  return `
    <div role="group" aria-label="Harness" class="flex flex-wrap items-center gap-1.5">
      ${options.map(o => choiceButton({
        action: 'set-harness',
        value: o.id,
        label: `${esc(o.label)} <span class="opacity-70 ml-1">${o.count}</span>`,
        active: selected === o.id,
        classes: 'px-3 py-1.5 rounded-full text-xs font-medium transition-colors border',
        activeClasses: 'bg-slate-900 text-white border-slate-900 dark:bg-indigo-600 dark:border-indigo-600',
        idleClasses: 'bg-slate-50 dark:bg-slate-800 text-slate-700 dark:text-slate-300 border-slate-200 dark:border-slate-700 hover:bg-slate-100 dark:hover:bg-slate-700'
      })).join('')}
    </div>`;
}

// `labels` sets the order and wording; a value it does not know is still shown, by its id.
export function categoryButtons({ name, action, allLabel, labels = {}, present, selected, summary }) {
  const ids = new Set(present);
  const ordered = [...Object.keys(labels).filter(id => ids.has(id)), ...[...ids].filter(id => !labels[id])];
  const options = [{ id: 'all', label: allLabel }, ...ordered.map(id => ({ id, label: labels[id] ?? id }))];
  return `
    <div role="group" aria-label="${name}" class="flex flex-wrap items-center gap-1.5 pt-2 border-t border-slate-100 dark:border-slate-800">
      ${options.map(o => choiceButton({
        action,
        value: o.id,
        label: esc(o.label),
        active: selected === o.id,
        classes: 'px-2.5 py-1 rounded-lg text-xs font-medium transition-colors',
        activeClasses: 'bg-indigo-50 text-indigo-700 dark:bg-indigo-950 dark:text-indigo-300 ring-1 ring-indigo-300 dark:ring-indigo-700',
        idleClasses: 'text-slate-600 dark:text-slate-400 hover:bg-slate-100 dark:hover:bg-slate-800'
      })).join('')}
      <span class="ml-auto text-xs text-slate-500 dark:text-slate-400 font-medium">${summary}</span>
    </div>`;
}
