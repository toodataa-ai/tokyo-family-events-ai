// 長期開催の表示（2026-12-23 利用者の依頼）。
// 掲載データは週末ごとの行（例: 12/26・27）なので、長く続く行事が単発に見える。
// 表示だけを補う: 公開データ・ID・選択の保存は変えない。
// 期間の根拠は、その行の evidence に保存された引用文（公式ページや Issue 本文の逐語引用）
// にある「◯月◯日〜◯月◯日」だけ。推測で期間を作らない。
// 引用に期間がなく、同じ行事が複数の週末に載っている場合は、掲載している週末の範囲を
// 「掲載中の週末」として示す（公式の開催期間とは書かない）。

export const LONG_RUN_MIN_DAYS = 7;

const DASH = '[～〜~―ー－-]';
const JP_DATE = '(?:(\\d{4})年)?\\s*(\\d{1,2})月\\s*(\\d{1,2})日';
const SLASH_DATE = '(?:(\\d{4})[\\/.])?(\\d{1,2})\\/(\\d{1,2})';
// 「11月20日(金)～2027年2月17日(水)」「11/20（金）〜2/17（水）」の形。
// 曜日・祝日の括弧と空白だけを間に許す（時刻の範囲や別の文を拾わない）。
const GAP = '\\s*(?:[（(][^）)]{1,6}[）)])?\\s*';
const JP_RANGE = new RegExp(JP_DATE + GAP + DASH + '\\s*' + '(?:(\\d{4})年)?\\s*(?:(\\d{1,2})月\\s*)?(\\d{1,2})日', 'g');
const SLASH_RANGE = new RegExp('(?<![\\d:])' + SLASH_DATE + GAP + DASH + '\\s*' + '(?:(\\d{4})[\\/.])?(?:(\\d{1,2})\\/)?(\\d{1,2})(?![\\d:])', 'g');

function iso(y, m, d){
  if(!(m >= 1 && m <= 12 && d >= 1 && d <= 31)) return '';
  const dt = new Date(Date.UTC(y, m - 1, d));
  if(dt.getUTCMonth() !== m - 1) return '';
  return dt.toISOString().slice(0, 10);
}
function days(a, b){ return Math.round((Date.parse(b) - Date.parse(a)) / 86400000); }
function md(s){ return `${Number(s.slice(5, 7))}/${Number(s.slice(8, 10))}`; }

export function periodLabel(start, end){
  return `${md(start)}〜${md(end)}`;
}

// 引用文から期間の候補を取り出す。年がない場合は、掲載行の日付に最も近い年を当てる。
export function rangesInText(text, refDate){
  const out = [];
  const src = String(text || '').normalize('NFKC');
  const refY = Number(String(refDate || '').slice(0, 4)) || new Date().getFullYear();
  for(const re of [JP_RANGE, SLASH_RANGE]){
    re.lastIndex = 0;
    let m;
    while((m = re.exec(src))){
      // 申込・受付・販売などの期間は開催期間ではないので使わない。
      const before = src.slice(Math.max(0, m.index - 12), m.index);
      if(/(申込|申し込み|受付|募集|応募|販売|予約|抽選|締切|エントリー)/.test(before)) continue;
      const [, y1, m1, d1, y2, m2, d2] = m;
      const sm = Number(m1), sd = Number(d1);
      const em = m2 ? Number(m2) : sm, ed = Number(d2);
      let sy = y1 ? Number(y1) : null;
      let ey = y2 ? Number(y2) : null;
      if(sy == null){
        // 掲載行の日付より後に始まることはない（始まっているから掲載している）。
        sy = refY;
        const cand = iso(sy, sm, sd);
        if(cand && refDate && cand > refDate) sy -= 1;
      }
      if(ey == null){
        ey = sy;
        const s0 = iso(sy, sm, sd), e0 = iso(ey, em, ed);
        if(s0 && e0 && e0 < s0) ey += 1;
      }
      const start = iso(sy, sm, sd), end = iso(ey, em, ed);
      if(start && end && start <= end) out.push({start, end});
    }
  }
  return out;
}

function evidenceQuotes(ev){
  const rows = [
    ...(ev?.family_fit?.review?.evidence || []),
    ...(ev?.verification?.evidence || []),
    ...(ev?.audit?.evidence || [])
  ];
  // 掲載の「期間」欄（公式の確認をもとに書いたもの）に範囲が書かれている場合も使う。
  return [ev?.period, ...rows.map(r => r?.quote)].filter(q => typeof q === 'string' && q);
}

// 引用文に書かれた開催期間のうち、この行の日付を含み、7日以上のものの中で最も長いもの。
export function officialLongRun(ev){
  const s = ev?.date_start || '', e = ev?.date_end || s;
  if(!s) return null;
  let best = null;
  for(const q of evidenceQuotes(ev)){
    for(const r of rangesInText(q, s)){
      if(r.start > s || r.end < e) continue;
      if(days(r.start, r.end) + 1 < LONG_RUN_MIN_DAYS) continue;
      if(!best || days(r.start, r.end) > days(best.start, best.end)) best = r;
    }
  }
  return best ? {...best, label: periodLabel(best.start, best.end), basis: 'quote'} : null;
}

// その日を含む週の土曜（日曜・祝日の月曜は前の土曜の週に入れる）。
function weekOf(date){
  const t = Date.parse(date + 'T00:00:00Z');
  const dow = new Date(t).getUTCDay();
  return new Date(t - ((dow + 1) % 7) * 86400000).toISOString().slice(0, 10);
}

function titleKey(ev){
  return String(ev?.name || '').normalize('NFKC').toLowerCase()
    .replace(/[\s　・･「」『』【】()（）ー－‐―:：!?！？]/g, '');
}

// 同じ行事（区・名前・会場が同じ）が別の週末にも載っているかで、掲載中の週末の範囲を出す。
export function listedWeekendsSpan(ev, events){
  const k = titleKey(ev);
  if(!k) return null;
  const venue = String(ev?.venue || '').normalize('NFKC');
  const mates = (events || []).filter(x => x && x.ward === ev.ward && titleKey(x) === k &&
    String(x.venue || '').normalize('NFKC') === venue && x.date_start);
  // 同じ週（土日と、その週に含める祝日）の行は1回の週末として数える。
  const weeks = new Set(mates.map(x => weekOf(x.date_start)));
  if(weeks.size < 2) return null;
  const start = mates.map(x => x.date_start).sort()[0];
  const end = mates.map(x => x.date_end || x.date_start).sort().at(-1);
  return {start, end, label: periodLabel(start, end), basis: 'listed_weekends', weekends: weeks.size};
}

export function longRunFor(ev, events){
  return officialLongRun(ev) || listedWeekendsSpan(ev, events);
}

// カードの日付欄。公式の期間が分かる長期開催は、週末の日付を開催期間に置き換える
// （2026-12-23 利用者「元々の日付を置き換えることはできない？」）。
export function cardPeriod(ev){
  const lr = ev?._long_run;
  return lr?.basis === 'quote' ? lr.label : (ev?.period || '');
}

// 日付の下に添える短い印。長期開催は期間を日付欄に出したので「長期開催」だけ。
export function longRunBadgeText(lr){
  if(!lr) return '';
  return lr.basis === 'quote' ? '長期開催' : `ほかの週末も開催（掲載 ${lr.label}）`;
}

// コピー文・Canva の日付欄。公式の期間が分かるものは期間を主に、分からないものは週末の日付のまま。
export function outputPeriod(ev){
  const lr = ev?._long_run;
  const period = ev?.period || '';
  if(lr?.basis === 'quote') return `${lr.label}（長期開催）`;
  if(lr?.basis === 'listed_weekends') return `${period}（ほかの週末も開催）`;
  return period;
}

// 読み込んだ全行に _long_run を付ける（元の行は変えずに複製を返す）。
export function annotateLongRun(events){
  const list = Array.isArray(events) ? events : [];
  return list.map(ev => {
    const lr = longRunFor(ev, list);
    return lr ? {...ev, _long_run: lr} : ev;
  });
}
