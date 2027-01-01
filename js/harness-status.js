import { esc, externalLink, formatDate, icon } from './dom.js';
import { harnessUpstream, reviewAge, upstreamCheck } from './freshness.js';

const TONES = {
  ok: 'bg-emerald-50 text-emerald-700 border-emerald-200 dark:bg-emerald-950/60 dark:text-emerald-300 dark:border-emerald-800',
  warn: 'bg-amber-50 text-amber-800 border-amber-200 dark:bg-amber-950/60 dark:text-amber-300 dark:border-amber-800',
  neutral: 'bg-slate-100 text-slate-700 border-slate-200 dark:bg-slate-800 dark:text-slate-300 dark:border-slate-700'
};

const STATE_PILLS = {
  current: ['ok', 'Matches latest upstream check'],
  behind: ['warn', 'Upstream has unreviewed changes'],
  failed: ['warn', 'Upstream check failed'],
  unknown: ['neutral', 'Upstream status unclear'],
  unavailable: ['neutral', 'Upstream check unavailable']
};

const MAX_LISTED = 12;

function pill(tone, text) {
  return `<span class="inline-block text-[11px] font-medium px-2 py-0.5 rounded-full border ${TONES[tone]}">${esc(text)}</span>`;
}

export function reviewText({ date, days, stale }) {
  if (days === null) return 'unknown';
  return stale ? `${formatDate(date)} (${days} days ago)` : formatDate(date);
}

function productLine(p) {
  const label = esc(p.label || p.product);
  const reviewed = esc(p.reviewedVersion || 'unknown');
  const latest = externalLink(p.url, p.latestVersion);
  const published = p.publishedAt && !Number.isNaN(Date.parse(p.publishedAt)) ? ` (${formatDate(p.publishedAt)})` : '';
  const text = {
    current: `matches the reviewed version, ${reviewed}`,
    behind: `reviewed ${reviewed}, latest ${latest}${published}`,
    unknown: `reviewed ${reviewed}, upstream lists ${latest}${published}; not comparable`,
    failed: `check failed; reviewed ${reviewed}, ${p.latestVersion ? `upstream lists ${latest}` : 'latest unknown'}`
  }[p.state];
  return `<li class="break-words"><strong>${label}:</strong> ${text}</li>`;
}

function commandList(title, commands) {
  if (!commands.length) return '';
  const extra = commands.length - MAX_LISTED;
  return `
    <div class="space-y-1">
      <p class="font-semibold">${title}</p>
      <p class="flex flex-wrap gap-1">${commands.slice(0, MAX_LISTED).map(c => `<code class="mono text-[11px] px-1.5 py-0.5 rounded-sm bg-slate-100 dark:bg-slate-800 break-all">${esc(c)}</code>`).join('')}${extra > 0 ? `<span>and ${extra} more</span>` : ''}</p>
    </div>`;
}

export function renderHarnessStatus(harness, upstream, now) {
  const review = reviewAge(harness.lastVerified, now);
  const check = upstreamCheck(upstream, now);
  const status = harnessUpstream(check.available ? upstream : null, harness.id);
  // An old "matches" result says nothing about today, so it must not be shown in green.
  const [tone, text] = status.state === 'current' && check.stale
    ? ['warn', `Matched upstream on ${formatDate(check.checkedAt)}; not checked since`]
    : STATE_PILLS[status.state];
  const hasCommandChanges = status.newCommands.length || status.removedCommands.length;

  return `
    <div class="space-y-2 text-xs text-slate-700 dark:text-slate-300" data-status="${status.state}">
      <p class="flex flex-wrap gap-1.5">
        ${pill(review.stale ? 'warn' : 'ok', `Last verified: ${reviewText(review)}`)}
        ${pill(tone, text)}
      </p>
      ${status.products.length ? `<ul class="space-y-1">${status.products.map(productLine).join('')}</ul>` : ''}
      ${commandList('New upstream, not yet reviewed', status.newCommands)}
      ${commandList('Gone upstream, not yet reviewed', status.removedCommands)}
      ${status.commandsFailed ? '<p>The upstream command list could not be checked.</p>' : ''}
      ${hasCommandChanges ? `<p>${externalLink(status.commandsUrl, 'Upstream command list')}</p>` : ''}
    </div>`;
}

export function renderUpstreamCheckNotice(upstream, now) {
  const check = upstreamCheck(upstream, now);
  const size = 'w-4 h-4 shrink-0';
  const [tone, symbol, text] = !check.available
    ? ['neutral', icon('circle-question-mark', size), 'The automatic upstream check is unavailable, so this page cannot tell whether newer releases exist. Use the primary links below.']
    : check.stale
      ? ['warn', icon('triangle-exclamation-point', size), `Upstream was last checked ${formatDate(check.checkedAt)}, ${check.days} days ago. The automatic check may have stopped, so newer releases may be missing here.`]
      : ['neutral', icon('radar', size), `Upstream last checked ${formatDate(check.checkedAt)}. A check compares versions and command names; it does not verify the descriptions.`];
  return `<p class="flex items-start gap-2 text-xs rounded-xl border p-3 ${TONES[tone]}" data-check="${check.available ? (check.stale ? 'stale' : 'recent') : 'unavailable'}">${symbol}<span>${esc(text)}</span></p>`;
}

export function badgeClasses(stale) {
  return `text-[11px] font-medium px-2 py-0.5 rounded-full border ${TONES[stale ? 'warn' : 'ok']}`;
}
