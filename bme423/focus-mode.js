'use strict';
// Focus mode: an optional switch that keeps every page's content but shows it one item at a time.
// When on, each page gets a bar with Back (to the exact place before), Previous and Next, and a
// "jump to" list of everything on the page. Long lists (slides, cases, cards) show one item at a
// time; the rest of the page is unchanged. Off restores the normal pages. Nothing in the data changes.
(function(){
 const KEY='bme423-focus-v1';
 const S=Object.assign({on:false,pos:{}},JSON.parse(localStorage.getItem(KEY)||'{}'));
 const save=()=>localStorage.setItem(KEY,JSON.stringify(S));
 const trail=[];let last=null,restoring=false;
 const here=()=>({view,mod:typeof selectedModule!=='undefined'?selectedModule:null,c:typeof m2Case!=='undefined'?m2Case:null,y:window.scrollY});
 const keyOf=h=>`${h.view}|${h.mod}|${h.c}`;
 const pageKey=()=>keyOf(here());

 // The toggle, placed in the page header next to the existing controls.
 function toggle(){let b=document.getElementById('focusToggle');const bar=document.querySelector('main header,[role=banner]');
  if(!b&&bar){b=document.createElement('button');b.id='focusToggle';b.type='button';bar.insertBefore(b,bar.firstChild.nextSibling);b.addEventListener('click',()=>{S.on=!S.on;save();render()})}
  if(b){b.textContent=S.on?'Focus mode · on':'Focus mode · off';b.className=S.on?'primary':'';b.setAttribute('aria-pressed',S.on)}}

 // The list of items a page is made of: the longest run of sibling slide/question blocks or cards.
 function items(root){
  if(['m2final','m2quiz','m2test','quiz','viewer'].includes(view)||String(view).startsWith('m3'))return null;
  const lessons=[...root.querySelectorAll(':scope > details.lesson')];if(lessons.length>=3)return lessons;
  const groups=[[...root.querySelectorAll(':scope > details')],[...root.querySelectorAll(':scope > .card')],[...root.querySelectorAll(':scope > section')]];
  root.querySelectorAll('ul.m2n-list,.mf-deck,ol').forEach(l=>{const k=[...l.children];if(k.length>=6)groups.push(k)});
  return groups.filter(g=>g.length>=5).sort((a,b)=>b.length-a.length)[0]||null}
 const label=el=>{const t=(el.querySelector('summary,h2,h3,.m2n-title,figcaption')||el).innerText||'';return t.replace(/\s+/g,' ').trim().slice(0,90)||'Item'};

 function apply(){
  toggle();const root=document.getElementById('content');if(!root)return;
  const h=here();if(last&&keyOf(last)!==keyOf(h)&&!restoring){trail.push(last);if(trail.length>40)trail.shift()}
  restoring=false;last=h;
  document.body.classList.toggle('focus-on',S.on);if(!S.on)return;
  const list=items(root),k=pageKey();
  const heads=[...root.querySelectorAll('h1,h2,h3')].filter(x=>!x.closest('.fm-bar'));
  let i=Math.min(S.pos[k]||0,list?list.length-1:0);
  if(list){list.forEach((el,j)=>{el.classList.toggle('fm-hidden',j!==i);if(j===i&&el.tagName==='DETAILS')el.open=true})}
  const opts=list?list.map((el,j)=>`<option value="${j}" ${j===i?'selected':''}>${j+1} of ${list.length} · ${esc(label(el))}</option>`).join(''):heads.map((x,j)=>`<option value="h${j}">${esc(x.innerText.replace(/\s+/g,' ').slice(0,90))}</option>`).join('');
  const nav=`<button data-fm="back" ${trail.length?'':'disabled'}>← Back</button>${list?`<button data-fm="prev" ${i?'':'disabled'}>‹ Previous</button><button class="primary" data-fm="next" ${i<list.length-1?'':'disabled'}>Next ›</button>`:''}<label class="fm-jump">${list?'Go to':'Jump to'} <select data-fm="jump">${list?'':'<option value="">Choose a heading…</option>'}${opts}</select></label><button data-fm="top">Top ↑</button>`;
  const bar=document.createElement('div');bar.className='fm-bar';bar.innerHTML=nav;root.insertBefore(bar,root.firstChild);
  if(list&&list.length>1){const foot=document.createElement('div');foot.className='fm-bar fm-foot';foot.innerHTML=`<button data-fm="prev" ${i?'':'disabled'}>‹ Previous</button><span>${i+1} of ${list.length}</span><button class="primary" data-fm="next" ${i<list.length-1?'':'disabled'}>Next ›</button>`;list[i].after(foot)}
  root._fm={list,heads}}

 function go2(i){const root=document.getElementById('content'),L=root._fm&&root._fm.list;if(!L)return;S.pos[pageKey()]=Math.max(0,Math.min(L.length-1,i));save();render();const t=root.querySelector('.fm-bar');t&&t.scrollIntoView({block:'start'})}
 document.addEventListener('click',e=>{const b=e.target.closest('[data-fm]');if(!b||b.tagName==='SELECT')return;const a=b.dataset.fm,k=pageKey();
  if(a==='next')go2((S.pos[k]||0)+1);if(a==='prev')go2((S.pos[k]||0)-1);if(a==='top')window.scrollTo(0,0);
  if(a==='back'&&trail.length){const t=trail.pop();restoring=true;if(typeof selectedModule!=='undefined'&&t.mod!==null)selectedModule=t.mod;if(typeof m2Case!=='undefined'&&t.c!==null)m2Case=t.c;view=t.view;render();window.scrollTo(0,t.y||0)}});
 document.addEventListener('change',e=>{const s=e.target;if(s.dataset.fm!=='jump')return;const v=s.value;if(v==='')return;
  if(v[0]==='h'){const root=document.getElementById('content');const x=root._fm.heads[Number(v.slice(1))];x&&x.scrollIntoView({block:'start'})}else go2(Number(v))});
 document.addEventListener('keydown',e=>{if(!S.on||/INPUT|SELECT|TEXTAREA/.test(e.target.tagName))return;const k=pageKey();if(e.key==='ArrowRight')go2((S.pos[k]||0)+1);if(e.key==='ArrowLeft')go2((S.pos[k]||0)-1)});

 const prevRender=render;render=function(){prevRender.apply(this,arguments);try{apply()}catch(err){console.error('focus mode',err)}};
 const css=document.createElement('style');css.textContent=`.fm-hidden{display:none!important}.fm-bar{position:sticky;top:0;z-index:20;display:flex;flex-wrap:wrap;gap:.5rem;align-items:center;padding:.6rem .7rem;margin:0 0 1rem;border-radius:12px;background:var(--paper);color:var(--ink);border:1px solid var(--line);box-shadow:0 2px 10px #0002}.fm-foot{position:static;justify-content:space-between;margin-top:1rem}.fm-bar{max-width:100%;box-sizing:border-box}.fm-jump{display:flex;gap:.4rem;align-items:center;flex:1 1 220px;min-width:0}.fm-jump select{flex:1;min-width:0;width:100%;text-overflow:ellipsis}body.focus-on details.lesson[open]>summary{font-size:1.1rem}`;document.head.appendChild(css);
 render();
})();
