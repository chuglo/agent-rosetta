const FILES = {
  harnesses: 'harnesses.json',
  commands: 'commands.json',
  taskShapes: 'task_shapes.json',
  prompting: 'prompting.json',
  templates: 'templates.json',
  changes: 'updates.json',
  matrix: 'matrix.json',
  nuances: 'nuances.json'
};

const filled = value => value !== null && typeof value === 'object' && Object.keys(value).length > 0;

const list = value => Array.isArray(value) && value.every(filled);

// The top-level structure the views rely on.
const SHAPES = {
  harnesses: value => filled(value) && !Array.isArray(value) && Object.values(value).every(filled),
  commands: list,
  taskShapes: list,
  prompting: value => filled(value?.verificationDomains) && list(value.hygieneItems),
  templates: list,
  changes: list,
  matrix: value => [value?.categories, value?.signals, value?.templateCategories, value?.planContext].every(filled),
  nuances: value => [value?.orchestration, value?.pillars, value?.modelFamilies, value?.metaPrompting].every(filled)
};

async function loadCatalog(key) {
  const value = await loadJson(FILES[key]);
  if (!SHAPES[key](value)) throw new Error('unexpected format');
  return value;
}

async function loadJson(file) {
  // Revalidate on every visit, so a deploy that corrects data is not hidden by the browser cache.
  const response = await fetch(`./data/${file}`, { cache: 'no-cache' });
  if (!response.ok) throw new Error(`HTTP ${response.status}`);
  return response.json();
}

// upstream.json exists only on deployments where the scheduled check ran, so its absence is a
// normal state that the views report as "unavailable".
async function loadUpstream() {
  try {
    return await loadJson('upstream.json');
  } catch {
    return null;
  }
}

export async function loadData() {
  const keys = Object.keys(FILES);
  const upstreamLoad = loadUpstream();
  const results = await Promise.allSettled(keys.map(loadCatalog));
  const data = { upstream: await upstreamLoad };
  const errors = {};
  results.forEach((result, i) => {
    if (result.status === 'fulfilled') data[keys[i]] = result.value;
    else errors[keys[i]] = `data/${FILES[keys[i]]}: ${result.reason.message}`;
  });
  return { data, errors };
}
