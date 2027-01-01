import { esc } from '../dom.js';
import { CARD, cellClass, TABLE, TABLE_BODY, TABLE_HEAD } from '../ui.js';

const MATRIX_COLUMNS = ['Harness', 'Models', 'Instruction Files', 'Plan / Context', 'What’s New Check'];

export function renderMatrixView({ harnesses, matrix, nuances }) {
  const { orchestration } = nuances;
  return `
    <section class="${CARD} p-5 space-y-3">
      <h2 class="text-base font-bold">Cross-Harness Quick Reference Matrix</h2>
      ${table(MATRIX_COLUMNS, Object.values(harnesses).map(h => matrixRow(h, matrix.planContext[h.id] ?? [])))}
    </section>
    <section class="${CARD} p-5 space-y-3">
      <div class="flex flex-wrap items-center justify-between gap-2">
        <div>
          <h2 class="text-base font-bold">${esc(orchestration.title)}</h2>
          <p class="text-xs text-slate-500 dark:text-slate-400">${esc(orchestration.subtitle)}</p>
        </div>
        <span class="text-[11px] font-medium px-2.5 py-1 rounded-full bg-blue-50 text-blue-700 border border-blue-200 dark:bg-blue-950/60 dark:text-blue-300 dark:border-blue-800">${esc(orchestration.proTip)}</span>
      </div>
      ${table(orchestration.columns, orchestration.rows.map(row => row.map((text, i) => ({ text, classes: i === 0 ? 'font-semibold mono text-slate-900 dark:text-white' : '' }))))}
    </section>`;
}

function matrixRow(harness, planContext) {
  const mono = 'mono text-[11px] break-words';
  return [
    { text: harness.name, classes: 'font-semibold text-slate-900 dark:text-white' },
    { text: harness.models, classes: '' },
    { text: harness.rulesFiles, classes: mono },
    { text: planContext.join(', '), classes: mono },
    { text: harness.updateCmds.join(' · '), classes: mono }
  ];
}

function table(columns, rows) {
  return `
    <div class="overflow-x-auto thin-scrollbar" tabindex="0" role="region" aria-label="${esc(columns[0])} table">
      <table class="${TABLE} min-w-[56rem]">
        <thead><tr class="${TABLE_HEAD}">${columns.map((c, i) => `<th scope="col" class="${cellClass(i, columns.length)} font-semibold">${esc(c)}</th>`).join('')}</tr></thead>
        <tbody class="${TABLE_BODY}">
          ${rows.map(row => `<tr class="align-top">${row.map((cell, i) => `<td class="${cellClass(i, row.length)} ${cell.classes}">${esc(cell.text)}</td>`).join('')}</tr>`).join('')}
        </tbody>
      </table>
    </div>`;
}
