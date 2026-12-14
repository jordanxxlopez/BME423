'use strict';
// Module III final-exam pages, laid out like the cumulative-final workspace of the other courses:
// Study this first · Final exam, Notes by topic, What to know by the end · final exam, What you can be asked.
// Topics are the Module III units in lecture order. Every topic opens and closes, and Expand/Collapse/Print work on the page.
(function(){
 if(typeof BME_M3_FINAL4==='undefined'||typeof BME_MODULE_III==='undefined')return;
 const D=BME_M3_FINAL4.units,F=typeof BME_M2_FINAL!=='undefined'?BME_M2_FINAL:null;
 const LEVEL={'certain':'On every final','very likely':'Very likely on the final','likely':'Likely on the final','possible':'Possible on the final','less likely':'Less likely on the final'};
 const badge=u=>`<span class="f4-badge f4-w${u.weight}">${LEVEL[u.level]||''}${u.key==='select'?'':' · about '+Math.round(u.p*100)+'%'}</span>`;
 const blk=x=>typeof x==='string'?{text:x,math:[]}:{text:x.text||'',math:x.math||[]};
 const blocks=list=>(list||[]).map(blk).map(b=>`<p>${rich(b.text)}</p>${b.math.map(displayMath).join('')}`).join('');
 const stepsHTML=st=>`<div class="m2-steps">${(st||[]).map((s,i)=>m2StepHTML({title:s.title,general:s.general||[],work:s.work||[],words:s.words||''},i)).join('')}</div>`;
 const KIND={concept:'Explain',variation:'Variation',calculation:'Calculate','read-output':'Read the output',choose:'Choose the test'};
 const qItem=(n,kind,q,body)=>`<details class="f4-q"><summary><span class="f4-kind">${esc(kind)}</span> <span class="f4-n">${n}</span> ${rich(q)}</summary><div class="f4-a">${body}</div></details>`;
 const caseQ=(n,id,kind)=>{const c=m2Cases.get(id);if(!c)return '';const q=c.tasks&&c.tasks.length?c.tasks.join(' '):c.title;return qItem(n,kind,c.title,m2CaseHTML(c,true))};
 const controls=`<div class="row f4-controls"><button data-f4-open="1">Expand topics</button><button data-f4-open="0">Collapse topics</button><button data-f4-print>Print</button></div>`;
 const intro=(t,p)=>`<span class="tag">MODULE III · FINAL EXAM</span><h1>${t}</h1><p>${p}</p>`;
 const examFacts=()=>F?`<div class="card f4-facts"><p><strong>On the final.</strong> ${esc(F.exam.when)} in ${esc(F.exam.where)}. ${esc(F.exam.length)}, ${esc(F.exam.questions)}. ${esc(F.exam.covers)}</p><p>${esc(F.exam.select)}</p></div>`:'';

 // A converted question shows the way the course's worked problems do: setup, data table, questions, hypotheses, every step, conclusion.
 function caseFull(c){if(!c)return '';const step=(x,i)=>{let h=m2StepHTML({title:x.title,general:x.general||[],work:x.work||[],words:x.words||''},i);if(x.table)h=h.replace(/<\/div>$/,m2Table(x.table)+'</div>');return h};
  return `<div class="m2-case-prompt"><h3>${esc(c.title)}</h3><p>${rich(c.context)}</p>${c.table?m2Table(c.table):''}${c.rOutput?`<pre class="m2n-r">${esc(Array.isArray(c.rOutput)?c.rOutput.join('\n'):String(c.rOutput))}</pre>`:''}<ol>${(c.tasks||[]).map(t=>`<li>${rich(t)}</li>`).join('')}</ol></div>${c.hypotheses?m2Hypotheses(c.hypotheses):''}<div class="m2-steps">${(c.steps||[]).map(step).join('')}</div>${c.conclusion?`<p class="m2-conclusion"><strong>Conclusion.</strong> ${rich(c.conclusion)}</p>`:''}`}
 function askList(u,start=1,withConcept=true){let n=start;const out=[];
  u.questions.supp.forEach(id=>out.push(caseQ(n++,id,'Calculate')));
  u.questions.exam.forEach(id=>out.push(caseQ(n++,id,'Calculate')));
  (u.ask||[]).filter(a=>withConcept||a.kind!=='concept').forEach(a=>out.push(a.case?qItem(n++,KIND[a.kind]||'Calculate',a.case.title,caseFull(a.case)):qItem(n++,KIND[a.kind]||'Explain',a.q,blocks(a.a)+(a.steps?stepsHTML(a.steps):''))));
  (u.variations||[]).forEach(v=>{const ex=v.example||{};if(ex.case)out.push(qItem(n++,'Variation',ex.case.title,caseFull(ex.case)));else if(ex.question)out.push(qItem(n++,'Variation',ex.question,stepsHTML(ex.steps)+`<p><strong>${rich(ex.answer||'')}</strong></p>`))});
  return out.join('')}
 function variationsHTML(u){if(!(u.variations||[]).length)return '';return `<details class="f4-sub"><summary>When the question changes · ${u.variations.length} variations</summary>${u.variations.map((v,i)=>`<details class="f4-var"><summary>${i+1}. ${rich(blk(v.name).text)}</summary>${blocks([v.changes])}${v.solve&&v.solve.length?`<h4>Solving it this way</h4>${stepsHTML(v.solve)}`:''}${v.example&&v.example.case?`<h4>Worked example</h4>${caseFull(v.example.case)}`:v.example&&v.example.question?`<h4>Worked example</h4><p class="f4-question">${rich(v.example.question)}</p>${stepsHTML(v.example.steps)}<p><strong>${rich(v.example.answer||'')}</strong></p>`:''}</details>`).join('')}</details>`}

 const tryAt={};
 function tryIt(u){const L=(u.tries||[]).filter(id=>m2Cases.get(id));if(!L.length)return '';const i=Math.min(tryAt[u.key]||0,L.length-1),c=m2Cases.get(L[i]);
  return `<details class="f4-sub" ${tryAt[u.key]!==undefined?'open':''}><summary>Try it yourself · ${L.length} problems</summary><p class="small muted">The steps are hidden. The final number goes in the box, and one step at a time can be revealed when stuck.</p><div class="row rapid-navigation" role="group" aria-label="Practice problems"><button data-f4-try="${u.key}" data-d="-1" ${i?'':'disabled'}>‹ Previous</button><label class="rapid-select" style="flex:1 1 260px;min-width:0"><span class="sr-only">Choose a problem</span><select data-f4-trysel="${u.key}" aria-label="Choose a problem" style="width:100%">${L.map((id,j)=>`<option value="${j}" ${j===i?'selected':''}>${j+1} of ${L.length} · ${esc(m2Cases.get(id).title)}</option>`).join('')}</select></label><button class="primary" data-f4-try="${u.key}" data-d="1" ${i<L.length-1?'':'disabled'}>Next ›</button></div>${m2CaseHTML(c,false)}</details>`}
 const fullAnswer=u=>u.main&&m2Cases.get(u.main)?`<details class="f4-sub"><summary>A full answer, step by step</summary>${m2CaseHTML(m2Cases.get(u.main),true)}</details>`:'';
 // Topic bodies are built only when a topic is opened, so each page opens quickly.
 const sfBody=u=>`<details class="f4-sub" open><summary>I can explain and apply these ideas</summary><div class="pair"><div class="teaching">${blocks(u.core)}${(u.ideas||[]).map(b=>`<h4>${rich(b.heading)}</h4>${blocks(b.points)}`).join('')}${u.formulas&&u.formulas.length?`<h4>Equations</h4>${u.formulas.map(f=>`<p>${rich(blk(f.meaning).text)}</p>${displayMath(f.tex)}`).join('')}`:''}${u.table?`<h4>The table to use</h4>${blocks([u.table.which,u.table.how])}`:''}${note('f4:'+u.key)}</div><div class="slide-wrap"><img class="sourcepic" loading="lazy" data-zoom src="${u.reviewImg}" alt="Final review page for ${esc(u.title)}"></div></div></details>
   ${fullAnswer(u)}${variationsHTML(u)}${tryIt(u)}${u.traps&&u.traps.length?`<details class="f4-sub"><summary>Mistakes to avoid</summary>${blocks(u.traps)}</details>`:''}<h3>What you can be asked</h3>${askList(u)}`;
 const btBody=u=>`<details class="f4-sub" open><summary>I can explain and apply these ideas</summary>${u.lecture.length?u.lecture.map(s=>`<div class="pair f4-note"><div class="teaching"><h4>${esc(s.title)}</h4>${m2Paragraphs(s.paragraphs)}${(s.equations||[]).map(displayMath).join('')}${s.case&&m2Cases.get(s.case)?`<h4>Apply it · write the work in order</h4>${m2CaseHTML(m2Cases.get(s.case),true,s.subset||null)}`:''}</div><div class="slide-wrap"><img class="sourcepic" loading="lazy" data-zoom src="assets/session${u.id}/${s.page}.webp" alt="${esc(s.source||s.title)}"><p class="caption">${esc(s.source||'')}</p></div></div>`).join(''):blocks(u.core)}</details>
   ${fullAnswer(u)}${variationsHTML(u)}${tryIt(u)}<h3>What you can be asked</h3>${askList(u)||(u.recall||[]).map((r,j)=>qItem(j+1,'Explain',r.q,blocks([r.a]))).join('')}`;
 const knowBody=u=>`${(u.objectives||[]).map(o=>`<details class="f4-sub"><summary>${rich(blk(o.objective).text)}</summary>${(o.questions||[]).map(q=>q.case?`<details class="f4-q"><summary>${esc(q.case.title)}</summary><div class="f4-a">${caseFull(q.case)}</div></details>`:`<details class="f4-q"><summary>${rich(q.q)}</summary><div class="f4-a">${blocks(q.a)}</div></details>`).join('')}${o.why?`<details class="f4-why"><summary>Why this is a study priority</summary><p>${rich(blk(o.why).text)}</p></details>`:''}</details>`).join('')||'<p class="muted">Goals for this topic are being written.</p>'}${fullAnswer(u)}${tryIt(u)}`;
 const askBody=u=>askList(u);
 const BODY={sf:sfBody,bt:btBody,know:knowBody,ask:askBody};
 const shell=(k,u,i)=>`<details class="f4-topic" data-f4-lazy="${k}|${u.key}"><summary><span class="f4-n">${i+1}</span> · ${esc(u.title)} ${badge(u)}</summary><div class="f4-body"></div></details>`;
 function studyFirst(){return intro('Study this first · Final exam','If only one page is studied for the final, it is this one. It holds Sessions 17 to 26 in lecture order, each topic weighted by how likely it is to be on the final. Each topic has the ideas to explain and apply, the full answer worked step by step, the variations the final can use, practice problems, and the questions that can be asked, each with its answer.')+examFacts()+controls+D.map((u,i)=>shell('sf',u,i)).join('')}
 function byTopic(){return intro('Notes by topic · Sessions 17–26','Each topic brings together every lecture slide that teaches it, in lecture order, with the slide beside it and the work written out in order wherever the slide has a problem. The full answer, the variations, practice problems and the questions follow.')+controls+D.map((u,i)=>shell('bt',u,i)).join('')}
 function knowEnd(){return intro('What to know by the end · final exam','Explain each idea, compute each result the way the final asks it, and tell the method apart from the one it is confused with. Each goal opens to its questions and answers, followed by a full worked answer and practice problems.')+controls+D.map((u,i)=>shell('know',u,i)).join('')}
 let askUnit='all';
 function askAll(){const list=askUnit==='all'?D:D.filter(u=>u.key===askUnit);
  return intro('What you can be asked','Practice the reasoning behind each kind of question, so a changed design, a different number of groups, ties, or a different table layout still makes sense. Each question opens to its full answer.')+
  `<label class="rapid-select">Topic <select id="f4AskUnit" aria-label="Choose a topic"><option value="all">All topics</option>${D.map((u,i)=>`<option value="${u.key}" ${askUnit===u.key?'selected':''}>${i+1} · ${esc(u.title)}</option>`).join('')}</select></label>`+controls+
  list.map(u=>shell('ask',u,D.indexOf(u))).join('')}
 const fill=d=>{const b=d.querySelector(':scope>.f4-body');if(!b||b.dataset.filled)return;const [k,key]=d.dataset.f4Lazy.split('|');const u=D.find(x=>x.key===key);b.innerHTML=BODY[k](u);b.dataset.filled='1';typesetContent()};
 document.addEventListener('toggle',e=>{const d=e.target;if(d.matches&&d.matches('details[data-f4-lazy]')&&d.open)fill(d)},true);
 const VIEWS={m2sf:studyFirst,m2bytopic:byTopic,m2knowfinal:knowEnd,m2ask:askAll};
 const NAMES=[['m2sf','Study this first · Final exam'],['m2bytopic','Notes by topic · Sessions 17–26'],['m2knowfinal','What to know by the end · final exam'],['m2ask','What you can be asked']];
 NAMES.forEach(([k])=>m2Views.add(k));
 const prevScreen=m2Screen;m2Screen=function(){const f=VIEWS[view];return f&&window.BME_SCOPE&&BME_SCOPE()===3?f():prevScreen()};
 const prevNav=nav;nav=function(){prevNav();if(!(window.BME_SCOPE&&BME_SCOPE()===3&&inModuleII()))return;const w=$('#workNav');if(!w||w.querySelector('[data-view="m2sf"]'))return;
  const label=w.querySelector('.nav-label');const html=`<div class="nav-label">Your workspace · Module III</div>${NAMES.map(([k,t])=>`<button data-view="${k}" class="${view===k?'active':''}">${t}</button>`).join('')}`;
  if(label)label.insertAdjacentHTML('beforebegin',html);else w.insertAdjacentHTML('afterbegin',html);
  w.querySelectorAll('[data-view="m2guide"]').forEach(b=>b.textContent='What to know by the end · method by method')};
 document.addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;
  if(b.dataset.f4Open!==undefined){document.querySelectorAll('#content details.f4-topic').forEach(d=>{d.open=b.dataset.f4Open==='1';if(d.open)fill(d)})}
  if(b.dataset.f4Print!==undefined){document.querySelectorAll('#content details.f4-topic').forEach(d=>{d.open=true;fill(d)});document.querySelectorAll('#content details').forEach(d=>d.open=true);window.print()}});
 document.addEventListener('change',e=>{if(e.target.id==='f4AskUnit'){askUnit=e.target.value;render()}if(e.target.dataset.f4Trysel){tryAt[e.target.dataset.f4Trysel]=Number(e.target.value);keep()}});
 // Any refresh of these pages (practice buttons, answer checks) keeps the open topics, the open sections and the scroll position.
 let lastView=null;
 const prevRender=render;render=function(){const same=VIEWS[view]&&lastView===view,y=window.scrollY,st={};
  if(same)document.querySelectorAll('#content details[data-f4-lazy]').forEach(d=>{if(d.open)st[d.dataset.f4Lazy]=[...d.querySelectorAll('details')].map(x=>x.open)});
  prevRender.apply(this,arguments);lastView=view;
  if(same){Object.entries(st).forEach(([k,flags])=>{const d=document.querySelector(`#content details[data-f4-lazy="${k}"]`);if(!d)return;d.open=true;fill(d);d.querySelectorAll('details').forEach((x,i)=>{if(flags[i]!==undefined)x.open=flags[i]})});window.scrollTo(0,y)}};
 const keep=()=>render();
 document.addEventListener('click',e=>{const b=e.target.closest('[data-f4-try]');if(!b)return;const k=b.dataset.f4Try;tryAt[k]=Math.max(0,(tryAt[k]||0)+Number(b.dataset.d));keep()});
 const css=document.createElement('style');css.textContent=`.f4-topic{border:1px solid var(--line);border-radius:12px;padding:.5rem .8rem;margin:.6rem 0;background:var(--paper);color:var(--ink)}.f4-topic>summary{font-weight:700;font-size:1.08rem;cursor:pointer}.f4-sub{margin:.6rem 0 .6rem .4rem}.f4-sub>summary{font-weight:600;cursor:pointer}.f4-var{margin:.4rem 0 .4rem .6rem}.f4-var>summary{cursor:pointer}.f4-q{border-top:1px solid var(--line);padding:.35rem 0}.f4-q>summary{cursor:pointer}.f4-a{padding:.4rem .2rem .6rem 1rem}.f4-kind{display:inline-block;font-size:.75rem;font-weight:700;padding:.05rem .45rem;border-radius:999px;background:var(--soft);color:var(--ink);border:1px solid var(--line);margin-right:.3rem}.f4-n{font-weight:800;margin-right:.2rem}.f4-badge{font-size:.78rem;font-weight:700;padding:.1rem .5rem;border-radius:999px;margin-left:.4rem;white-space:nowrap}.f4-badge{color:var(--ink);border:1px solid}.f4-w3{background:#f9731626;border-color:#f97316}.f4-w2{background:#14b8a626;border-color:#14b8a6}.f4-w1{background:var(--soft);border-color:var(--line)}.f4-question{font-size:1.04rem;line-height:1.55}.f4-why>summary{font-size:.92rem;opacity:.85;cursor:pointer}.f4-know{margin:1.2rem 0}.f4-note{border-top:1px solid var(--line);padding-top:.6rem;margin-top:.6rem}@media print{.f4-controls,#sidebar,.topbar{display:none!important}}`;document.head.appendChild(css);
})();
