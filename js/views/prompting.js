import { esc, icon, rich } from '../dom.js';
import { CARD, cellClass, choiceButton, TABLE, TABLE_BODY, TABLE_HEAD } from '../ui.js';

const FAMILY_TONES = {
  amber: 'text-amber-700 dark:text-amber-300',
  blue: 'text-blue-700 dark:text-blue-300',
  emerald: 'text-emerald-700 dark:text-emerald-300'
};
const PILLAR_ICON_TONES = ['text-amber-500', 'text-blue-500', 'text-emerald-500'];

export function renderPromptingView({ prompting, nuances }, state) {
  return `
    <section class="bg-linear-to-r/srgb from-slate-900 to-indigo-950 text-white rounded-2xl p-5 shadow-xs">
      <div class="space-y-1 max-w-3xl">
        <span class="text-[11px] font-semibold uppercase tracking-wider text-indigo-300">General-Purpose Agentic Prompting</span>
        <h2 class="text-lg font-bold mt-1">Universal Pillars Across Research, Writing, Planning, Automation &amp; Code</h2>
        <p class="text-xs sm:text-sm text-slate-300">Frontier harnesses fail for the same reasons whether you’re writing a strategy memo, running browser workflows, or shipping code: vague verification, bloated context, premature execution, and overlapping ownership.</p>
      </div>
    </section>
    ${renderVerification(prompting.verificationDomains, state.selectedVerificationDomain)}
    <section class="grid grid-cols-1 md:grid-cols-3 gap-4">${nuances.pillars.map(renderPillar).join('')}</section>
    ${renderFamilies(nuances.modelFamilies)}`;
}

function renderVerification(domains, selected) {
  const active = domains[selected] ? selected : Object.keys(domains)[0];
  const domain = domains[active];
  return `
    <section class="${CARD} p-5 space-y-4">
      <div class="flex flex-wrap items-center justify-between gap-2">
        <div>
          <h3 class="text-base font-bold">1. Verification-First Prompting (Define "Done" Up Front)</h3>
          <p class="text-xs text-slate-500 dark:text-slate-400">Agents stop when output looks done. Pair every request with a check the agent can run—or a rubric you can audit.</p>
        </div>
        <div role="group" aria-label="Kind of work" class="flex flex-wrap gap-1.5">
          ${Object.entries(domains).map(([id, d]) => choiceButton({
            action: 'set-vdomain',
            value: id,
            label: esc(d.title),
            active: id === active,
            classes: 'px-2.5 py-1 rounded-lg text-xs font-medium border transition-colors',
            activeClasses: 'bg-slate-900 text-white border-slate-900 dark:bg-indigo-600 dark:border-indigo-600',
            idleClasses: 'bg-slate-50 dark:bg-slate-800 text-slate-700 dark:text-slate-300 border-slate-200 dark:border-slate-700 hover:bg-slate-100 dark:hover:bg-slate-700'
          })).join('')}
        </div>
      </div>
      <div class="p-4 rounded-xl bg-slate-50 dark:bg-slate-800/60 border border-slate-200 dark:border-slate-700 space-y-2">
        <div class="flex items-center gap-2 font-semibold text-sm text-slate-900 dark:text-white">
          ${icon(domain.icon, 'w-4 h-4 text-indigo-600 dark:text-indigo-400')}
          <span>${esc(domain.title)}</span>
        </div>
        <ul class="space-y-1.5 text-xs sm:text-sm text-slate-700 dark:text-slate-300">
          ${domain.bullets.map(b => `<li class="flex items-start gap-2">${icon('check', 'w-4 h-4 text-emerald-500 shrink-0 mt-0.5')}<span>${rich(b)}</span></li>`).join('')}
        </ul>
      </div>
    </section>`;
}

function renderPillar(pillar, index) {
  return `
    <div class="${CARD} p-5 space-y-2.5">
      <h3 class="flex items-center gap-2 text-slate-900 dark:text-white font-bold text-sm">
        ${icon(pillar.icon, `w-4 h-4 ${PILLAR_ICON_TONES[index % PILLAR_ICON_TONES.length]}`)}
        <span>${index + 2}. ${esc(pillar.title)}</span>
      </h3>
      <ul class="space-y-2 text-xs text-slate-700 dark:text-slate-300 leading-relaxed">${pillar.items.map(i => `<li>${rich(i)}</li>`).join('')}</ul>
    </div>`;
}

function renderFamilies({ title, subtitle, families, rows }) {
  const count = families.length + 1;
  return `
    <section class="${CARD} p-5 space-y-3">
      <div>
        <h3 class="text-base font-bold">${esc(title)}</h3>
        <p class="text-xs text-slate-500 dark:text-slate-400">${esc(subtitle)}</p>
      </div>
      <div class="overflow-x-auto thin-scrollbar" tabindex="0" role="region" aria-label="Model family table">
        <table class="${TABLE} min-w-[48rem]">
          <thead>
            <tr class="${TABLE_HEAD}">
              <th scope="col" class="${cellClass(0, count)} font-semibold">Dimension</th>
              ${families.map((f, i) => `<th scope="col" class="${cellClass(i + 1, count)} font-semibold ${FAMILY_TONES[f.tone] ?? ''}">${esc(f.label)}</th>`).join('')}
            </tr>
          </thead>
          <tbody class="${TABLE_BODY}">
            ${rows.map(r => `
              <tr class="align-top">
                <th scope="row" class="${cellClass(0, count)} font-semibold text-slate-900 dark:text-white">${esc(r.dimension)}</th>
                ${r.cells.map((c, i) => `<td class="${cellClass(i + 1, count)}">${rich(c)}</td>`).join('')}
              </tr>`).join('')}
          </tbody>
        </table>
      </div>
    </section>`;
}
