import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';

const root = new URL('../', import.meta.url);
const read = path => readFileSync(new URL(path, root), 'utf8');
const page = read('site/omitted.html');
const index = read('site/index.html');
const js = read('site/omitted.js');
const data = JSON.parse(read('site/curation/omitted_records.json'));
const categories = ['residents', 'closed', 'audience', 'unverified'];

assert.match(index, /href="omitted\.html"/, 'homepage must link to exclusion audit');
for (const id of ['omittedResults', 'omittedSearch', 'omittedTabs', 'showMore', 'omittedUpdated', ...categories.map(c => c + 'Count')]) {
  assert.match(page, new RegExp(`id="${id}"`));
}
assert.match(js, /noopener noreferrer/);
assert.match(js, /replaceChildren/);

assert.equal(data.schema_version, 1);
assert.match(data.updated_on, /^\d{4}-\d{2}-\d{2}$/);
assert.equal(new Set(data.rows.map(r => r.id)).size, data.rows.length, 'ids are unique');
for (const row of data.rows) {
  assert.ok(row.id && row.title && row.reason && row.ward, 'every row is individually explained: ' + row.id);
  assert.ok(categories.includes(row.category), row.id);
  assert.match(row.event_date, /^\d{4}-\d{2}-\d{2}$/);
  assert.ok(row.decided_on <= data.updated_on, row.id);
  assert.equal(new URL(row.url).protocol, 'https:');
}

// Render the real script with a fixed "today": past events are hidden, tabs and search work.
const {default: vm} = await import('node:vm');
class Node {
  constructor(tag = 'div') { this.tag = tag; this.textContent = ''; this.children = []; this.dataset = {}; this.listeners = {}; this.value = ''; this.hidden = false; this.open = false; this.classList = {add() {}, toggle() {}}; }
  appendChild(n) { this.children.push(n); return n; }
  replaceChildren(...xs) { this.children = xs.flatMap(x => x.tag === '#fragment' ? x.children : [x]); }
  addEventListener(name, fn) { this.listeners[name] = fn; }
  setAttribute() {}
  querySelector() { return this.count || (this.count = new Node('span')); }
}
const nodes = new Map();
const tabs = ['all', ...categories].map(f => { const n = new Node('button'); n.dataset.filter = f; return n; });
const document = {getElementById(id) { if (!nodes.has(id)) nodes.set(id, new Node()); return nodes.get(id); }, createElement: tag => new Node(tag), createTextNode: s => Object.assign(new Node('#text'), {textContent: s}), createDocumentFragment: () => new Node('#fragment'), querySelectorAll: () => tabs};
const row = (id, category, event_date, extra = {}) => ({id, category, event_date, decided_on: '2026-11-30', title: 'T-' + id, reason: 'R-' + id, ward: '江東区', url: 'https://example.jp/' + id, ...extra});
const fixture = {schema_version: 1, updated_on: '2026-11-30', rows: [row('past', 'closed', '2026-11-29'), row('a', 'closed', '2026-12-13'), row('b', 'residents', '2026-11-30', {url: 'javascript:alert(1)'}), row('new', 'closed', '2026-12-20', {decided_on: '2026-12-01'})]};
class FixedDate extends Date { constructor(...a) { super(...(a.length ? a : ['2026-11-30T03:00:00Z'])); } }
const context = vm.createContext({document, URL, Intl, Date: FixedDate, fetch: async () => ({ok: true, json: async () => fixture}), console});
vm.runInContext(js.replace('  initialize();', '  globalThis.loadList=initialize;'), context);
await context.loadList();
const flattened = n => n.textContent + n.children.map(flattened).join('');
const results = () => nodes.get('omittedResults').children;
assert.equal(results().length, 3, 'past event hidden');
assert.ok(flattened(results()[0]).includes('R-new'), 'later decision shown on top');
assert.ok(results().every(n => n.tag === 'details' && !n.open));
assert.ok(flattened(results()[1]).includes('R-b'), 'same day: later row first, keeps the full reason');
assert.ok(!flattened(results()[1]).includes('公式・案内ページ'), 'unsafe link not rendered');
assert.ok(flattened(results()[2]).includes('公式・案内ページ'));
assert.equal(nodes.get('closedCount').textContent, '2');
tabs[1].listeners.click();
assert.equal(results().length, 1);
tabs[0].listeners.click();
nodes.get('omittedSearch').value = 'T-a';
nodes.get('omittedSearch').listeners.input();
assert.equal(results().length, 1);
console.log(`PASS: omitted list (${data.rows.length} records) validated; past events hidden, filters, search and safe links work`);
