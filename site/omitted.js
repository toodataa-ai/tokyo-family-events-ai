/* Read-only list of events we decided not to publish. This script does not alter published event data. */
(() => {
  'use strict';
  const path = 'curation/omitted_records.json';
  const labels = {
    residents: '住民などの限定',
    closed: '受付終了・定員',
    audience: '子ども向けと確認できない',
    unverified: '情報が足りない'
  };
  const el = id => document.getElementById(id);
  const results = el('omittedResults');
  const status = el('omittedStatus');
  const more = el('showMore');
  const search = el('omittedSearch');
  const tabs = [...document.querySelectorAll('#omittedTabs button[data-filter]')];
  let items = [];
  let current = 'all';
  let visibleLimit = 40;

  // Never use untrusted data in innerHTML; only plain https links without credentials.
  function text(tag, value, className) {
    const node = document.createElement(tag);
    if (className) node.className = className;
    node.textContent = String(value == null ? '' : value);
    return node;
  }
  function safeUrl(value) {
    if (typeof value !== 'string') return null;
    try {
      const url = new URL(value);
      return url.protocol === 'https:' && !url.username && !url.password ? url.href : null;
    } catch (_) { return null; }
  }
  function today() {
    return new Intl.DateTimeFormat('en-CA', {timeZone: 'Asia/Tokyo', year: 'numeric', month: '2-digit', day: '2-digit'}).format(new Date());
  }
  function japanese(iso) {
    const [y, m, d] = iso.split('-').map(Number);
    return y + '年' + m + '月' + d + '日';
  }
  function createRow(row) {
    const card = document.createElement('details');
    card.className = 'omit-result';
    const summary = text('summary', '', 'omit-result-summary');
    const head = text('div', '', 'omit-result-head');
    head.appendChild(text('h3', row.title));
    head.appendChild(text('span', labels[row.category], 'omit-status-mark'));
    summary.appendChild(head);
    summary.appendChild(text('p', japanese(row.event_date) + '　' + row.ward, 'omit-reason-preview'));
    card.appendChild(summary);
    const content = text('div', '', 'omit-result-content');
    const explanation = text('div', '', 'omit-reason');
    explanation.appendChild(text('b', '見送った理由：'));
    explanation.appendChild(document.createTextNode(row.reason));
    content.appendChild(explanation);
    content.appendChild(text('p', '判断した日：' + japanese(row.decided_on), 'omit-facts'));
    const foot = text('div', '', 'omit-result-footer');
    const url = safeUrl(row.url);
    if (url) {
      const a = text('a', '公式・案内ページを見る ↗');
      a.href = url;
      a.target = '_blank';
      a.rel = 'noopener noreferrer';
      foot.appendChild(a);
    }
    content.appendChild(foot);
    card.appendChild(content);
    return card;
  }
  function filtered() {
    const query = search.value.trim().normalize('NFKC').toLocaleLowerCase('ja-JP');
    return items.filter(row => (current === 'all' || row.category === current) &&
      (!query || [row.title, row.reason, row.ward, row.event_date]
        .some(s => String(s || '').normalize('NFKC').toLocaleLowerCase('ja-JP').includes(query))));
  }
  function render() {
    const list = filtered();
    const fragment = document.createDocumentFragment();
    for (const item of list.slice(0, visibleLimit)) fragment.appendChild(createRow(item));
    results.replaceChildren(fragment);
    status.textContent = (current === 'all' ? 'すべて' : labels[current]) + '：' + list.length.toLocaleString('ja-JP') +
      '件' + (list.length > visibleLimit ? '（うち' + visibleLimit + '件を表示）' : '');
    if (list.length === 0) results.appendChild(text('p', '該当する催しはありません。', 'omit-status'));
    more.hidden = list.length <= visibleLimit;
  }
  function setFilter(value) {
    if (value !== 'all' && !labels[value]) return;
    current = value;
    visibleLimit = 40;
    for (const tab of tabs) {
      const selected = tab.dataset.filter === value;
      tab.classList.toggle('selected', selected);
      tab.setAttribute('aria-pressed', selected ? 'true' : 'false');
    }
    render();
  }
  tabs.forEach(btn => btn.addEventListener('click', () => setFilter(btn.dataset.filter)));
  search.addEventListener('input', () => { visibleLimit = 40; render(); });
  more.addEventListener('click', () => { visibleLimit += 40; render(); });

  async function initialize() {
    try {
      const res = await fetch(path, {cache: 'no-store'});
      if (!res.ok) throw Error('HTTP ' + res.status);
      const data = await res.json();
      if (data.schema_version !== 1 || !Array.isArray(data.rows)) throw Error('unknown record format');
      for (const row of data.rows) {
        if (!labels[row.category] || !/^\d{4}-\d{2}-\d{2}$/.test(row.event_date) ||
            !/^\d{4}-\d{2}-\d{2}$/.test(row.decided_on)) throw Error('invalid record');
      }
      const from = today();
      // 新しく見送ったものを上に（判断した日が新しい順。同じ日はファイルの後ろ＝後から追記した順、その中は開催日順）
      items = data.rows.map((row, index) => ({row, index})).filter(x => x.row.event_date >= from)
        .sort((a, b) => b.row.decided_on.localeCompare(a.row.decided_on) || b.index - a.index)
        .map(x => x.row);
      el('omittedUpdated').textContent = '最終更新：' + japanese(data.updated_on) + '。これから開催される' + items.length + '件です。';
      for (const key of Object.keys(labels)) {
        el(key + 'Count').textContent = String(items.filter(r => r.category === key).length);
      }
      tabs.forEach(tab => {
        const n = tab.querySelector('span');
        const key = tab.dataset.filter;
        if (n) n.textContent = String(key === 'all' ? items.length : items.filter(r => r.category === key).length);
      });
      render();
    } catch (error) {
      console.error('Omitted list unavailable', error);
      status.textContent = '一覧を読み込めませんでした。掲載中のイベントには影響ありません。';
      more.hidden = true;
    }
  }
  initialize();
})();
