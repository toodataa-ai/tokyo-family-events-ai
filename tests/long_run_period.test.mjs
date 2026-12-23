import assert from 'node:assert/strict';
import {cardPeriod,rangesInText,officialLongRun,listedWeekendsSpan,annotateLongRun,outputPeriod,longRunBadgeText} from '../site/long-run-period.js';
import {copyValues} from '../site/copy-contract.js';
import {eventDraftRow} from '../site/canva-draft-contract.js';

const ev=(o)=>({id:'x',ward:'中央区',name:'和と光のWinter Festa',venue:'歌舞伎座',period:'12/26・27',date_start:'2026-12-26',date_end:'2026-12-27',time:'17:00〜22:00',...o});
const withQuote=q=>ev({family_fit:{review:{evidence:[{quote:q}]}}});

// 年つきの期間
assert.deepEqual(officialLongRun(withQuote('2026年11月20日(金)～2027年2月17日(水) 17:00～22:00')),{start:'2026-11-20',end:'2027-02-17',label:'11/20〜2/17',basis:'quote'});
// 年なし・年をまたぐ期間
assert.equal(officialLongRun(withQuote('開催期間：12月1日（火）〜1月31日（日）'))?.label,'12/1〜1/31');
assert.equal(officialLongRun(withQuote('開催期間：12月1日（火）〜1月31日（日）'))?.end,'2027-01-31');
// スラッシュ表記
assert.equal(officialLongRun(withQuote('11/20（金）〜2/17（水）'))?.label,'11/20〜2/17');
// 同じ月の終わりの日だけ
assert.equal(officialLongRun({...withQuote('12月10日〜25日'),date_start:'2026-12-19',date_end:'2026-12-20'})?.label,'12/10〜12/25');
// 申込期間は使わない
assert.equal(officialLongRun(withQuote('申込期間 12月1日〜12月31日')),null);
// 時刻の範囲は日付にしない
assert.equal(officialLongRun(withQuote('12月26日 10:00〜17:00')),null);
// 掲載行の日付を含まない期間は使わない
assert.equal(officialLongRun(withQuote('1月5日〜1月20日')),null);
// 7日未満は長期開催にしない
assert.equal(officialLongRun(withQuote('12月25日〜12月27日')),null);
// 期間欄に範囲が書かれていれば使う
assert.equal(officialLongRun(ev({period:'2026/11/25〜2027/3/21'}))?.label,'11/25〜3/21');
// 引用がなければ null
assert.equal(officialLongRun(ev()),null);
assert.equal(rangesInText('',null).length,0);

// 同じ週の土日の行は「ほかの週末」にしない
const sat=ev({id:'a',period:'12/26(土)',date_start:'2026-12-26',date_end:'2026-12-26'});
const sun=ev({id:'b',period:'12/27(日)',date_start:'2026-12-27',date_end:'2026-12-27'});
assert.equal(listedWeekendsSpan(sat,[sat,sun]),null);
// 別の週末にも載っていれば範囲を示す（祝日の月曜は前の土曜の週）
const next=ev({id:'c',period:'1/9〜11',date_start:'2027-01-09',date_end:'2027-01-11'});
const span=listedWeekendsSpan(sat,[sat,sun,next]);
assert.equal(span.label,'12/26〜1/11'); assert.equal(span.weekends,2); assert.equal(span.basis,'listed_weekends');
// 会場が違えば別の行事
assert.equal(listedWeekendsSpan(sat,[sat,{...next,venue:'別会場'}]),null);

// 表示と出力
const [a]=annotateLongRun([withQuote('2026年11月20日～2027年2月17日')]);
assert.equal(longRunBadgeText(a._long_run),'長期開催');
assert.equal(cardPeriod(a),'11/20〜2/17');
assert.equal(outputPeriod(a),'11/20〜2/17（長期開催）');
assert.equal(copyValues(a).datetime,'11/20〜2/17（長期開催）　17:00〜22:00');
assert.equal(eventDraftRow(a).period,'11/20〜2/17（長期開催）');
const [, , c]=annotateLongRun([sat,sun,next]);
assert.equal(outputPeriod(c),'1/9〜11（ほかの週末も開催）');
assert.equal(longRunBadgeText(c._long_run),'ほかの週末も開催（掲載 12/26〜1/11）');
assert.equal(cardPeriod(c),'1/9〜11');
// 長期でなければそのまま
const [plain]=annotateLongRun([ev()]);
assert.equal(plain._long_run,undefined); assert.equal(cardPeriod(plain),'12/26・27'); assert.equal(outputPeriod(plain),'12/26・27');
assert.equal(copyValues(ev()).datetime,'12/26・27　17:00〜22:00');
// 元の行は変えない
const orig=withQuote('2026年11月20日～2027年2月17日'); annotateLongRun([orig]); assert.equal(orig._long_run,undefined);
console.log('long_run_period tests passed');
