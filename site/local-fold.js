// 「近所の小さな催し」をたたむ（2026-12-15 利用者承認）。データは消さず、表示順と開閉だけを変える。
// 対象は site/curation/folded_events.json に1件ずつ確認して載せた行事名だけ（自動判定はしない）。
export function foldedNameSet(foldData){
  const rows=Array.isArray(foldData?.folded)?foldData.folded:[];
  return new Set(rows.map(r=>String(r?.name||'').trim()).filter(Boolean));
}

export function isFoldedEvent(ev,names){
  if(!names||!names.size||!ev)return false;
  if(ev._festival_group){
    const members=Array.isArray(ev._festival_members)?ev._festival_members:[];
    return members.length>0&&members.every(m=>names.has(String(m?.name||'').trim()));
  }
  return names.has(String(ev.name||'').trim());
}

// 表示用に「ふつう」と「たたむ」に分ける。元の並び順は保つ。
export function splitFoldedEvents(events,foldData){
  const names=foldedNameSet(foldData);
  const main=[],folded=[];
  for(const ev of events||[])(isFoldedEvent(ev,names)?folded:main).push(ev);
  return {main,folded};
}

export function foldLabel(foldData){
  return String(foldData?.label||'近所の小さな催し');
}
