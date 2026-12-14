'use strict';
// MODULE III · Final exam, run through the MODULE II screens. Entering Module III swaps the Module II
// lists (collections, methods, cases, questions, course-style and neuroscience problems, practice finals)
// for the Module III ones built by authoring/build_m3_scope.py, in place, so every Module II page and
// add-on works the same way: the same workspace pages and the same lesson cards with the work inside.
// Leaving Module III puts the Module II lists back.
(function(){
 if(typeof BME_MODULE_III==='undefined'||typeof M2==='undefined')return;
 const X=BME_MODULE_III,PR=typeof BME_MODULE_II_PRACTICE!=='undefined'?BME_MODULE_II_PRACTICE:null,N=typeof BME_MODULE_II_NEURO!=='undefined'?BME_MODULE_II_NEURO:null,F=typeof BME_M2_FINAL!=='undefined'?BME_M2_FINAL:null;
 const KEY='bme423-scope';
 const lists=()=>[[M2.modules,'modules'],[M2.methods,'methods'],[M2.cases,'cases'],[M2.questions,'questions'],[M2.sourceNotes,'sourceNotes'],[PR&&PR.cases,'pr'],[N&&N.cases,'nc'],[N&&N.questions,'nq'],[F&&F.papers,'fp']].filter(x=>x[0]);
 const two={},three={modules:X.modules,methods:X.methods,cases:X.cases,questions:X.questions,sourceNotes:X.sourceNotes,pr:X.practice,nc:X.neuro.cases,nq:X.neuro.questions,fp:X.papers};
 let active=2;
 function swap(to){if(to===active)return;
  if(active===2)lists().forEach(([a,k])=>{two[k]=a.slice()});
  const src=to===3?three:two;lists().forEach(([a,k])=>{a.splice(0,a.length,...(src[k]||[]))});
  m2Cases.clear();M2.cases.forEach(c=>m2Cases.set(c.id,c));m2Methods.clear();M2.methods.forEach(m=>m2Methods.set(m.id,m));
  active=to;localStorage.setItem(KEY,String(to))}
 window.BME_SCOPE=()=>active;
 window.BME_ENTER_SCOPE=n=>{swap(n===3?3:2)};
 const U=X.units,unitOf=id=>U.findIndex(u=>u.id===Number(id));
 const pct=p=>Math.round(p*100)+'%';
 const LEVEL={'certain':'On every final','very likely':'Very likely','likely':'Likely','possible':'Possible','less likely':'Less likely'};
 const dots=w=>`<span class="m3-dots" aria-hidden="true">${'●'.repeat(w)}${'○'.repeat(3-w)}</span>`;
 const chance=u=>`${dots(u.weight)} ${LEVEL[u.level]}${u.key==='select'?'':' · about '+pct(u.p)}`;

 // Workspace list for Module III (the same pages as Module II, with the ones that only fit Module II left out).
 const DROP=new Set(['m2videos','m2plain','m2memorize']);
 const RENAME={m2home:'Start · what the final will look like',m2final:'Final exam · select the test, supplemental questions, practice finals',m2neuro:'Neuroscience practice'};
 const prevNav=nav;nav=function(){prevNav();if(active!==3||!inModuleII())return;
  const items=[['m2home'],['m2m3core','If nothing else, learn this'],...M2_NAV.filter(([k])=>!DROP.has(k)&&k!=='m2home')];
  $('#workNav').innerHTML=`<button data-view="courseOverview">Course overview</button><div class="nav-label">MODULE III · Final exam workspace</div>${items.map(([k,t])=>{const title=RENAME[k]||t||(M2_NAV.find(x=>x[0]===k)||[])[1]||k;return `<button data-view="${k}" class="${view===k?'active':''}">${esc(title)}</button>`}).join('')}`;
  $('#moduleNav').innerHTML=`<div class="nav-label">MODULE III · Units in lecture order</div>${U.map((u,i)=>`<button data-module="${u.id}" class="${view==='module'&&selectedModule===u.id?'active':''}"><strong>${i+1}.</strong> ${esc(u.title)}<br><small>${dots(u.weight)} ${u.key==='select'?'Every final':'Session '+u.sessions.join(' and ')+' · '+pct(u.p)}</small></button>`).join('')}`};

 function home(){const w=U.filter(u=>u.key!=='select');
  return `<div class="hero"><span class="tag">MODULE III · FINAL EXAM</span><h1>Everything for the final.<br>In lecture order.</h1><p>${F?esc(F.exam.when)+' in '+esc(F.exam.where)+'. '+esc(F.exam.length)+', '+esc(F.exam.questions)+'.':''} Sessions 17 to 26 only. Each unit is a collection like the Module II sessions, with the teaching, the equations and the full work in each card, weighted by how likely the topic is to be on the final.</p><div class="row"><button class="primary" data-module="${U[0].id}">Start unit 1 · ${esc(U[0].title)}</button><button data-view="m2m3core">If nothing else, learn this</button><button data-view="m2final">Practice finals</button><button data-view="m2neuro">Neuroscience practice</button></div></div>
  <div class="card"><h2>What the final will most likely ask</h2><p>The select-the-test question is on every final. For the written problems, each percentage is the predicted chance that the unit appears. The prediction weighs the supplemental final questions most, then the Homework 3 and 4 points, then the time and the pages given to each topic in the final review.</p>${m2Table({headers:['Unit','Chance','Evidence'],rows:U.map((u,i)=>[`${i+1}. ${u.title}`,u.key==='select'?'On every final':`${LEVEL[u.level]} · ${pct(u.p)}`,u.key==='select'?'Announced for every final':[u.evidence.supplemental?'supplemental question':'',u.evidence.homeworkPoints?u.evidence.homeworkPoints+' homework points':'',u.evidence.reviewLines?u.evidence.reviewLines+' review lines':''].filter(Boolean).join(', ')||'review pages'])})}</div>
  <h2>Units in lecture order</h2><div class="grid">${U.map((u,i)=>{const m=M2.modules.find(x=>x.id===u.id);return `<div class="card"><span class="tag">UNIT ${i+1} · ${u.key==='select'?'EVERY FINAL':'SESSION '+u.sessions.join(' AND ')}</span><h2>${esc(u.title)}</h2><p>${chance(u)}</p><p>${m?m.slides.length:0} cards · ${M2.cases.filter(c=>c.module===u.id).length} worked problems · ${M2.questions.filter(q=>q.module===u.id).length} quiz questions</p><button class="primary" data-module="${u.id}">Open unit ${i+1}</button></div>`}).join('')}</div>
  ${F?`<div class="card"><h2>How every written answer is graded</h2><ol>${F.exam.rules.map(r=>`<li>${esc(r)}</li>`).join('')}</ol></div>`:''}`}
 function core(){return `<span class="tag">MODULE III · IF NOTHING ELSE</span><h1>If nothing else, learn this</h1><p>The must-know for every unit, in lecture order. Each unit's collection has the full teaching and the work.</p>${U.map((u,i)=>`<details class="lesson core-border" ${i===0?'open':''}><summary>${i+1}. ${esc(u.title)} <span class="core-tag">${LEVEL[u.level]}${u.key==='select'?'':' · '+pct(u.p)}</span></summary><div class="teaching">${blocksHTML(u.core)}${u.main&&m2Cases.get(u.main)?`<h3>A full answer, step by step</h3>${m2CaseHTML(m2Cases.get(u.main),true)}`:(()=>{const sl=(M2.modules.find(m=>m.id===u.id)||{slides:[]}).slides.find(x=>x.stepCards);return sl?`<h3>The questions to ask, in order</h3><div class="m2-steps">${sl.stepCards.map((x,i)=>m2StepHTML(x,i)).join('')}</div>`:''})()}${u.table?`<p><strong>Table.</strong> ${rich(u.table)}</p>`:''}<button data-module="${u.id}">Open unit ${i+1}</button></div></details>`).join('')}`}

 // Step cards (the same cards a worked case uses) for slides that list steps, and the real source under each image.
 const blocksHTML=bs=>bs.map(b=>`<p>${rich(b.text)}</p>${(b.math||[]).map(displayMath).join('')}`).join('');
 const prevSlideText=m2SlideText;m2SlideText=function(s){let h=prevSlideText(s);if(active===3&&s.blocks)h=h.replace(/(<section class="slide-lecture teaching"[^>]*>)[\s\S]*?(<\/section>)/,(m,a,b)=>a+blocksHTML(s.blocks)+b);if(active===3&&s.stepCards)h=h.replace(/(<\/section>)/,'$1<div class="m2-steps m3-stepcards">'+s.stepCards.map((x,i)=>m2StepHTML(x,i)).join('')+'</div>');return h};
 const prevSlideCard=m2SlideCard;m2SlideCard=function(s,open){let h=prevSlideCard(s,open);if(active===3&&s.source)h=h.replace(/Original Session \d+ · PDF page \d+/,esc(s.source)).replace(/alt="[^"]*"/,`alt="${esc(s.source)}"`);return h};
 // Worked examples and Practice problems look different at a glance (both modules): worked shows the full
 // solution with no answer box; practice hides the steps and keeps the answer box and the step-by-step reveal.
 const prevProblem=m2ProblemScreen;m2ProblemScreen=function(worked){let h=prevProblem(worked);
  const intro=worked?'<p class="m2-mode worked"><strong>Every step is already worked out below the question.</strong> Read the question, then follow each step, with the general equation first and then the numbers. Switch to Practice problems to try the same kind of question yourself.</p>':'<p class="m2-mode practice"><strong>Your turn.</strong> The steps are hidden. Work the problem, type the final number in the box and check it. Reveal one step at a time only when stuck.</p>';
  h=h.replace(/<p>Each question includes its context, data, requested calculation, and population interpretation\.<\/p>/,intro);
  if(worked)h=h.replace(/<div class="m2-answer">[\s\S]*?<\/div><\/div>/,'');
  return h};
 // Shorter methods are shown only when they are a real shortcut for solving (a faster formula or a check),
 // not a restatement in words; reviewed one by one on 2026-12-11. Applies to Module II and Module III.
 const SHORT_KEEP=new Set(['twoMeans','s18line','s18syx','s18predict','s18compare','s18corr','s19margin','s19mlrtest','s19logistic','s20unpaired','s20paired','s20rmanova','s21rmAnova','s21holm','s21mcnemar','s21diagnostic','s22distance','s22knn','s23knn','s23confusion','s24mwtable','s24wtable','s24wnormal','s25kwties','s27ci','s27paired','s27rmanova','s27mcnemar','s27wilcoxon']);
 const pruneShort=list=>list.forEach(m=>{const b=String(m.id).replace(/^u\d+-/,'');if(!SHORT_KEEP.has(b))m.shortcut='';else if(m.shortcut)m.shortcut=m.shortcut.replace('For p7, ','For example, ')});
 pruneShort(M2.methods);pruneShort(X.methods);
 const emptyShort=/<div class="shortcut">(?:<strong>[^<]*<\/strong>)?<p><\/p><\/div>/g;
 const prevMethodScreen=m2MethodScreen;m2MethodScreen=function(){return prevMethodScreen().replace(emptyShort,'')};
 // In a collection the box appears once per method, on the first card where that method is worked out.
 let shortSeen=null;
 const prevSlideText2=m2SlideText;m2SlideText=function(s){let h=prevSlideText2(s).replace(emptyShort,'');if(!shortSeen)return h;const keep=s.case&&!shortSeen.has(s.topic)&&!!(m2Methods.get(s.topic)||{}).shortcut;if(keep)shortSeen.add(s.topic);return keep?h:h.replace(/<div class="shortcut">[\s\S]*?<\/div>/,'')};
 const prevColl=m2Collection;m2Collection=function(){shortSeen=new Set();try{return prevColl()}finally{shortSeen=null}};
 // Combined notes and Must know hold hundreds of cards, so each card is drawn when it is opened.
 const lazyCard=s=>`<details class="lesson ${s.core?'core-border':''}" data-m3-card="${s.module}:${s.page}"><summary>${s.page}. ${esc(s.title)} ${s.core?'<span class="core-tag">Must know · core review</span>':''}</summary></details>`;
 const prevNotesScreen=m2Screen;m2Screen=function(){if(view==='m2core'||view==='m2notes'){
   if(active!==3){const T=m=>`Session ${m.id} · ${esc(m.title)}`;return view==='m2core'?`<h1>Must know · core review</h1><p class="small muted">Core slides from every MODULE II session. Each card opens to its teaching and worked work.</p>${M2.modules.map(m=>`<h2>${T(m)}</h2>${m.slides.filter(s=>s.core).map(lazyCard).join('')}`).join('')}`:`<h1>Combined teaching notes</h1><p class="small muted">Every slide from every MODULE II session. Each card opens to its teaching and worked work.</p>${M2.modules.map(m=>`<h2>${T(m)}</h2><button data-module="${m.id}">Open Session ${m.id}</button>${m.slides.map(lazyCard).join('')}`).join('')}`}
   if(active===3)return view==='m2core'?`<h1>Must know · core review</h1><p class="small muted">Core cards from every Module III unit. Each card opens to its teaching and worked work.</p>${M2.modules.map(m=>`<h2>${esc(m.title)}</h2>${m.slides.filter(s=>s.core).map(lazyCard).join('')}`).join('')}`:`<h1>Combined teaching notes</h1><p class="small muted">Every card from every Module III unit, in lecture order. Each card opens to its teaching and worked work.</p>${M2.modules.map(m=>`<h2>${esc(m.title)}</h2><button data-module="${m.id}">Open the unit</button>${m.slides.map(lazyCard).join('')}`).join('')}`;
   shortSeen=new Set();try{return prevNotesScreen()}finally{shortSeen=null}}return prevNotesScreen()};
 document.addEventListener('toggle',e=>{const d=e.target;if(!d.dataset||!d.dataset.m3Card||!d.open||d.dataset.filled)return;const [mid,pg]=d.dataset.m3Card.split(':').map(Number);const m=M2.modules.find(x=>x.id===mid),sl=m&&m.slides.find(x=>x.page===pg);if(!sl)return;
  const tmp=document.createElement('div');tmp.innerHTML=m2SlideCard(sl,true);const full=tmp.firstElementChild;if(!full)return;full.dataset.filled='1';d.replaceWith(full);typesetContent()},true);
 // Questions read as exam questions: no symbol list under the question in Module III.
 const prevPrompt=m2CasePrompt;m2CasePrompt=function(c){const h=prevPrompt(c);return active===3?h.replace(/<p class="symbol-key">[\s\S]*?<\/p><\/div>$/,'</div>'):h};
 const prevHome=m2Home;m2Home=function(){return active===3?home():prevHome()};
 const prevScreen=m2Screen;m2Screen=function(){if(active===3&&view==='m2m3core')return core();
  if(active===3&&view==='m2formulas'){const keep=M2.methods.slice();M2.methods.splice(0,M2.methods.length,...keep.filter(m=>m.example&&m2Cases.has(m.example)));try{return prevScreen()}finally{M2.methods.splice(0,M2.methods.length,...keep)}}
  if(active===3&&view==='m2method'){const m=m2Methods.get(m2Method);if(m&&!m.example)return `<span class="tag">MODULE III · METHOD</span><h1>${esc(m.title)}</h1><p><strong>Recognize the question.</strong> ${rich(m.trigger)}</p><div class="teaching">${m2Paragraphs(m.paragraphs)}</div><button class="primary" data-module="${m.module}">Open the unit</button>`}
  return prevScreen()};
 m2Views.add('m2m3core');
 // Unit collections carry the unit's emphasis under the title.
 // Each unit has two views: the final-exam focus (default) and every original lecture slide for the unit.
 const VKEY='bme423-m3-cards';let cardsView=localStorage.getItem(VKEY)||'focus';
 const prevCollection0=m2Collection;m2Collection=function(){const m=active===3&&M2.modules.find(x=>x.id===Number(selectedModule));if(!m||!m.slides.some(s=>s.lecture))return prevCollection0();
  const all=m.slides,focus=all.filter(s=>!s.lecture),lect=all.filter(s=>s.lecture),both=(m.combinedOrder||[]).map(p=>all.find(s=>s.page===p)).filter(Boolean);m.slides=cardsView==='all'?lect:cardsView==='both'?both:focus;
  try{let n=0;return prevCollection0().replace(/(<details class="lesson[^"]*"[^>]*><summary>)\d+\./g,(m,a)=>a+(++n)+'.').replace(/(<div class="row">)/,`<div class="m3-cardsview" role="group" aria-label="Which cards to show"><button data-m3-cards="focus" class="${cardsView==='focus'?'primary':''}" aria-pressed="${cardsView==='focus'}">Final exam focus · ${focus.length} cards</button><button data-m3-cards="both" class="${cardsView==='both'?'primary':''}" aria-pressed="${cardsView==='both'}">Focus and lecture slides together · ${both.length} cards</button><button data-m3-cards="all" class="${cardsView==='all'?'primary':''}" aria-pressed="${cardsView==='all'}">Every lecture slide for this unit · ${lect.length} cards</button></div>$1`)}finally{m.slides=all}};
 document.addEventListener('click',e=>{const b=e.target.closest('[data-m3-cards]');if(!b)return;cardsView=b.dataset.m3Cards;localStorage.setItem(VKEY,cardsView);render()});
 const prevCollection=m2Collection;m2Collection=function(){const html=prevCollection();if(active!==3)return html;const i=unitOf(selectedModule);if(i<0)return html;const u=U[i];
  return html.replace(/<h1>[^<]*<\/h1>/,`<h1>Unit ${i+1} · ${esc(u.title)}</h1><p class="m3-chance">${chance(u)} · ${u.key==='select'?'every final':'Session '+u.sessions.join(' and ')}</p><nav class="row m3-unitnav" aria-label="Units">${i>0?`<button data-module="${U[i-1].id}">‹ Unit ${i}. ${esc(U[i-1].title)}</button>`:''}${i<U.length-1?`<button class="primary" data-module="${U[i+1].id}">Unit ${i+2}. ${esc(U[i+1].title)} ›</button>`:''}</nav>`)};
 // Checkpoint label and R output for every Module III case.
 const prevCase=m2CaseHTML;m2CaseHTML=function(c,worked=false,subset=null){let html=prevCase(c,worked,subset);if(active!==3||!c)return html;
  if(c.rOutput&&!subset&&!html.includes('class="m2n-r"'))html=html.replace('<div class="m2-answer">',`<pre class="m2n-r">${esc(Array.isArray(c.rOutput)?c.rOutput.join('\n'):String(c.rOutput))}</pre><div class="m2-answer">`);
  if(c.answerName&&c.answerName!=='Lower endpoint')html=html.replace('Lower endpoint · numerical checkpoint',esc(c.answerName)+' · numerical checkpoint').replace('Check the lower bound. Use the displayed estimate minus margin.','Not yet. Check '+esc(c.answerName.charAt(0).toLowerCase()+c.answerName.slice(1))+' again, or show the next step.');
  return html};

 // Words on Module II pages that name Module II or a session number become Module III and unit numbers.
 function relabel(root){if(!root)return;const w=document.createTreeWalker(root,NodeFilter.SHOW_TEXT);const fix=s=>s.replace(/MODULE II(?!I) · Second half/g,'MODULE III · Final exam').replace(/Current lectures:/g,'Units in lecture order:').replace(/Later sessions appear in the syllabus outline and join this workspace when supplied\./g,'Sessions 17 to 26 only.').replace(/MODULE II(?!I)/g,'MODULE III').replace(/Module II(?!I)/g,'Module III').replace(/Sessions? (3(?:0[1-9]|1[0-3]))\b/g,(m,id)=>'Unit '+(unitOf(id)+1)).replace(/SESSION (3(?:0[1-9]|1[0-3]))\b/g,(m,id)=>'UNIT '+(unitOf(id)+1));let n;while((n=w.nextNode())){const v=fix(n.nodeValue);if(v!==n.nodeValue)n.nodeValue=v}
  root.querySelectorAll('img[alt]').forEach(img=>{img.alt=img.alt.replace(/Session (3\d\d)/g,'Final review page for unit').replace(/PDF page \d+/,'')})}
 const prevRender=render;render=function(){if(active===3&&!inModuleII()&&view!=='viewer')swap(2);prevRender.apply(this,arguments);if(active===3&&inModuleII()){document.body.classList.add('module-iii');relabel(document.getElementById('content'));relabel(document.getElementById('courseHeading'));const h=document.getElementById('courseHeading');if(h)h.textContent='BME423 / MODULE III'}else document.body.classList.remove('module-iii')};

 const css=document.createElement('style');css.textContent='.m3-dots{color:#b45309;letter-spacing:1px}.m3-chance{font-size:1.05rem;font-weight:600}.m3-cardsview{display:flex;flex-wrap:wrap;gap:.5rem;margin:.6rem 0}.m2-mode{padding:.6rem .8rem;border-radius:10px;border-left:5px solid}.m2-mode.worked{border-color:#15803d;background:#15803d14}.m2-mode.practice{border-color:#b45309;background:#b4530914}.m3-unitnav{justify-content:space-between;margin:.4rem 0 1rem}#moduleNav [data-module] small{opacity:.85}';document.head.appendChild(css);
 if(localStorage.getItem(KEY)==='3'&&inModuleII()){swap(3);render()}
})();
