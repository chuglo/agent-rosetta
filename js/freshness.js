export const STALE_REVIEW_DAYS = 30;
export const STALE_CHECK_DAYS = 3;

const DAY_MS = 86_400_000;

function parseTime(value) {
  if (typeof value !== 'string') return null;
  const time = Date.parse(value);
  return Number.isNaN(time) ? null : time;
}

// A date more than a day ahead is a data error, not freshness. The one-day allowance covers
// reviewers whose local date is ahead of UTC.
export function ageInDays(value, now) {
  const time = parseTime(value);
  if (time === null) return null;
  const days = Math.floor((now - time) / DAY_MS);
  if (days < -1) return null;
  return Math.max(0, days);
}

export function reviewAge(lastVerified, now) {
  const days = ageInDays(lastVerified, now);
  return { date: days === null ? null : lastVerified, days, stale: days === null || days > STALE_REVIEW_DAYS };
}

export function oldestReview(harnesses, now) {
  const reviews = Object.values(harnesses).map(h => reviewAge(h.lastVerified, now));
  const undated = reviews.find(r => r.days === null);
  if (undated || !reviews.length) return { date: null, days: null, stale: true };
  return reviews.reduce((oldest, r) => (r.days > oldest.days ? r : oldest));
}

function strings(value) {
  return Array.isArray(value) ? value.filter(v => typeof v === 'string') : [];
}

function productState(product) {
  if (product.error || !product.latestVersion) return 'failed';
  if (product.behind === true) return 'behind';
  // Not behind is not enough: a withdrawn release leaves upstream older than the review.
  if (product.behind === false && product.latestVersion === product.reviewedVersion) return 'current';
  return 'unknown';
}

export function harnessUpstream(upstream, harnessId) {
  const entry = upstream?.harnesses?.[harnessId];
  if (!entry) return { state: 'unavailable', products: [], newCommands: [], removedCommands: [] };

  const products = (Array.isArray(entry.products) ? entry.products : [])
    .filter(p => p && typeof p === 'object')
    .map(p => ({ ...p, state: productState(p) }));
  const newCommands = strings(entry.newCommands);
  const removedCommands = strings(entry.removedCommands);
  const hasCommandLists = Array.isArray(entry.newCommands) && Array.isArray(entry.removedCommands);
  const states = products.map(p => p.state);

  let state = 'current';
  if (states.includes('behind') || newCommands.length || removedCommands.length) state = 'behind';
  else if (states.includes('failed') || entry.commandsError || !products.length) state = 'failed';
  else if (states.includes('unknown') || !hasCommandLists) state = 'unknown';

  return {
    state,
    products,
    newCommands,
    removedCommands,
    commandsUrl: entry.commandsUrl,
    commandsFailed: Boolean(entry.commandsError)
  };
}

export function upstreamCheck(upstream, now) {
  const days = ageInDays(upstream?.checkedAt, now);
  if (days === null) return { available: false, days: null, stale: true };
  return { available: true, checkedAt: upstream.checkedAt, days, stale: days > STALE_CHECK_DAYS };
}
