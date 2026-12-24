// 事前申込の表示（2026-12-24 利用者の依頼）。
// 「事前申込制のものは、サイトを見る段階でも出力の段階でも事前申込制と分かるように」
// 「申込が締め切られていることに、Canvaで作業する前に気づけるように」。
// 掲載データの reservation（required と note）だけを使う。公開データは変えない。
// 締切日は note に書かれた「◯月◯日まで」「◯/◯必着」「締切◯月◯日」だけから読む（推測しない）。
// 定員に達して締め切られた場合は note に日付がないので、ここでは分からない
// （毎日の更新で公式ページを確かめ直して取り下げる。RUNBOOK 3.111）。
import {reservationCategory, lotteryKind} from './app.js';

const DATE = '(?:(\\d{4})年)?\\s*(\\d{1,2})月\\s*(\\d{1,2})日|(?:(\\d{4})[\\/.])?(\\d{1,2})\\/(\\d{1,2})(?![\\d\\/])';
const DOW = '\\s*(?:[（(][^）)]{1,6}[）)])?';
const CLOCK = '\\s*(?:\\d{1,2}(?::|：|時)\\d{0,2}分?)?';
// 「12月7日まで」「12/6必着」「12月9日（水）17時まで」
const AFTER = new RegExp('(?:' + DATE + ')' + DOW + CLOCK + '\\s*(?:まで|迄|必着|締切|締め切り|〆切|消印有効)', 'g');
// 「締切：12月7日」「申込期限 12/7」
// 「締切は1/9開催分が1/3」のように開催日が続くものは締切日ではないので除く。
const BEFORE = new RegExp('(?:締切|締め切り|〆切|申込期限|応募期限|受付期限)\\s*[:：は]?\\s*(?:' + DATE + ')(?!' + DOW + '\\s*開催)', 'g');
const APPLY_WORDS = /申込|申し込|応募|予約|受付|フォーム|電話|メール|はがき|ハガキ|窓口|抽選/;

function iso(y, m, d){
  if(!(m >= 1 && m <= 12 && d >= 1 && d <= 31)) return '';
  const dt = new Date(Date.UTC(y, m - 1, d));
  return dt.getUTCMonth() === m - 1 ? dt.toISOString().slice(0, 10) : '';
}

export function todayJst(now = Date.now()){
  return new Date(now + 9 * 3600 * 1000).toISOString().slice(0, 10);
}

// 年が書かれていない締切は、行事の日付より後にならない年を選ぶ（1月の行事の「12月7日まで」は前年）。
function withYear(yText, m, d, eventDate){
  const base = Number(String(eventDate || '').slice(0, 4)) || new Date().getUTCFullYear();
  if(yText) return iso(Number(yText), m, d);
  const same = iso(base, m, d);
  if(same && eventDate && same > eventDate) return iso(base - 1, m, d);
  return same;
}

// note に書かれた申込の締切日（YYYY-MM-DD）。複数あれば最も遅いもの。なければ ''。
export function applicationDeadline(ev){
  const note = String(ev?.reservation?.note || '').normalize('NFKC');
  if(!note) return '';
  const eventDate = ev?.date_start || ev?.date || '';
  const found = [];
  const take = (m, strict) => {
    const y = m[1] || m[4], mo = Number(m[2] || m[5]), d = Number(m[3] || m[6]);
    if(!strict){
      const around = note.slice(Math.max(0, m.index - 20), m.index + m[0].length + 10);
      if(!APPLY_WORDS.test(around) && !/必着|締切|締め切り|〆切|消印/.test(m[0])) return;
    }
    const v = withYear(y, mo, d, eventDate);
    if(v) found.push(v);
  };
  for(const m of note.matchAll(AFTER)) take(m, false);
  for(const m of note.matchAll(BEFORE)) take(m, true);
  return found.sort().pop() || '';
}

function md(s){ return `${Number(s.slice(5, 7))}/${Number(s.slice(8, 10))}`; }

// 画面・出力で共通に使う申込の状態。
export function applicationStatus(ev, today = todayJst()){
  const category = reservationCategory(ev);
  const lottery = lotteryKind(ev);
  const note = String(ev?.reservation?.note || '').trim();
  const deadline = category === 'required' ? applicationDeadline(ev) : '';
  const deadlinePassed = Boolean(deadline && today && deadline < today);
  const badge = category === 'required' ? (lottery ? `事前申込制（${lottery}）` : '事前申込制')
    : category === 'none' ? '申込不要' : category === 'partial' ? '一部要申込' : '申込要確認';
  const deadlineLabel = deadline ? (deadlinePassed ? '申込締切済み' : `締切 ${md(deadline)}`) : '';
  return {category, required: category === 'required', lottery, note, deadline, deadlinePassed, badge, deadlineLabel};
}

// コピー文・Canvaの引き継ぎ文の「申込」欄。申込先は公式ページ。
export function applicationText(ev, today = todayJst()){
  const s = applicationStatus(ev, today);
  if(s.required){
    const head = (s.deadlinePassed ? '【申込締切済み（' + md(s.deadline) + '）】' : '') + s.badge + (s.deadline && !s.deadlinePassed ? `・締切${md(s.deadline)}` : '');
    return head + (s.note ? '　' + s.note : '');
  }
  if(s.category === 'none') return '申込不要' + (s.note && s.note !== '申込不要' ? '　' + s.note : '');
  if(s.category === 'partial') return '一部要申込　' + s.note;
  return s.note || '申込方法は公式サイトでご確認ください';
}
