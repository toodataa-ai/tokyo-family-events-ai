import assert from 'node:assert/strict';
import {applicationDeadline,applicationStatus,applicationText,todayJst} from '../site/application-status.js';

const ev = (note, date='2027-01-16', required=true) => ({date_start:date, reservation:{required, note}});

// 締切日の読み取り（note に書かれたものだけ）
assert.equal(applicationDeadline(ev('抽選。オンラインフォームで12月17日まで申込（10組）。')), '2026-12-17');
assert.equal(applicationDeadline(ev('抽選（応募多数の場合）。申込締切12月20日（日）。20組。','2026-12-26')), '2026-12-20');
assert.equal(applicationDeadline(ev('超過時抽選（定員20名）。締切は12月24日必着（往復はがき・電子申請）。','2027-01-17')), '2026-12-24');
assert.equal(applicationDeadline(ev('電子申請・電話・来所で事前予約。締切1月14日17時15分。')), '2027-01-14');
assert.equal(applicationDeadline(ev('申込用紙を12/25までに本人が提出。','2026-12-26')), '2026-12-25');
// 開催日が続く「締切は1/9開催分が…」は締切日として読まない
assert.equal(applicationDeadline(ev('事前申込制。締切は1/9開催分が1/3、1/11開催分が1/4。','2027-01-09')), '');
// 日付が書かれていない（定員到達で締切など）は分からない
assert.equal(applicationDeadline(ev('事前予約制（6家族、25名程度）。公式ページの申込フォームから。','2026-12-27')), '');
// 受付開始日は締切ではない
assert.equal(applicationDeadline(ev('※11/27(金)18:00よりご予約受付開始。','2026-12-27')), '');

// 状態と表示
const passed = applicationStatus(ev('抽選。申込フォームから12月22日まで申込（各回30名）。','2027-01-11'), '2026-12-24');
assert.equal(passed.required, true);
assert.equal(passed.deadlinePassed, true);
assert.equal(passed.deadlineLabel, '申込締切済み');
assert.match(applicationText(ev('抽選。申込フォームから12月22日まで申込（各回30名）。','2027-01-11'), '2026-12-24'), /^【申込締切済み（12\/22）】事前申込制/);
const open = applicationStatus(ev('電子申請で事前予約。締切1月14日17時15分。'), '2026-12-24');
assert.equal(open.deadlinePassed, false);
assert.equal(open.deadlineLabel, '締切 1/14');
assert.equal(open.badge, '事前申込制');
assert.match(applicationText(ev('電子申請で事前予約。締切1月14日17時15分。'), '2026-12-24'), /^事前申込制・締切1\/14　/);
assert.equal(applicationStatus({reservation:{required:false,note:'申込不要'}}).badge, '申込不要');
assert.equal(applicationText({reservation:{required:false,note:'申込不要'}}), '申込不要');
assert.equal(applicationText({}), '申込方法は公式サイトでご確認ください');
assert.equal(todayJst(Date.parse('2026-12-23T16:00:00Z')), '2026-12-24');

console.log('application status: OK');
