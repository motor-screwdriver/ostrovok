// Генерирует таблицы-вставки для документации из данных репозитория:
//   catalog/features/*.yaml        -> content/_generated/features.md
//   catalog/trust.yaml             -> content/_generated/trust.md
//   data_pipeline/sources/*.yaml   -> content/_generated/sources.md
//   contracts/openapi.yaml         -> content/_generated/api.md
//   contracts/mcp-tools.yaml       -> content/_generated/mcp-tools.md
//   docs/_diagrams/*.mmd           -> content/_generated/diagram-*.md
// Корень репо — ODIN_ROOT или родитель docs/. Нет каталога-источника вообще — файл не трогаем
// (например, в Docker-сборке с урезанным контекстом); каталог есть, но пустой — пишем «пока нет».
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {load} from 'js-yaml';

const DOCS = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const ROOT = process.env.ODIN_ROOT ? path.resolve(process.env.ODIN_ROOT) : path.resolve(DOCS, '..');
const OUT = path.join(DOCS, 'content', '_generated');
const HEADER = '<!-- Сгенерировано docs/scripts/gen.mjs. Не править руками: `make -C docs gen`. -->\n\n';
const GROUPS = {view_light: 'Вид и свет', noise: 'Шум и спокойствие', access: 'Доступность', night_family: 'Ночью и семьям',
  environment: 'Среда и климат', connectivity: 'Связь и работа', building: 'Здание и отель', hotelier: 'Только у отельера',
  composite: 'Составные'};
const LEVELS = {region: 'регион', area: 'район', hotel: 'отель', facade: 'фасад', floor_band: 'этажи', room: 'номер'};

// Текст ячейки: без переводов строк и с экранированием символов, опасных для таблиц и MDX.
const cell = (v) => (v === undefined || v === null || v === '' ? '—' : String(v))
  .replace(/\s+/g, ' ').trim().replace(/\|/g, '\\|').replace(/([{}<>])/g, '\\$1');
const code = (v) => '`' + String(v).replace(/`/g, "'") + '`';
const row = (cells) => `| ${cells.join(' | ')} |`;
const table = (head, rows) => [row(head), row(head.map(() => '---')), ...rows.map(row)].join('\n');
const readYaml = (file) => load(fs.readFileSync(file, 'utf8'));

function yamlFiles(dir) {
  if (!fs.existsSync(dir)) return null;
  return fs.readdirSync(dir).filter((f) => /\.ya?ml$/.test(f)).sort().map((f) => path.join(dir, f));
}

function write(name, body) {
  fs.mkdirSync(OUT, {recursive: true});
  fs.writeFileSync(path.join(OUT, name), HEADER + body.trimEnd() + '\n');
  console.log(`gen: ${name}`);
}

function valueType(vs = {}) {
  const parts = [vs.type === 'enum' && vs.enum_values ? `enum: ${vs.enum_values.join(', ')}` : vs.type];
  if (vs.unit) parts.push(vs.unit);
  if (vs.tolerance) parts.push(`±${vs.tolerance}`);
  return parts.filter(Boolean).join(', ');
}

function featureTools(f) {
  if (f.composite_of?.length) return 'составной: ' + f.composite_of.map(code).join(' + ');
  const tools = [...new Set((f.tool_hints || []).map((h) => h.tool))];
  return tools.length ? tools.map(code).join(', ') : '—';
}

function genFeatures() {
  const files = yamlFiles(path.join(ROOT, 'catalog', 'features'));
  if (!files) return console.warn('gen: нет catalog/features — features.md не обновлён');
  const specs = files.map(readYaml).filter((f) => f && f.code);
  if (!specs.length) return write('features.md', 'В каталоге пока нет признаков.');
  const head = ['Код', 'Название', 'Уровень', 'Тип, единицы, допуск', 'TTL', 'Инструменты', 'Вопрос отельеру'];
  const toRow = (f) => [
    code(f.code), cell(f.title_ru), cell(LEVELS[f.level] || f.level), cell(valueType(f.value_schema)),
    cell(f.ttl_days === 0 ? 'не стареет' : `${f.ttl_days} дн.`), featureTools(f),
    cell(f.ask_hotelier?.template_ru),
  ];
  const groups = [...new Set([...Object.keys(GROUPS), ...specs.map((f) => f.group)])];
  const sections = groups.map((g) => [g, specs.filter((f) => f.group === g)]).filter(([, fs]) => fs.length)
    .map(([g, fs]) => `## ${GROUPS[g] || cell(g)}\n\n${table(head, fs.map(toRow))}`);
  const descr = specs.map((f) => `### ${code(f.code)} ${cell(f.title_ru)}\n\n${cell(f.description_ru)}`);
  write('features.md', [
    `Всего признаков: **${specs.length}**.`,
    ...sections,
    '## Описания, которые читает агент сбора',
    ...descr,
  ].join('\n\n'));
}

// Поле источника: файлы пишет модуль data, имена полей допускаем в нескольких вариантах.
const pick = (o, ...keys) => keys.map((k) => k.split('.').reduce((a, p) => a?.[p], o)).find((v) => v !== undefined);

function keyCell(s) {
  const key = pick(s, 'key', 'requires_key', 'api_key', 'auth.key', 'auth');
  if (key === undefined || key === false || key === null || key === 'none') return 'не нужен';
  return key === true ? 'нужен' : cell(typeof key === 'object' ? (key.env || JSON.stringify(key)) : key);
}

function genSources() {
  const files = yamlFiles(path.join(ROOT, 'data_pipeline', 'sources'));
  if (!files) return console.warn('gen: нет data_pipeline/sources — sources.md не обновлён');
  const list = files.map((f) => ({file: path.basename(f), ...(readYaml(f) || {})}));
  if (!list.length) return write('sources.md', 'Описания источников (`data_pipeline/sources/*.yaml`) пока не добавлены.');
  const rows = list.map((s) => {
    const name = pick(s, 'title_ru', 'title', 'name') || s.file.replace(/\.ya?ml$/, '');
    const url = pick(s, 'url', 'homepage', 'urls.0', 'download.url');
    return [
      typeof url === 'string' ? `[${cell(name)}](${url})` : cell(name), code(pick(s, 'source', 'id', 'code') || s.file),
      cell(pick(s, 'license', 'licence')), cell(pick(s, 'attribution')), keyCell(s),
      cell(pick(s, 'limits', 'rate_limit', 'limit')), cell(pick(s, 'update', 'update_frequency', 'refresh', 'frequency')),
    ];
  });
  write('sources.md', [
    `Всего источников: **${list.length}**.`,
    table(['Источник', 'Код', 'Лицензия', 'Атрибуция', 'Ключ', 'Лимиты', 'Обновление'], rows),
  ].join('\n\n'));
}

function genTrust() {
  const file = path.join(ROOT, 'catalog', 'trust.yaml');
  if (!fs.existsSync(file)) return console.warn('gen: нет catalog/trust.yaml — trust.md не обновлён');
  const t = readYaml(file);
  const src = Object.entries(t.source_reliability || {}).map(([k, v]) => [code(k), v]);
  src.push(['любой другой', t.default_source_reliability]);
  const meth = Object.entries(t.method_quality || {}).map(([k, v]) => [code(k), v]);
  write('trust.md', [
    '#### Надёжность источника',
    table(['Источник', 'Надёжность'], src),
    '#### Качество метода',
    table(['Метод', 'Качество'], meth),
    '#### Пороги',
    table(['Параметр', 'Значение'], [
      [code('conflict_min_confidence'), t.conflict_min_confidence],
      [code('known_min_confidence'), t.known_min_confidence],
      [code('agreement_cap'), t.agreement_cap],
      [code('method_priority'), (t.method_priority || []).join(' > ')],
    ]),
  ].join('\n\n'));
}

function genApi() {
  const file = path.join(ROOT, 'contracts', 'openapi.yaml');
  if (!fs.existsSync(file)) return console.warn('gen: нет contracts/openapi.yaml — api.md не обновлён');
  const spec = readYaml(file);
  const rows = [];
  for (const [p, ops] of Object.entries(spec.paths || {})) {
    for (const [m, op] of Object.entries(ops)) {
      if (!['get', 'post', 'put', 'patch', 'delete'].includes(m)) continue;
      rows.push([code(m.toUpperCase()), code(p), cell(op.summary || op.description?.split('\n')[0] || op.operationId),
        Object.keys(op.responses || {}).join(', ')]);
    }
  }
  write('api.md', table(['Метод', 'Путь', 'Что делает', 'Коды ответа'], rows));
}

function genMcp() {
  const file = path.join(ROOT, 'contracts', 'mcp-tools.yaml');
  if (!fs.existsSync(file)) return console.warn('gen: нет contracts/mcp-tools.yaml — mcp-tools.md не обновлён');
  const rows = [];
  for (const [srv, s] of Object.entries(readYaml(file).servers || {})) {
    for (const [name, tool] of Object.entries(s.tools || {})) {
      rows.push([code(`${srv}.${name}`), code(tool.method), cell(tool.description)]);
    }
  }
  write('mcp-tools.md', table(['Инструмент', 'Метод', 'Что считает'], rows));
}

// Диаграммы _diagrams/*.mmd -> content/_generated/diagram-<имя>.md (страницы подключают их как MDX-вставки).
function genDiagrams() {
  const dir = path.join(DOCS, '_diagrams');
  for (const f of fs.readdirSync(dir).filter((x) => x.endsWith('.mmd')).sort()) {
    write(`diagram-${f.replace(/\.mmd$/, '')}.md`, '```mermaid\n' + fs.readFileSync(path.join(dir, f), 'utf8').trimEnd() + '\n```');
  }
}

for (const step of [genFeatures, genTrust, genSources, genApi, genMcp, genDiagrams]) step();
