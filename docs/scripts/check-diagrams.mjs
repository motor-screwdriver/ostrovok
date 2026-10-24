// Прогоняет каждую диаграмму _diagrams/*.mmd через mermaid-cli (настоящий рендер в headless Chrome).
// Ошибка парсинга любой диаграммы -> код выхода 1. Chrome: CHROME_PATH или системный Google Chrome.
// ponytail: mermaid-cli не в зависимостях (тянет puppeteer ~150 МБ), берём через npx только для проверки.
import {execFileSync} from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import {fileURLToPath} from 'node:url';

const DOCS = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const DIR = path.join(DOCS, '_diagrams');
const CHROME = process.env.CHROME_PATH || [
  '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
  '/usr/bin/google-chrome', '/usr/bin/chromium', '/usr/bin/chromium-browser',
].find((p) => fs.existsSync(p));

const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'odin-mmd-'));
const cfg = path.join(tmp, 'puppeteer.json');
fs.writeFileSync(cfg, JSON.stringify({headless: 'new', args: ['--no-sandbox'], ...(CHROME && {executablePath: CHROME})}));

let failed = 0;
for (const file of fs.readdirSync(DIR).filter((f) => f.endsWith('.mmd')).sort()) {
  const out = path.join(tmp, file.replace(/\.mmd$/, '.svg'));
  try {
    execFileSync('npx', ['-y', '@mermaid-js/mermaid-cli@11.12.0', '-q', '-p', cfg, '-i', path.join(DIR, file), '-o', out],
      {stdio: 'pipe'});
    console.log(`ok    ${file} (${fs.statSync(out).size} байт SVG)`);
  } catch (e) {
    failed += 1;
    console.error(`FAIL  ${file}\n${String(e.stderr || e.message).split('\n').slice(0, 8).join('\n')}`);
  }
}
fs.rmSync(tmp, {recursive: true, force: true});
process.exit(failed ? 1 : 0);
