// The shareable part of the UI state, kept in the URL hash: #tab=commands&harness=claude&q=rewind
// feed.xml links to #tab=changes&change=<id>, so renaming those two breaks links already published.
const FIELDS = {
  activeTab: 'tab',
  selectedHarness: 'harness',
  selectedTaskShape: 'task',
  selectedCommand: 'cmd',
  selectedChange: 'change',
  searchQuery: 'q'
};

export const ROUTE_DEFAULTS = {
  activeTab: 'commands',
  selectedHarness: 'all',
  selectedTaskShape: '',
  selectedCommand: '',
  selectedChange: '',
  searchQuery: ''
};

export function toHash(state) {
  const params = new URLSearchParams();
  for (const [field, param] of Object.entries(FIELDS)) {
    if (state[field] !== ROUTE_DEFAULTS[field]) params.set(param, state[field]);
  }
  const query = params.toString();
  return query ? `#${query}` : '';
}

// `allowed` maps a field to its valid values, so a mistyped or outdated link opens the default view.
export function fromHash(hash, allowed) {
  const params = new URLSearchParams(hash.replace(/^#/, ''));
  const route = { ...ROUTE_DEFAULTS };
  for (const [field, param] of Object.entries(FIELDS)) {
    const value = params.get(param);
    if (value === null) continue;
    if (allowed[field] && !allowed[field].includes(value)) continue;
    route[field] = value;
  }
  return route;
}
