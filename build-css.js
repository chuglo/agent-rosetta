// Builds styles.css. Tailwind would scan all of harnesses.json, turning ordinary words in
// descriptions ("table", "hidden") into CSS, so only its class fields are passed on.
import { spawnSync } from 'node:child_process';
import { readFileSync } from 'node:fs';

const harnesses = Object.values(JSON.parse(readFileSync('data/harnesses.json', 'utf8')));
const classes = harnesses.map(h => `${h.badgeClass} ${h.dotClass}`).join(' ');
const input = `${readFileSync('tailwind.css', 'utf8')}\n@source inline(${JSON.stringify(classes)});\n`;

const build = spawnSync('tailwindcss', ['-i', '-', '-o', 'styles.css', '--optimize'], {
  input,
  stdio: ['pipe', 'inherit', 'inherit']
});
if (build.error) throw build.error;
process.exit(build.status);
