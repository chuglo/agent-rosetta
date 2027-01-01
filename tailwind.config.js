import { readFileSync } from 'node:fs';

const harnesses = JSON.parse(readFileSync(new URL('./data/harnesses.json', import.meta.url), 'utf8'));

// Only the class fields are scanned. Scanning whole JSON files would turn ordinary words in
// descriptions ("table", "hidden") into CSS, so prose edits would change styles.css.
const dataClasses = Object.values(harnesses)
  .map(h => `${h.badgeClass} ${h.dotClass}`)
  .join('\n');

export default {
  darkMode: 'class',
  content: ['./index.html', './js/*.js', './js/views/*.js', { raw: dataClasses, extension: 'txt' }],
  theme: {
    extend: {
      fontFamily: {
        sans: ['Inter', 'ui-sans-serif', 'system-ui', '-apple-system', 'BlinkMacSystemFont', 'Segoe UI', 'Roboto', 'sans-serif'],
        mono: ['JetBrains Mono', 'ui-monospace', 'SFMono-Regular', 'Menlo', 'Monaco', 'Consolas', 'monospace']
      }
    }
  }
};
