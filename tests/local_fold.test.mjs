import assert from 'node:assert/strict';
import fs from 'node:fs';
import {foldedNameSet,isFoldedEvent,splitFoldedEvents,foldLabel} from '../site/local-fold.js';

const data=JSON.parse(fs.readFileSync(new URL('../site/curation/folded_events.json',import.meta.url),'utf8'));
// 1件ずつ確認した結果であること（理由つき・重複なし・たたむ/残すが重ならない）
assert.ok(Array.isArray(data.folded)&&data.folded.length>0);
for(const r of [...data.folded,...data.reviewed_kept]){assert.ok(r.name&&r.reason,'name and reason required');}
const f=data.folded.map(r=>r.name),k=data.reviewed_kept.map(r=>r.name);
assert.equal(new Set(f).size,f.length,'no duplicate folded names');
assert.equal(f.filter(n=>k.includes(n)).length,0,'folded and kept must not overlap');
// 季節の特別な回・有名施設は、たたむ一覧に入れない
for(const n of f){assert.doesNotMatch(n,/クリスマス|お正月|正月|新春|サンタ|スカイツリー|イルミ/,`special event must not be folded: ${n}`);}

const fd={label:'近所の小さな催し',folded:[{name:'A児童館 ひろば',reason:'定例'}]};
assert.equal(foldLabel(fd),'近所の小さな催し');
assert.equal(foldLabel(null),'近所の小さな催し');
const names=foldedNameSet(fd);
assert.ok(isFoldedEvent({name:'A児童館 ひろば'},names));
assert.ok(!isFoldedEvent({name:'B 有名イルミ'},names));
assert.ok(!isFoldedEvent({name:'A児童館 ひろば'},new Set()));
// フェスのまとめ表示は、中身が全部たたむ対象のときだけたたむ
assert.ok(isFoldedEvent({_festival_group:true,_festival_members:[{name:'A児童館 ひろば'}]},names));
assert.ok(!isFoldedEvent({_festival_group:true,_festival_members:[{name:'A児童館 ひろば'},{name:'X'}]},names));
const s=splitFoldedEvents([{name:'X'},{name:'A児童館 ひろば'},{name:'Y'}],fd);
assert.deepEqual(s.main.map(e=>e.name),['X','Y']);
assert.deepEqual(s.folded.map(e=>e.name),['A児童館 ひろば']);
// 一覧ファイルが読めないときは何もたたまない（全部表示）
assert.equal(splitFoldedEvents([{name:'A児童館 ひろば'}],null).main.length,1);
console.log('local fold OK');
