export function esc(value) {
  return String(value ?? '')
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#39;');
}

// Inline markup allowed in data files: `code`, **bold**, *emphasis*. Everything else is escaped.
export function rich(text) {
  return String(text ?? '')
    .split(/(`[^`]+`|\*\*[^*]+\*\*|\*[^*\s][^*]*\*)/)
    .map((part, i) => {
      if (i % 2 === 0) return esc(part);
      if (part.startsWith('`')) return `<code class="mono">${esc(part.slice(1, -1))}</code>`;
      if (part.startsWith('**')) return `<strong>${esc(part.slice(2, -2))}</strong>`;
      return `<em>${esc(part.slice(1, -1))}</em>`;
    })
    .join('');
}

// Credentials and ports are refused because "https://vendor.com@evil.example" looks like a vendor link.
export function httpsUrl(value) {
  try {
    const url = new URL(value);
    return url.protocol === 'https:' && !url.username && !url.password && !url.port ? url.href : null;
  } catch {
    return null;
  }
}

export function externalLink(url, label, classes = 'text-xs text-indigo-600 dark:text-indigo-400 hover:underline') {
  const href = httpsUrl(url);
  if (!href) return `<span class="text-xs">${esc(label)}</span>`;
  return `<a href="${esc(href)}" target="_blank" rel="noopener noreferrer" class="${classes} inline-flex items-center gap-1"><span>${esc(label)}</span>${icon('external-link', 'w-3 h-3 shrink-0')}</a>`;
}

export function icon(name, classes) {
  return `<i data-lucide="${esc(name)}" class="${classes}" aria-hidden="true"></i>`;
}

export function drawIcons() {
  window.lucide?.createIcons();
}

export function formatDate(value) {
  return new Date(value).toLocaleDateString('en-US', { timeZone: 'UTC', year: 'numeric', month: 'short', day: 'numeric' });
}

// Drops argument placeholders: "/btw <question>" → "/btw", "/chat save|resume" → "/chat".
export function commandOnly(cmd) {
  const parts = cmd.split(' ');
  const firstPlaceholder = parts.findIndex((p, i) => i > 0 && /[<[(|]/.test(p));
  return (firstPlaceholder === -1 ? parts : parts.slice(0, firstPlaceholder)).join(' ');
}

let toastTimer = null;
export function showToast(message) {
  const container = document.getElementById('toastContainer');
  container.innerHTML = `
    <div class="toast-enter pointer-events-auto flex items-center gap-2 px-3.5 py-2 rounded-lg bg-slate-900 dark:bg-indigo-600 text-white text-xs font-medium shadow-lg">
      ${icon('check-circle-2', 'w-4 h-4 text-emerald-400 dark:text-white shrink-0')}
      <span>${esc(message)}</span>
    </div>`;
  drawIcons();
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => { container.innerHTML = ''; }, 2200);
}

export async function copyText(text, label) {
  try {
    await navigator.clipboard.writeText(text);
    showToast(`Copied ${label}`);
  } catch {
    showToast('Could not copy. Select the text and copy it manually.');
  }
}
