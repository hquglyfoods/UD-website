// Run after generation. Inspect shipped markup, ignoring templates inside scripts.
const fs = require('node:fs');
const path = require('node:path');
let checked = 0, failed = 0;

function scan(dir) {
  for (const file of fs.readdirSync(dir, {withFileTypes: true})) {
    const name = path.join(dir, file.name);
    if (file.isDirectory() && (dir !== '.' || ['journal', 'locations'].includes(name))) {
      scan(name);
    }
    if (!file.isFile() || !name.endsWith('.html') || name === 'cookie-banner-snippet.html') continue;
    checked++;
    const html = fs.readFileSync(name, 'utf8')
      .replace(/<!--[\s\S]*?-->|<(script|style)\b[^>]*>[\s\S]*?<\/\1>/gi, '');
    const titles = [...html.matchAll(/<title\b[^>]*>([\s\S]*?)<\/title>/gi)];
    const title = titles[0]?.[1].trim().replace(/&(?:amp|lt|gt|quot|apos|#\d+|#x[\da-f]+);/gi, '_') || '';
    const levels = [...html.matchAll(/<h([1-6])\b/gi)].map(m => Number(m[1]));
    const errors = [];
    if (titles.length !== 1 || title.length > 60 || !title.endsWith(' | Ugly Donuts')) errors.push('invalid title');
    if (levels[0] !== 1 || levels.some((level, i) => i && level > levels[i-1] + 1)) errors.push('invalid heading order');
    if (errors.length) {
      console.error(name, errors.join(', '));
      failed++;
    }
  }
}
scan('.');
console.log('SEO checked', checked, 'passed', checked - failed, 'failed', failed);
if (!checked || failed) {
  if (process.argv.includes("--warn-only")) console.warn("SEO warning — review the findings above.");
  else process.exitCode = 1;
}
