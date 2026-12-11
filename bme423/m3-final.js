'use strict';
// MODULE III · Final exam. Units in lecture order (Sessions 17 to 26, then the select-the-test question).
// Every page shows its material directly. Lists of problems, quiz questions and review pages are shown one
// at a time with a dropdown and Previous/Next, and one switch hides or shows all answers.
(function(){
 if(typeof BME_M3==='undefined')return;
 window.BME_M3_READY=true;
 const D=BME_M3,F=typeof BME_M2_FINAL!=='undefined'?BME_M2_FINAL:null,KEY='bme423-m3-v2';
 const S=Object.assign({unit:0,hide:false,at:{},quiz:{},paper:0,timerEnd:0,selPicks:{},paperPicks:{}},JSON.parse(localStorage.getItem(KEY)||'{}'));
 const save=()=>localStorage.setItem(KEY,JSON.stringify(S));
 D.cases.forEach(c=>{if(!m2Cases.has(c.id)){M2.cases.push(c);m2Cases.set(c.id,c)}});
 const ids=new Set(D.cases.map(c=>c.id));
 const qById=new Map();[...M2.questions,...(typeof BME_MODULE_II_NEURO!=='undefined'?BME_MODULE_II_NEURO.questions:[])].forEach(q=>qById.set(q.id,q));
 const U=D.units,isM3=()=>String(view).startsWith('m3');
 const pct=p=>Math.round(p*100)+'%';
 const LEVEL={'certain':'On every final','very likely':'Very likely on the final','likely':'Likely on the final','possible':'Possible on the final','less likely':'Less likely on the final'};
 const dots=w=>`<span class="m3-dots" aria-hidden="true">${'●'.repeat(w)}${'○'.repeat(3-w)}</span>`;
 const chance=u=>`${dots(u.weight)} <span class="m3-level">${LEVEL[u.level]||''}${u.select?'':' · about '+pct(u.p)}</span>`;
 const EL=F?(F.examList||17):17,item=id=>F&&F.items.find(x=>x.id===id),okFor=(it,v)=>Number(v)===it.answer||it.also.includes(Number(v));
 const optList=sel=>F?`<option value="">Choose a test number</option><optgroup label="The exam's list (1 to ${EL})">${F.options.slice(0,EL).map((o,i)=>`<option value="${i+1}" ${String(sel)===String(i+1)?'selected':''}>${i+1}) ${esc(o)}</option>`).join('')}</optgroup><optgroup label="Also fair game">${F.options.slice(EL).map((o,i)=>`<option value="${i+1+EL}" ${String(sel)===String(i+1+EL)?'selected':''}>${i+1+EL}) ${esc(o)}</option>`).join('')}</optgroup>`:'';
 const ansText=it=>`${it.answer}) ${esc(F.options[it.answer-1])}`;
 const plainTitle=t=>String(t).replace(/^Exam-style · /,'').replace(/^Supplemental Question (\d+[ab]?) · /,'Supplemental $1 · ');

 // Sidebar: workspace pages, then the units in lecture order.
 const NAV=[['m3home','Start here · what the final will look like'],['m3core','If nothing else, learn this'],['m3exams','Practice finals'],['m3quiz','Quiz on everything']];
 const prevNav=nav;nav=function(){prevNav();if(!isM3())return;
  $('#workNav').innerHTML=`<div class="nav-label">MODULE III · Final exam</div>${NAV.map(([k,t])=>`<button data-view="${k}" class="${view===k?'active':''}" ${view===k?'aria-current="page"':''}>${t}</button>`).join('')}`;
  $('#moduleNav').innerHTML=`<div class="nav-label">MODULE III · Units in lecture order</div>${U.map((u,i)=>`<button data-m3-unit="${i}" class="${view==='m3unit'&&S.unit===i?'active':''}" ${view==='m3unit'&&S.unit===i?'aria-current="page"':''}><span class="m3-num">${i+1}.</span> ${esc(u.title)}<br><small>${dots(u.weight)} ${u.select?'Every final':'Session '+u.sessions.join(' and ')+' · '+pct(u.p)}</small></button>`).join('')}`};

 // A pager shows one item of a list with a dropdown and Previous/Next.
 function pager(key,list,label,render1){if(!list.length)return '';const i=Math.min(S.at[key]||0,list.length-1);
  return `<div class="m3-pager" role="region" aria-label="${esc(label)}"><div class="m3-pagebar"><button data-m3-move="${key}" data-d="-1" ${i?'':'disabled'} aria-label="Previous">‹ Previous</button><label class="m3-pick"><span class="sr-only">${esc(label)}</span><select data-m3-jump="${key}" aria-label="${esc(label)}">${list.map((x,j)=>`<option value="${j}" ${j===i?'selected':''}>${j+1} of ${list.length} · ${esc(x.label)}</option>`).join('')}</select></label><button class="primary" data-m3-move="${key}" data-d="1" ${i<list.length-1?'':'disabled'} aria-label="Next">Next ›</button></div><div class="m3-pagebody">${render1(list[i],i)}</div></div>`}
 const hideSwitch=()=>`<button class="m3-hide ${S.hide?'':'primary'}" data-m3-hide aria-pressed="${!S.hide}">${S.hide?'Answers hidden · show them':'Answers shown · hide them to test myself'}</button>`;
 const caseBody=id=>{const c=m2Cases.get(id);return c?m2CaseHTML(c,!S.hide):''};

 // Unit text blocks, always open.
 function textBlocks(t,u){if(!t)return `<p class="muted">The teaching text for this unit is being written.</p>`;
  return `<section id="m3-core" class="card m3-corebox" aria-labelledby="h-core"><h2 id="h-core">If nothing else, learn this</h2><ul>${t.core.map(s=>`<li>${rich(s)}</li>`).join('')}</ul></section>
  <section id="m3-recognize" class="card" aria-labelledby="h-rec"><h2 id="h-rec">How the final asks it</h2>${t.recognize.map(s=>`<p>${rich(s)}</p>`).join('')}</section>
  <section id="m3-learn" class="card" aria-labelledby="h-learn"><h2 id="h-learn">Learn it</h2>${t.ideas.map(b=>`<h3>${rich(b.heading)}</h3><ul>${b.points.map(s=>`<li>${rich(s)}</li>`).join('')}</ul>`).join('')}</section>
  <section id="m3-steps" class="card" aria-labelledby="h-steps"><h2 id="h-steps">${u.select?'The questions to ask, in order':'A full answer, step by step'}</h2><ol class="m3-steps">${t.steps.map(s=>`<li><strong>${rich(s.do)}</strong><br><span>${rich(s.why)}</span></li>`).join('')}</ol></section>
  ${t.formulas.length||t.table?`<section id="m3-formulas" class="card" aria-labelledby="h-f"><h2 id="h-f">Formulas${t.table?' and the table to use':''}</h2>${t.formulas.map(f=>`<div class="m3-formula">${displayMath(f.tex)}<p>${rich(f.meaning)}</p></div>`).join('')}${t.table?`<h3>Which table</h3><p>${rich(t.table.which)}</p><p>${rich(t.table.how)}</p>`:''}</section>`:''}
  <section id="m3-traps" class="card" aria-labelledby="h-traps"><h2 id="h-traps">Mistakes to avoid</h2><ul>${t.traps.map(s=>`<li>${rich(s)}</li>`).join('')}</ul></section>`}
 function recallBlock(t){return t?`<section id="m3-recall" class="card" aria-labelledby="h-recall"><h2 id="h-recall">Quick recall</h2>${t.recall.map(r=>`<div class="m3-recall"><p><strong>${rich(r.q)}</strong></p>${S.hide?'':`<p>${rich(r.a)}</p>`}</div>`).join('')}</section>`:''}
 function quizBody(key,list){return pager(key,list.map(id=>({id,label:(qById.get(id)?.stem||'').replace(/\\\(|\\\)/g,'').slice(0,70)})),'Quiz question',x=>{const q=qById.get(x.id);if(!q)return '';const p=(S.quiz[key]||{})[q.id];
  return `<p class="m3-stem">${rich(q.stem)}</p>${(q.equations||[]).map(displayMath).join('')}<div class="m3-opts" role="group" aria-label="Answer choices">${q.options.map((o,i)=>`<button data-m3-opt="${key}" data-q="${q.id}" data-i="${i}" class="${p===undefined?'':i===q.correct?'right':i===p?'wrong':''}" ${p===undefined?'':'disabled'}>${String.fromCharCode(65+i)}. ${rich(o)}${p!==undefined&&i===q.correct?' ✓':''}${p===i&&i!==q.correct?' ✗':''}</button>`).join('')}</div>${p!==undefined?`<div class="feedback ${p===q.correct?'':'wrong'}" role="status"><p><strong>${p===q.correct?'Correct.':'Not this one. The answer is '+String.fromCharCode(65+q.correct)+'.'}</strong> ${rich(q.why||'')}</p></div>`:''}`})}
 function deckBody(key,pages){const S27=M2.modules.find(m=>m.id===27);return pager(key,pages.map(p=>{const s=S27&&S27.slides.find(x=>x.page===p);return {p,s,label:'Page '+p+(s?' · '+s.title:'')}}),'Final review page',x=>`<div class="pair"><div class="teaching">${x.s?m2Paragraphs(x.s.paragraphs)+(x.s.equations||[]).map(displayMath).join(''):''}</div><div class="slide-wrap"><img class="sourcepic" loading="lazy" data-zoom src="assets/session27/${x.p}.webp" alt="Final review page ${x.p}${x.s?', '+esc(x.s.title):''}"></div></div>`)}

 function selectDrill(key){if(!F)return '';return pager(key,F.items.map(it=>({it,label:it.text.slice(0,70)})),'Select-the-test scenario',x=>{const it=x.it,pick=S.selPicks[it.id];
  return `<p class="m3-stem">${esc(it.text)}</p><label class="m3-pick-test">Test number <select data-m3-sel="${it.id}">${optList(pick)}</select></label>${pick||!S.hide?`<div class="feedback ${pick&&!okFor(it,pick)?'wrong':''}" role="status"><p><strong>${pick?(okFor(it,pick)?'Correct.':'Not this one.'):'Answer.'}</strong> ${ansText(it)}</p><p>${esc(it.why)}</p><p class="muted">Data · ${esc(it.scale)}. Design · ${esc(it.design)}.</p></div>`:''}`})}

 function unitBar(i){return `<nav class="m3-unitbar" aria-label="Units"><button data-m3-unit="${i-1}" ${i>0?'':'disabled'}>‹ Previous unit</button><label><span class="sr-only">Go to unit</span><select data-m3-goto aria-label="Go to unit">${U.map((u,j)=>`<option value="${j}" ${j===i?'selected':''}>${j+1}. ${esc(u.title)}</option>`).join('')}</select></label><button class="primary" data-m3-unit="${i+1}" ${i<U.length-1?'':'disabled'}>Next unit ›</button>${hideSwitch()}</nav>`}
 const jumps=list=>`<p class="m3-jumps">On this page · ${list.map(([id,t])=>`<a href="#${id}">${t}</a>`).join(' · ')}</p>`;

 function unit(){const i=Math.min(S.unit,U.length-1),u=U[i],t=u.text;
  const examples=[...u.supplemental,...u.lecture].map(id=>({id,label:plainTitle(caseTitle(id))}));
  const practice=[...u.examStyle,...u.practice,...u.neuro].map(id=>({id,label:plainTitle(caseTitle(id))}));
  const head=`${unitBar(i)}<span class="tag">UNIT ${i+1} OF ${U.length} · ${u.select?'EVERY FINAL':'SESSION '+u.sessions.join(' AND ')}</span><h1 tabindex="-1">${esc(u.title)}</h1><p class="m3-chance">${chance(u)}</p>`;
  if(u.select)return head+jumps([['m3-core','Learn this'],['m3-steps','Questions to ask'],['m3-drill','Practice'],['m3-deck','Review pages']])+textBlocks(t,u)+`<section id="m3-drill" class="card" aria-labelledby="h-drill"><h2 id="h-drill">Practice · ${F?F.items.length:0} descriptions</h2>${selectDrill('sel')}</section>`+recallBlock(t)+`<section id="m3-deck" class="card" aria-labelledby="h-deck"><h2 id="h-deck">Final review pages</h2>${deckBody('deck-'+u.id,u.pages)}</section>`+unitBar(i);
  return head+jumps([['m3-core','Learn this'],['m3-example','Worked example'],['m3-practice','Practice'],['m3-quiz','Quiz'],['m3-deck','Review pages']])+textBlocks(t,u)
   +(examples.length?`<section id="m3-example" class="card" aria-labelledby="h-ex"><h2 id="h-ex">Worked example${examples.length>1?'s':''}</h2>${pager('ex-'+u.id,examples,'Worked example',x=>m2CaseHTML(m2Cases.get(x.id),true))}</section>`:'')
   +(practice.length?`<section id="m3-practice" class="card" aria-labelledby="h-pr"><h2 id="h-pr">Practice problems · ${practice.length}</h2><p class="small muted">The first ones are written like the final's questions. ${S.hide?'Answers are hidden. Each problem has a box for the final number and a button for the next step.':'Answers are shown under each problem.'}</p>${pager('pr-'+u.id,practice,'Practice problem',x=>caseBody(x.id))}</section>`:'')
   +recallBlock(t)
   +(u.quiz.length?`<section id="m3-quiz" class="card" aria-labelledby="h-qz"><h2 id="h-qz">Quiz · ${u.quiz.length} questions</h2>${quizBody('qz-'+u.id,u.quiz)}</section>`:'')
   +(u.pages.length?`<section id="m3-deck" class="card" aria-labelledby="h-deck"><h2 id="h-deck">Final review pages</h2>${deckBody('deck-'+u.id,u.pages)}</section>`:'')+unitBar(i)}
 const caseTitle=id=>{const c=m2Cases.get(id);return c?c.title:id};

 function home(){const written=U.filter(u=>!u.select);
  return `<div class="hero"><span class="tag">MODULE III · FINAL EXAM</span><h1 tabindex="-1">Everything for the final, in lecture order.</h1><p>${F?esc(F.exam.when)+' in '+esc(F.exam.where)+'. '+esc(F.exam.length)+', '+esc(F.exam.questions)+'.':''} The final covers Sessions 17 to 26. It always has one select-the-test question, and the rest are written problems like the supplemental questions.</p><div class="row"><button class="primary" data-view="m3core">If nothing else, learn this</button><button data-m3-unit="0">Start unit 1 · ${esc(U[0].title)}</button><button data-view="m3exams">Practice finals</button></div></div>
  <section class="card" aria-labelledby="h-pred"><h2 id="h-pred">What the final will most likely ask</h2><p>Each percentage is the predicted chance that a unit shows up as a written problem. The prediction combines four kinds of evidence. The supplemental final questions count most, then the points in Homework 3 and 4, then the time spent in the final review and the number of review pages. Machine learning is low because the final has no machine-learning calculations.</p>
  <div class="m2-table"><table><caption class="sr-only">Predicted chance each unit is a written problem</caption><thead><tr><th scope="col">Unit (lecture order)</th><th scope="col">Chance</th><th scope="col">Why</th></tr></thead><tbody><tr><th scope="row"><button class="linkish" data-m3-unit="${U.length-1}">Select the test</button></th><td>On every final</td><td>Announced as one question on every final</td></tr>${written.map(u=>{const e=u.evidence,why=[e.supplemental?'a supplemental question':'',e.homeworkPoints?e.homeworkPoints+' homework points':'',e.reviewLines?e.reviewLines+' review lines':''].filter(Boolean).join(', ')||'review pages only';return `<tr><th scope="row"><button class="linkish" data-m3-unit="${U.indexOf(u)}">${U.indexOf(u)+1}. ${esc(u.title)}</button></th><td>${dots(u.weight)} ${pct(u.p)} · ${esc(LEVEL[u.level]||'')}</td><td>${esc(why)}</td></tr>`}).join('')}</tbody></table></div></section>
  ${F?`<section class="card" aria-labelledby="h-rules"><h2 id="h-rules">How every written answer is graded</h2><ol>${F.exam.rules.map(r=>`<li>${esc(r)}</li>`).join('')}</ol></section><section class="card" aria-labelledby="h-bring"><h2 id="h-bring">Bring</h2><ul>${F.exam.bring.map(r=>`<li>${esc(r)}</li>`).join('')}</ul></section>`:''}`}

 function core(){return `<span class="tag">MODULE III · IF NOTHING ELSE</span><h1 tabindex="-1">If nothing else, learn this</h1><p>The must-know for every unit, in lecture order, on one page. Each unit's own page has the full teaching, examples and practice.</p><nav class="m3-unitbar" aria-label="Jump to unit"><label><span class="sr-only">Jump to unit</span><select data-m3-anchor aria-label="Jump to unit">${U.map((u,i)=>`<option value="core-${u.id}">${i+1}. ${esc(u.title)}</option>`).join('')}</select></label></nav>
  ${U.map((u,i)=>{const t=u.text;return `<section id="core-${u.id}" class="card m3-corebox" aria-labelledby="hc-${u.id}"><h2 id="hc-${u.id}">${i+1}. ${esc(u.title)}</h2><p class="m3-chance">${chance(u)}</p>${t?`<ul>${t.core.map(s=>`<li>${rich(s)}</li>`).join('')}</ul><h3>${u.select?'Questions to ask':'Full answer in order'}</h3><ol>${t.steps.map(s=>`<li>${rich(s.do)}</li>`).join('')}</ol>${t.formulas.length?`<h3>Formulas</h3>${t.formulas.map(f=>displayMath(f.tex)).join('')}`:''}${t.table?`<p><strong>Table.</strong> ${rich(t.table.which)}</p>`:''}`:''}<p><button data-m3-unit="${i}">Open unit ${i+1} for examples and practice</button></p></section>`}).join('')}`}

 function exams(){const P=D.papers[Math.min(S.paper,D.papers.length-1)],left=S.timerEnd?Math.max(0,S.timerEnd-Date.now()):0;const score=P.select.filter(id=>okFor(item(id),S.paperPicks[id])).length,answered=P.select.filter(id=>S.paperPicks[id]).length;
  return `<span class="tag">MODULE III · PRACTICE FINALS</span><h1 tabindex="-1">Practice finals</h1><p>Each practice final is set up like the real one. Question 1 is select the test, and the written problems follow in lecture order, chosen by the prediction model. The timer is optional and runs 90 minutes.</p>
  <nav class="m3-unitbar" aria-label="Practice finals"><button data-m3-paper="${S.paper-1}" ${S.paper>0?'':'disabled'}>‹ Previous final</button><label><span class="sr-only">Choose a practice final</span><select data-m3-papersel aria-label="Choose a practice final">${D.papers.map((p,i)=>`<option value="${i}" ${i===S.paper?'selected':''}>${esc(p.title)} · ${p.cases.length+1} questions</option>`).join('')}</select></label><button class="primary" data-m3-paper="${S.paper+1}" ${S.paper<D.papers.length-1?'':'disabled'}>Next final ›</button>${hideSwitch()}<button data-m3-timer>${S.timerEnd?'Timer '+fmt(left)+' · stop':'Start 90-minute timer'}</button></nav><p class="m3-timer" id="m3Clock" aria-live="off">${S.timerEnd?fmt(left)+' left':''}</p>
  <section class="card" aria-labelledby="h-q1"><h2 id="h-q1">Question 1 · Select the test (${P.select.length} parts)</h2><p class="small muted">${answered} answered · ${score} right</p><ol type="a">${P.select.map(id=>{const it=item(id),v=S.paperPicks[id];return `<li><p>${esc(it.text)}</p><label><span class="sr-only">Test number for part</span><select data-m3-ppick="${id}">${optList(v)}</select></label>${v||!S.hide?`<p class="feedback ${v&&!okFor(it,v)?'wrong':''}">${v?(okFor(it,v)?'Correct. ':'Not this one. '):''}${ansText(it)}. ${esc(it.why)}</p>`:''}</li>`}).join('')}</ol></section>
  ${P.cases.map((id,i)=>{const c=m2Cases.get(id);return c?`<section class="card" aria-labelledby="h-q${i+2}"><h2 id="h-q${i+2}">Question ${i+2} · ${esc(plainTitle(c.title).replace(/^[^·]*· /,''))}</h2>${m2CaseHTML(c,!S.hide)}</section>`:''}).join('')}`}
 const fmt=ms=>{const s=Math.ceil(ms/1000);return `${Math.floor(s/60)}:${String(s%60).padStart(2,'0')}`};
 setInterval(()=>{const el=document.getElementById('m3Clock');if(el&&S.timerEnd){const l=Math.max(0,S.timerEnd-Date.now());el.textContent=l?fmt(l)+' left':'Time is up'}},1000);

 function quizAll(){const list=[];U.forEach(u=>list.push(...u.quiz));return `<span class="tag">MODULE III · QUIZ</span><h1 tabindex="-1">Quiz on everything</h1><p>${list.length} questions in lecture order, with more from the units most likely to be on the final.</p><nav class="m3-unitbar" aria-label="Quiz controls">${hideSwitch()}<button data-m3-reset="qz-all">Clear my answers</button></nav>${quizBody('qz-all',list)}`}

 function screen(){switch(view){case'm3unit':return unit();case'm3core':return core();case'm3exams':return exams();case'm3quiz':return quizAll();default:return home()}}
 const prevRender=render;render=function(){prevRender.apply(this,arguments);if(!isM3())return;
  $('#content').innerHTML=screen();typesetContent();document.body.classList.remove('module-ii');document.body.classList.add('module-iii');
  const h=document.getElementById('courseHeading');if(h)h.textContent='BME423 / MODULE III';document.querySelector('.topbar .question-version')?.classList.add('hidden')};
 const prevCase=m2CaseHTML;m2CaseHTML=function(c,worked=false,subset=null){const html=prevCase(c,worked,subset);if(!ids.has(c.id)||!c.answerName)return html;return html.replace('Lower endpoint · numerical checkpoint',esc(c.answerName)+' · numerical checkpoint').replace('Check the lower bound. Use the displayed estimate minus margin.','Not yet. Check '+esc(c.answerName.charAt(0).toLowerCase()+c.answerName.slice(1))+' again, or show the next step.')};

 const keepPlace=fn=>{const y=window.scrollY;fn();render();window.scrollTo(0,y)};
 const focusTop=()=>{window.scrollTo(0,0);document.querySelector('#content h1')?.focus({preventScroll:true})};
 document.addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;const d=b.dataset;
  if(d.m3Unit!==undefined){const n=Number(d.m3Unit);if(n<0||n>=U.length)return;S.unit=n;save();go('m3unit');focusTop()}
  if(d.m3Move){const n=(S.at[d.m3Move]||0)+Number(d.d);keepPlace(()=>{S.at[d.m3Move]=Math.max(0,n);save()})}
  if(d.m3Hide!==undefined)keepPlace(()=>{S.hide=!S.hide;save()});
  if(d.m3Opt){keepPlace(()=>{(S.quiz[d.m3Opt]=S.quiz[d.m3Opt]||{})[d.q]=Number(d.i);save()})}
  if(d.m3Reset){keepPlace(()=>{S.quiz[d.m3Reset]={};S.at[d.m3Reset]=0;save()})}
  if(d.m3Paper!==undefined){const n=Number(d.m3Paper);if(n<0||n>=D.papers.length)return;S.paper=n;save();render();focusTop()}
  if(d.m3Timer!==undefined)keepPlace(()=>{S.timerEnd=S.timerEnd?0:Date.now()+90*60*1000;save()})});
 document.addEventListener('change',e=>{const t=e.target,d=t.dataset;
  if(d.m3Jump){keepPlace(()=>{S.at[d.m3Jump]=Number(t.value);save()})}
  if(d.m3Goto!==undefined){S.unit=Number(t.value);save();go('m3unit');focusTop()}
  if(d.m3Papersel!==undefined){S.paper=Number(t.value);save();render();focusTop()}
  if(d.m3Anchor!==undefined){const el=document.getElementById(t.value);el&&el.scrollIntoView({block:'start'})}
  if(d.m3Sel){keepPlace(()=>{S.selPicks[d.m3Sel]=t.value;save()})}
  if(d.m3Ppick){keepPlace(()=>{S.paperPicks[d.m3Ppick]=t.value;save()})}});
 const css=document.createElement('style');css.textContent=`.m3-dots{color:#b45309;letter-spacing:1px}.m3-level{font-weight:600}.m3-chance{font-size:1.05rem}.m3-num{font-weight:700}
 #moduleNav [data-m3-unit] small{opacity:.85}.m3-unitbar{display:flex;flex-wrap:wrap;gap:.5rem;align-items:center;margin:.6rem 0 1rem}.m3-unitbar label{flex:1 1 240px;min-width:0}.m3-unitbar select{width:100%}
 .m3-jumps{font-size:.95rem}.m3-jumps a{font-weight:600}.m3-corebox{border-left:6px solid #b45309}.m3-steps li{margin:.5rem 0}.m3-steps span{opacity:.9}.m3-formula{margin:.4rem 0 .9rem}
 .m3-pager{border:1px solid #0002;border-radius:12px;padding:.6rem}.m3-pagebar{display:flex;flex-wrap:wrap;gap:.5rem;align-items:center;position:sticky;top:0;z-index:5;background:var(--panel,#fff);padding:.4rem;border-radius:10px}.m3-pick{flex:1 1 220px;min-width:0}.m3-pick select{width:100%}
 .m3-stem{font-size:1.08rem;line-height:1.55}.m3-opts{display:grid;gap:.5rem;margin:.8rem 0}.m3-opts button{text-align:left}.m3-opts button.right{border:2px solid #15803d;background:#dcfce7;color:#14532d}.m3-opts button.wrong{border:2px solid #b91c1c;background:#fee2e2;color:#7f1d1d}
 .m3-recall{border-top:1px solid #0001;padding-top:.4rem}.m3-timer{font-weight:700}.linkish{background:none;border:none;padding:0;text-align:left;text-decoration:underline;cursor:pointer;font:inherit;color:inherit}
 .sr-only{position:absolute;width:1px;height:1px;padding:0;margin:-1px;overflow:hidden;clip:rect(0,0,0,0);white-space:nowrap;border:0}
 body.module-iii button:focus-visible,body.module-iii select:focus-visible,body.module-iii a:focus-visible{outline:3px solid #2563eb;outline-offset:2px}`;document.head.appendChild(css);
 const want=new URLSearchParams(location.search).get('view');if(want&&want.startsWith('m3')){view=want;render()}
})();
