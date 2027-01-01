import { loadData } from './data.js';
import { copyText, drawIcons, esc, showToast } from './dom.js';
import { oldestReview } from './freshness.js';
import { badgeClasses, reviewText } from './harness-status.js';
import { fromHash, ROUTE_DEFAULTS, toHash } from './route.js';
import { loadPreferences, savePreferences } from './preferences.js';
import { filterChanges, renderChangesView } from './views/changes.js';
import { filterCommands, renderCommandsView } from './views/commands.js';
import { renderMatrixView } from './views/matrix.js';
import { renderPromptingView } from './views/prompting.js';
import { filterTemplates, renderTemplatesView } from './views/templates.js';
import { renderUpdatesView } from './views/updates.js';

const VIEWS = {
  commands: { render: renderCommandsView, needs: ['harnesses', 'commands'], count: filterCommands, noun: 'command' },
  changes: { render: renderChangesView, needs: ['harnesses', 'changes'], count: filterChanges, noun: 'workflow shift' },
  matrix: { render: renderMatrixView, needs: ['harnesses', 'matrix', 'nuances'] },
  prompting: { render: renderPromptingView, needs: ['prompting', 'nuances'] },
  templates: { render: renderTemplatesView, needs: ['templates', 'matrix', 'nuances'], count: filterTemplates, noun: 'template' },
  updates: { render: renderUpdatesView, needs: ['harnesses', 'prompting'] }
};

const NAV_BASE = 'nav-tab px-3 py-1.5 rounded-lg text-xs sm:text-sm whitespace-nowrap flex items-center gap-1.5 transition-colors';
const NAV_ACTIVE = 'font-semibold bg-slate-900 text-white dark:bg-indigo-600 dark:text-white shadow-sm';
const NAV_IDLE = 'font-medium text-slate-600 dark:text-slate-300 hover:bg-slate-100 dark:hover:bg-slate-800';

// Filters that are not part of the URL and could hide the card a link points to.
const UNFILTERED = { selectedCategory: 'all', selectedSignal: 'all', hiddenGemsOnly: false, templateFilter: 'all' };

const main = document.getElementById('appMain');
const searchInput = document.getElementById('globalSearch');
const clearSearchBtn = document.getElementById('clearSearchBtn');
const themeToggleBtn = document.getElementById('themeToggleBtn');

const state = {
  ...ROUTE_DEFAULTS,
  ...UNFILTERED,
  selectedVerificationDomain: 'research',
  metaPromptMode: 'same-model',
  ...loadPreferences()
};

let data = {};
let errors = {};

function applyTheme() {
  document.documentElement.classList.toggle('dark', state.darkMode);
  themeToggleBtn.setAttribute('aria-pressed', String(state.darkMode));
  themeToggleBtn.innerHTML = `<i data-lucide="${state.darkMode ? 'sun' : 'moon'}" class="w-4 h-4" aria-hidden="true"></i>`;
}

function renderNav() {
  for (const btn of document.querySelectorAll('.nav-tab')) {
    const active = btn.dataset.tab === state.activeTab;
    btn.className = `${NAV_BASE} ${active ? NAV_ACTIVE : NAV_IDLE}`;
    if (!active) {
      btn.removeAttribute('aria-current');
    } else if (!btn.hasAttribute('aria-current')) {
      btn.setAttribute('aria-current', 'page');
      btn.scrollIntoView({ block: 'nearest', inline: 'center' });
    }
  }
}

function renderChangesCount() {
  const badge = document.getElementById('changesCount');
  badge.hidden = !data.changes;
  badge.textContent = data.changes?.length ?? '';
}

function renderBadge(now) {
  const badge = document.getElementById('verifiedBadge');
  if (!data.harnesses) return;
  const review = oldestReview(data.harnesses, now);
  badge.className = badgeClasses(review.stale);
  badge.textContent = `Oldest verification: ${reviewText(review)}`;
}

function renderLoadError(messages) {
  return `
    <div role="alert" class="bg-white dark:bg-slate-900 rounded-2xl border border-rose-200 dark:border-rose-800 p-6 space-y-2">
      <h2 class="text-sm font-bold text-rose-700 dark:text-rose-300">This section could not load</h2>
      <ul class="text-xs text-slate-600 dark:text-slate-400">${messages.map(m => `<li class="mono">${esc(m)}</li>`).join('')}</ul>
      <p class="text-xs text-slate-600 dark:text-slate-400">Reload the page to try again.</p>
    </div>`;
}

// render() replaces the whole view, so the focused control has to be found again afterwards.
function focusedControl() {
  const el = document.activeElement;
  if (!main.contains(el) || !el.dataset.action) return null;
  const { action, val, copy } = el.dataset;
  return () => [...main.querySelectorAll('[data-action]')]
    .find(c => c.dataset.action === action && c.dataset.val === val && c.dataset.copy === copy)
    ?.focus({ preventScroll: true });
}

function announceResults(view) {
  const status = document.getElementById('resultStatus');
  if (!state.searchQuery.trim() || !view.count) {
    status.textContent = '';
    return;
  }
  const count = view.count(data, state).length;
  status.textContent = `${count} ${view.noun}${count === 1 ? '' : 's'} found`;
}

// Data with a broken entry gets the same message as a file that did not load.
function renderView(view, now) {
  const messages = view.needs.filter(key => errors[key]).map(key => errors[key]);
  if (!messages.length) {
    try {
      main.innerHTML = view.render(data, state, now);
      announceResults(view);
      return;
    } catch (error) {
      console.error(error);
      messages.push(`Unexpected data: ${error.message}`);
    }
  }
  main.innerHTML = renderLoadError(messages);
}

function render() {
  const now = Date.now();
  const restoreFocus = focusedControl();

  renderNav();
  renderBadge(now);
  renderChangesCount();
  if (document.activeElement !== searchInput) searchInput.value = state.searchQuery;
  clearSearchBtn.classList.toggle('hidden', !state.searchQuery);
  renderView(VIEWS[state.activeTab], now);
  drawIcons();
  restoreFocus?.();
}

// A linked card stays highlighted only until the next interaction.
function update(changes, { replace = false } = {}) {
  Object.assign(state, { selectedCommand: '', selectedChange: '' }, changes);
  const url = location.pathname + location.search + toHash(state);
  if (toHash(state) !== location.hash) history[replace ? 'replaceState' : 'pushState'](null, '', url);
  render();
}

function showTarget() {
  const target = main.querySelector('[data-target]');
  target?.scrollIntoView({ block: 'center', behavior: 'instant' });
  target?.focus({ preventScroll: true });
}

function applyRoute() {
  Object.assign(state, fromHash(location.hash, {
    activeTab: Object.keys(VIEWS),
    selectedHarness: ['all', ...Object.keys(data.harnesses ?? {})],
    selectedTaskShape: (data.taskShapes ?? []).map(s => s.id),
    selectedCommand: (data.commands ?? []).map(c => c.cmd),
    selectedChange: (data.changes ?? []).map(c => c.id)
  }));
  if (state.selectedCommand || state.selectedChange) Object.assign(state, UNFILTERED);
  searchInput.value = state.searchQuery;
  render();
  showTarget();
}

const ACTIONS = {
  'set-harness': value => update({ selectedHarness: value }),
  'set-shape': value => update({ selectedTaskShape: value === state.selectedTaskShape ? '' : value }),
  'set-signal': value => update({ selectedSignal: value }),
  'set-cat': value => update({ selectedCategory: value }),
  'toggle-gems': () => update({ hiddenGemsOnly: !state.hiddenGemsOnly }),
  'set-vdomain': value => update({ selectedVerificationDomain: value }),
  'set-metaprompt': value => update({ metaPromptMode: value }),
  'set-tfilter': value => update({ templateFilter: value }),
  'reset-filters': () => {
    update({ ...UNFILTERED, selectedHarness: 'all', searchQuery: '' });
    searchInput.focus();
  },
  'jump-cmd': (value, { harness }) => {
    update({ ...UNFILTERED, activeTab: 'commands', selectedHarness: harness, selectedCommand: value, searchQuery: '' });
    showTarget();
  },
  'reset-hygiene': () => {
    update({ hygieneChecklist: {} });
    savePreferences(state);
    showToast('Checklist reset');
  }
};

document.getElementById('primaryNav').addEventListener('click', e => {
  const btn = e.target.closest('.nav-tab');
  if (btn) update({ activeTab: btn.dataset.tab });
});

searchInput.addEventListener('input', () => {
  // One history entry per search, not one per keystroke.
  const continuing = Boolean(state.searchQuery);
  const searchable = Boolean(VIEWS[state.activeTab].count);
  update({ searchQuery: searchInput.value, activeTab: searchable || !searchInput.value.trim() ? state.activeTab : 'commands' }, { replace: continuing });
});

clearSearchBtn.addEventListener('click', () => {
  update({ searchQuery: '' });
  searchInput.value = '';
  searchInput.focus();
});

themeToggleBtn.addEventListener('click', () => {
  state.darkMode = !state.darkMode;
  savePreferences(state);
  applyTheme();
  drawIcons();
});

main.addEventListener('click', e => {
  const target = e.target.closest('[data-action]');
  if (!target) return;
  const { action, val, copy, label } = target.dataset;
  if (action === 'copy') copyText(copy, label);
  else ACTIONS[action]?.(val, target.dataset);
});

main.addEventListener('change', e => {
  const target = e.target.closest('[data-action="toggle-hygiene"]');
  if (!target) return;
  update({ hygieneChecklist: { ...state.hygieneChecklist, [target.dataset.val]: target.checked } });
  savePreferences(state);
});

window.addEventListener('popstate', applyRoute);

applyTheme();
({ data, errors } = await loadData());
applyRoute();
