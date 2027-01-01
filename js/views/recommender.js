import { commandOnly, esc, icon } from '../dom.js';
import { CARD, choiceButton, copyChip, copyIconButton } from '../ui.js';

export function renderRecommender({ harnesses, taskShapes }, state) {
  if (!taskShapes?.length) return '';
  const active = taskShapes.find(t => t.id === state.selectedTaskShape);
  return `
    <section aria-label="Task recommender" class="${CARD} p-5 space-y-4">
      <div>
        <h2 class="text-base sm:text-lg font-bold">What are you trying to do?</h2>
        <p class="text-xs sm:text-sm text-slate-500 dark:text-slate-400 mt-0.5">Pick the shape of your task to see which command fits it in each harness, or search above by what the command did.</p>
      </div>
      <div role="group" aria-label="Task" class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-2">
        ${taskShapes.map(shape => shapeButton(shape, shape === active)).join('')}
      </div>
      ${active ? renderPicks(active, harnesses) : ''}
    </section>`;
}

function shapeButton(shape, active) {
  return choiceButton({
    action: 'set-shape',
    value: shape.id,
    label: `${icon(shape.icon, `w-4 h-4 mt-0.5 shrink-0 ${active ? 'text-indigo-600 dark:text-indigo-400' : 'text-slate-400'}`)}<span class="text-xs font-semibold">${esc(shape.label)}</span>`,
    active,
    classes: 'text-left p-3 rounded-xl border transition-all flex items-start gap-2.5',
    activeClasses: 'bg-indigo-50 dark:bg-indigo-950/60 border-indigo-400 dark:border-indigo-600 ring-1 ring-indigo-400 dark:ring-indigo-600 text-indigo-950 dark:text-indigo-100',
    idleClasses: 'bg-slate-50 dark:bg-slate-800/50 border-slate-200 dark:border-slate-800 hover:bg-slate-100 dark:hover:bg-slate-800 text-slate-700 dark:text-slate-300'
  });
}

function renderPicks(shape, harnesses) {
  const picked = Object.values(harnesses).filter(h => shape.picks[h.id]);
  const missing = Object.values(harnesses).filter(h => !shape.picks[h.id]);
  return `
    <div class="p-4 rounded-xl bg-slate-50 dark:bg-slate-800/70 border border-slate-200 dark:border-slate-700 space-y-3">
      <p class="text-xs sm:text-sm text-slate-700 dark:text-slate-300">${esc(shape.summary)}</p>
      <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3">${picked.map(h => renderPick(h, shape.picks[h.id])).join('')}</div>
      ${missing.length ? `<p class="text-xs text-slate-500 dark:text-slate-400">No recommendation recorded for ${esc(missing.map(h => h.short).join(', '))}.</p>` : ''}
    </div>`;
}

function renderPick(harness, pick) {
  const commands = [...new Set((pick.commands ?? []).map(commandOnly))];
  // The bare icon copies what is printed beside it; anything else needs a chip that says what it copies.
  const iconSuffices = commands.length === 1 && `${pick.cmd} `.startsWith(`${commands[0]} `);
  return `
    <div class="bg-white dark:bg-slate-900 rounded-xl p-3 border border-slate-200 dark:border-slate-700 space-y-1.5">
      <span class="text-[11px] font-semibold px-2 py-0.5 rounded-full border ${esc(harness.badgeClass)}">${esc(harness.short)}</span>
      <div class="flex items-center justify-between gap-1 pt-2.5">
        <code class="mono text-xs font-bold text-slate-900 dark:text-white break-words min-w-0">${esc(pick.cmd)}</code>
        ${iconSuffices ? copyIconButton(commands[0], 'w-3 h-3') : ''}
      </div>
      ${commands.length && !iconSuffices ? `<div class="flex flex-wrap gap-1">${commands.map(copyChip).join('')}</div>` : ''}
      <p class="text-[11px] text-slate-600 dark:text-slate-400 leading-snug">${esc(pick.note)}</p>
    </div>`;
}
