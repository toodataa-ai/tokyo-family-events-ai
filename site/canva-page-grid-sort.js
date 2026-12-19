// Canva-like page grid sorter. Two columns of page tiles; each event page holds two cards.
// Page tiles never move: only the cards flow between fixed slots, so the target under the
// finger is stable (no jitter). Long-press a card to move one event, long-press a page
// number to move the whole page (both events). Saves only on drop; never edits event data.
export const LONG_PRESS_MS=230;
export const MOVE_TOLERANCE_PX=9;

export function gridOrderedIds(grid){
  return Array.from(grid.querySelectorAll('.cpg-card')).map(card=>card.dataset.id);
}
// Nearest slot centre in 2D. Slots are fixed tiles, so this is stable while dragging.
export function nearestIndex(centres,x,y){
  let best=-1,dist=Infinity;
  centres.forEach((c,i)=>{const d=(c.x-x)**2+(c.y-y)**2;if(d<dist){dist=d;best=i;}});
  return best;
}
// Move a contiguous block (1 event, or one page = up to 2 events) to a new start index.
export function moveBlock(ids,start,length,toStart){
  const next=[...ids];
  const block=next.splice(start,length);
  const to=Math.max(0,Math.min(next.length,toStart));
  next.splice(to,0,...block);
  return next;
}
export function createPageGridSorter({grid,scrollArea,onCommit,onCancel,onDragState=()=>{}}){
  let pending=null,active=null;
  const reduceMotion=()=>window.matchMedia?.('(prefers-reduced-motion: reduce)').matches;
  const slots=()=>Array.from(grid.querySelectorAll('.cpg-slot'));
  const tiles=()=>Array.from(grid.querySelectorAll('.cpg-page[data-page-index]'));
  const centre=el=>{const b=el.getBoundingClientRect();return {x:b.left+b.width/2,y:b.top+b.height/2};};
  const cardById=id=>grid.querySelector('.cpg-card[data-id="'+CSS.escape(id)+'"]');

  // Re-pack cards into the fixed slots in the given order, animating each card from its old place.
  function layout(order){
    const cards=order.map(cardById),old=new Map(cards.map(c=>[c,c.getBoundingClientRect()]));
    for(const c of cards)c._cpgFlip?.cancel();
    const s=slots();
    cards.forEach((card,i)=>{if(card.parentNode!==s[i])s[i].appendChild(card);});
    if(reduceMotion())return;
    for(const card of cards){
      const a=old.get(card),b=card.getBoundingClientRect();
      const dx=a.left-b.left,dy=a.top-b.top;
      if(Math.abs(dx)<.5&&Math.abs(dy)<.5)continue;
      card._cpgFlip=card.animate(
        [{transform:'translate3d('+dx+'px,'+dy+'px,0)'},{transform:'translate3d(0,0,0)'}],
        {duration:180,easing:'cubic-bezier(.2,.8,.3,1)'}
      );
    }
  }
  function target(x,y){
    if(active.kind==='card'){
      const i=nearestIndex(slots().slice(0,active.before.length).map(centre),x,y);
      return moveBlock(active.order,active.order.indexOf(active.ids[0]),1,i);
    }
    const t=tiles(),pages=Math.ceil(active.before.length/2);
    const p=nearestIndex(t.slice(0,pages).map(centre),x,y);
    const start=active.order.indexOf(active.ids[0]);
    return moveBlock(active.order,start,active.ids.length,p*2);
  }
  function place(){
    const next=target(active.x,active.y);
    if(next.join('\n')===active.order.join('\n'))return;
    active.order=next;
    layout(next);
    onDragState({kind:active.kind,order:next,ids:active.ids});
  }
  function scrollFrame(){
    if(!active)return;
    const pageScroll=scrollArea.scrollHeight<=scrollArea.clientHeight&&document.scrollingElement;
    const area=pageScroll||scrollArea;
    const b=pageScroll?{top:0,bottom:window.innerHeight,height:window.innerHeight}:scrollArea.getBoundingClientRect();
    const edge=Math.min(80,b.height*.2);
    let v=0;
    if(active.y<b.top+edge)v=-Math.min(16,((b.top+edge-active.y)/edge)*16);
    else if(active.y>b.bottom-edge)v=Math.min(16,((active.y-(b.bottom-edge))/edge)*16);
    if(v){const old=area.scrollTop;area.scrollTop+=v;if(area.scrollTop!==old)place();}
    active.frame=requestAnimationFrame(scrollFrame);
  }
  function start(p){
    const source=p.kind==='card'?p.el:p.el.closest('.cpg-tile')?.querySelector('.cpg-page');
    if(!source)return;
    const b=source.getBoundingClientRect(),ghost=source.cloneNode(true);
    ghost.removeAttribute('id');
    ghost.classList.add('cpg-ghost');
    Object.assign(ghost.style,{left:b.left+'px',top:b.top+'px',width:b.width+'px',height:b.height+'px'});
    document.body.appendChild(ghost);
    const before=gridOrderedIds(grid);
    const ids=p.kind==='card'?[p.el.dataset.id]:Array.from(source.querySelectorAll('.cpg-card')).map(c=>c.dataset.id);
    if(!ids.length){ghost.remove();return;}
    active={kind:p.kind,ids,ghost,pointerId:p.pointerId,sx:p.x,sy:p.y,x:p.x,y:p.y,before,order:[...before],frame:0};
    ids.forEach(id=>cardById(id)?.classList.add('cpg-placeholder'));
    if(p.kind==='page')source.classList.add('cpg-page-lifted');
    document.documentElement.classList.add('cpg-sorting');
    navigator.vibrate?.(12);
    requestAnimationFrame(()=>ghost.classList.add('cpg-ghost-lifted'));
    active.frame=requestAnimationFrame(scrollFrame);
  }
  function finish(commit){
    if(pending){clearTimeout(pending.timer);pending=null;}
    if(!active)return;
    const d=active;active=null;
    cancelAnimationFrame(d.frame);
    d.ghost.remove();
    grid.querySelectorAll('.cpg-placeholder').forEach(c=>c.classList.remove('cpg-placeholder'));
    grid.querySelectorAll('.cpg-page-lifted').forEach(c=>c.classList.remove('cpg-page-lifted'));
    document.documentElement.classList.remove('cpg-sorting');
    const changed=d.order.some((id,i)=>id!==d.before[i]);
    if(!commit||!changed){if(changed)onCancel();return;}
    const from=d.before.indexOf(d.ids[0]),to=d.order.indexOf(d.ids[0]);
    onCommit(d.order,d.kind==='card'
      ?{kind:'card',from:from+1,to:to+1}
      :{kind:'page',from:Math.floor(from/2)+2,to:Math.floor(to/2)+2});
  }
  grid.addEventListener('pointerdown',e=>{
    if(active||pending||(e.pointerType==='mouse'&&e.button!==0))return;
    if(e.target.closest('button:not(.cpg-page-handle),select,a'))return;
    const handle=e.target.closest('.cpg-page-handle'),card=e.target.closest('.cpg-card');
    const el=handle||card;if(!el||!grid.contains(el))return;
    const p={kind:handle?'page':'card',el,pointerId:e.pointerId,x:e.clientX,y:e.clientY};
    if(e.pointerType==='mouse'){e.preventDefault();start(p);return;}
    // Touch: a short hold starts the drag; moving first means the user is scrolling.
    p.timer=setTimeout(()=>{if(pending===p){pending=null;start(p);}},LONG_PRESS_MS);
    pending=p;
  });
  // A non-passive touchmove lets us stop page scrolling once a drag is active (iOS Safari).
  grid.addEventListener('touchmove',e=>{if(active)e.preventDefault();},{passive:false});
  grid.addEventListener('contextmenu',e=>{if(active||pending)e.preventDefault();});
  const w=globalThis.window;
  w.addEventListener('pointermove',e=>{
    if(pending&&e.pointerId===pending.pointerId){
      if(Math.hypot(e.clientX-pending.x,e.clientY-pending.y)>MOVE_TOLERANCE_PX){clearTimeout(pending.timer);pending=null;}
      return;
    }
    if(!active||e.pointerId!==active.pointerId)return;
    e.preventDefault();
    active.x=e.clientX;active.y=e.clientY;
    active.ghost.style.transform='translate3d('+(e.clientX-active.sx)+'px,'+(e.clientY-active.sy)+'px,0)';
    place();
  },{passive:false});
  w.addEventListener('pointerup',e=>{
    if(pending&&e.pointerId===pending.pointerId){clearTimeout(pending.timer);pending=null;return;}
    if(active&&e.pointerId===active.pointerId){e.preventDefault();finish(true);}
  });
  w.addEventListener('pointercancel',e=>{
    if(pending&&e.pointerId===pending.pointerId){clearTimeout(pending.timer);pending=null;}
    if(active&&e.pointerId===active.pointerId)finish(false);
  });
  // Keyboard fallback: arrows move the focused card by one position.
  grid.addEventListener('keydown',e=>{
    const card=e.target.closest('.cpg-card');
    if(!card||!['ArrowLeft','ArrowRight','ArrowUp','ArrowDown'].includes(e.key))return;
    const before=gridOrderedIds(grid),from=before.indexOf(card.dataset.id);
    const to=from+(e.key==='ArrowLeft'||e.key==='ArrowUp'?-1:1);
    if(from<0||to<0||to>=before.length)return;
    e.preventDefault();
    onCommit(moveBlock(before,from,1,to),{kind:'card',from:from+1,to:to+1,focusId:card.dataset.id});
  });
  return {cancel:()=>finish(false)};
}
