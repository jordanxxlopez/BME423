'use strict';
// MODULE III · Final exam. A workspace of its own: units in lecture order (Sessions 17 to 26, then the
// select-the-test question), each weighted by its emphasis for the final, with exam-style versions of the
// supplemental questions, the supplemental questions themselves, course-style and neuroscience problems,
// a weighted quiz, and full practice finals. Everything opens inside Module III, with Back and Next.
(function(){
 if(typeof BME_M3==='undefined')return;
 window.BME_M3_READY=true;
 const D=BME_M3,F=typeof BME_M2_FINAL!=='undefined'?BME_M2_FINAL:null,KEY='bme423-m3-v1';
 const S=Object.assign({unit:0,caseId:null,worked:false,from:'unit',paper:null,picks:{},end:0,done:false,quiz:null,selAt:0,selPicks:{},seen:{}},JSON.parse(localStorage.getItem(KEY)||'{}'));
 const save=()=>localStorage.setItem(KEY,JSON.stringify(S));
 D.cases.forEach(c=>{if(!m2Cases.has(c.id)){M2.cases.push(c);m2Cases.set(c.id,c)}});
 const ids=new Set(D.cases.map(c=>c.id));
 const qById=new Map();[...M2.questions,...(typeof BME_MODULE_II_NEURO!=='undefined'?BME_MODULE_II_NEURO.questions:[])].forEach(q=>qById.set(q.id,q));
 const U=D.units,dots=w=>'●'.repeat(w)+'○'.repeat(3-w),wl=w=>D.weights[String(w)];
 const caseTitle=id=>{const c=m2Cases.get(id);return c?c.title:id};
 const EL=F?(F.examList||17):17,item=id=>F&&F.items.find(x=>x.id===id),okFor=(it,v)=>Number(v)===it.answer||it.also.includes(Number(v));
 const optList=sel=>F?`<option value="">Choose a test number…</option><optgroup label="The exam's list (1 to ${EL})">${F.options.slice(0,EL).map((o,i)=>`<option value="${i+1}" ${String(sel)===String(i+1)?'selected':''}>${i+1}) ${esc(o)}</option>`).join('')}</optgroup><optgroup label="Also fair game">${F.options.slice(EL).map((o,i)=>`<option value="${i+1+EL}" ${String(sel)===String(i+1+EL)?'selected':''}>${i+1+EL}) ${esc(o)}</option>`).join('')}</optgroup>`:'';
 const ans=it=>`${it.answer}) ${esc(F.options[it.answer-1])}`;

 // Navigation: the workspace list and the units in order.
 const M3_NAV=[['m3home','Start · final exam plan'],['m3exams','Practice finals · 90 minutes'],['m3quiz','Weighted quiz · all units'],['m3all','All exam-style questions']];
 const isM3=()=>String(view).startsWith('m3');
 const prevNav=nav;nav=function(){prevNav();if(!isM3())return;
  $('#workNav').innerHTML=`<div class="nav-label">MODULE III · Final exam workspace</div>${M3_NAV.map(([k,t])=>`<button data-view="${k}" class="${view===k?'active':''}">${t}</button>`).join('')}`;
  $('#moduleNav').innerHTML=`<div class="nav-label">MODULE III · Units in lecture order</div>${U.map((u,i)=>`<button data-m3-unit="${i}" class="${view==='m3unit'&&S.unit===i?'active':''}">${i+1}. ${esc(u.title)} <span class="m3-dots" title="${wl(u.weight)}">${dots(u.weight)}</span></button>`).join('')}`};

 // Shared pieces.
 const caseRow=id=>`<li><span class="m2n-title">${esc(caseTitle(id))}</span><span class="m2n-actions"><button data-m3-case="${id}">Try it first</button><button data-m3-case="${id}" data-m3-worked="1">Worked solution</button></span></li>`;
 const caseList=(title,list,note='')=>list.length?`<details class="card m3-block" open><summary><strong>${title}</strong> · ${list.length}</summary>${note?`<p class="small muted">${note}</p>`:''}<ul class="m2n-list">${list.map(caseRow).join('')}</ul></details>`:'';
 const unitNav=i=>`<div class="row m3-unitnav">${i>0?`<button data-m3-unit="${i-1}">‹ ${i}. ${esc(U[i-1].title)}</button>`:''}${i<U.length-1?`<button class="primary" data-m3-unit="${i+1}">${i+2}. ${esc(U[i+1].title)} ›</button>`:`<button class="primary" data-view="m3exams">Practice finals ›</button>`}</div>`;
 function methodBlock(id){const m=m2Methods.get(id);if(!m)return '';return `<details class="lesson"><summary>${esc(m.title)}</summary><div class="teaching"><p><strong>Recognize the question.</strong> ${esc(m.trigger)}</p>${m2Paragraphs(m.paragraphs)}</div>${(m.formula||[]).map(displayMath).join('')}${m.symbols?`<p class="symbol-key">${rich(m.symbols)}</p>`:''}<div class="shortcut"><strong>Shorter method</strong><p>${rich(m.shortcut)}</p></div>${m.example?`<p><button data-m3-case="${m.example}" data-m3-worked="1">Worked example from the lecture</button></p>`:''}</details>`}
 function deckBlock(pages){const S27=M2.modules.find(m=>m.id===27);if(!pages.length)return '';return `<details class="card m3-block"><summary><strong>Final review pages for this unit</strong> · ${pages.length}</summary>${pages.map(p=>{const s=S27&&S27.slides.find(x=>x.page===p);return `<details class="lesson"><summary>Page ${p}${s?' · '+esc(s.title):''}</summary><div class="pair"><div class="teaching">${s?m2Paragraphs(s.paragraphs)+(s.equations||[]).map(displayMath).join(''):''}</div><div class="slide-wrap"><img class="sourcepic" loading="lazy" data-zoom src="assets/session27/${p}.webp" alt="Final review page ${p}"></div></div></details>`}).join('')}</details>`}

 function home(){return `<div class="hero"><span class="tag">MODULE III · FINAL EXAM</span><h1>Everything for the final,<br>in lecture order.</h1><p>${F?esc(F.exam.when)+' · '+esc(F.exam.where)+' · '+esc(F.exam.length)+', '+esc(F.exam.questions)+'.':''} Sessions 17 to 26 only. Each unit below covers one part of the course, in the order it was taught, and gets more or fewer questions by how much weight it carries on the final.</p><div class="row"><button class="primary" data-m3-unit="0">Start with unit 1 · ${esc(U[0].title)}</button><button data-view="m3exams">Practice finals</button><button data-m3-unit="${U.length-1}">Select the test</button></div></div>
  <div class="card"><h2>How the weighting works</h2><p><span class="m3-dots">●●●</span> Heavy: asked in the supplemental final questions or Homework 4, or given the most time in the final review. Most questions here.</p><p><span class="m3-dots">●●○</span> Medium: reviewed and practiced, fewer questions.</p><p><span class="m3-dots">●○○</span> Light: fundamental, but no calculations expected. A few questions.</p></div>
  <div class="card"><h2>Units in order</h2><ol class="m3-units">${U.map((u,i)=>`<li><button data-m3-unit="${i}"><span class="m3-dots">${dots(u.weight)}</span> ${esc(u.title)}</button> <span class="small muted">${u.select?'Every final':'Session '+u.sessions.join(' and ')} · ${wl(u.weight)} · ${u.examStyle.length+u.supplemental.length+u.practice.length+u.neuro.length} problems${u.quiz.length?' · '+u.quiz.length+' quiz questions':''}</span></li>`).join('')}</ol></div>
  ${F?`<div class="card"><h2>Exam rules for every written answer</h2><ol>${F.exam.rules.map(r=>`<li>${esc(r)}</li>`).join('')}</ol></div><div class="card"><h2>Bring</h2><ul>${F.exam.bring.map(r=>`<li>${esc(r)}</li>`).join('')}</ul></div>`:''}`}

 function unit(){const i=Math.min(S.unit,U.length-1),u=U[i];
  const head=`<span class="tag">MODULE III · UNIT ${i+1} OF ${U.length} · ${u.select?'EVERY FINAL':'SESSION '+u.sessions.join(' AND ')}</span><h1>${esc(u.title)}</h1><p><span class="m3-dots">${dots(u.weight)}</span> <strong>${wl(u.weight)}</strong></p>${unitNav(i)}<div class="card"><h2>What the final asks</h2><ul>${u.asks.map(a=>`<li>${esc(a)}</li>`).join('')}</ul></div>`;
  if(u.select)return head+selectDrill()+deckBlock(u.pages)+unitNav(i);
  return head+`<details class="card m3-block" ${u.weight>1?'open':''}><summary><strong>Methods to know</strong> · ${u.methods.length}</summary>${u.methods.map(methodBlock).join('')}</details>`+deckBlock(u.pages)
   +caseList('Supplemental final questions',u.supplemental,'The questions posted as practice for the final, with complete solutions.')
   +caseList('Exam-style versions',u.examStyle,'New versions written the same way as the supplemental questions, with new data. Every cutoff comes from the printed class tables.')
   +caseList('Course-style problems',u.practice)+caseList('Neuroscience problems',u.neuro)+caseList('Lecture examples',u.lecture)
   +(u.quiz.length?`<div class="card"><h2>Quiz for this unit</h2><button class="primary" data-m3-quiz="${i}">${u.quiz.length} questions, one at a time</button></div>`:'')+unitNav(i)}

 function selectDrill(){if(!F)return '';const order=F.items.map(x=>x.id);const it=item(order[S.selAt%order.length]),pick=S.selPicks[it.id];const right=order.filter(id=>S.selPicks[id]&&okFor(item(id),S.selPicks[id])).length;
  return `<div class="card"><span class="tag">SCENARIO ${S.selAt+1} OF ${order.length} · ${right} right</span><p class="mf-scn">${esc(it.text)}</p><label>Test number <select data-m3-pick="${it.id}">${optList(pick)}</select></label>${pick?`<div class="feedback ${okFor(it,pick)?'':'wrong'}" role="status"><p><strong>${okFor(it,pick)?'✓ Correct':'Not this one'}.</strong> Answer: ${ans(it)}</p><p>${esc(it.why)}</p><p class="muted">Data: ${esc(it.scale)} · Design: ${esc(it.design)}</p></div>`:''}<div class="row"><button data-m3-sel="-1" ${S.selAt?'':'disabled'}>‹ Previous</button><button class="primary" data-m3-sel="1" ${S.selAt<order.length-1?'':'disabled'}>Next scenario ›</button></div></div>`}

 function caseScreen(){const c=m2Cases.get(S.caseId);if(!c)return home();const back=S.from==='paper'?`<button data-view="m3exams">← Back to ${esc((D.papers.find(p=>p.id===S.paper)||{}).title||'the practice final')}</button>`:S.from==='all'?`<button data-view="m3all">← Back to all exam-style questions</button>`:`<button data-m3-unit="${S.unit}">← Back to unit ${S.unit+1} · ${esc(U[S.unit].title)}</button>`;
  const list=S.from==='unit'?(()=>{const u=U[S.unit];return [...u.supplemental,...u.examStyle,...u.practice,...u.neuro,...u.lecture]})():S.from==='all'?D.cases.map(x=>x.id):[];const at=list.indexOf(c.id);
  const nextBtn=at>=0&&at<list.length-1?`<button class="primary" data-m3-case="${list[at+1]}">Next problem ›</button>`:'';const prevBtn=at>0?`<button data-m3-case="${list[at-1]}">‹ Previous problem</button>`:'';
  return `<div class="row">${back}${prevBtn}${nextBtn}</div><span class="tag">MODULE III · ${S.worked?'WORKED SOLUTION':'TRY IT FIRST'}</span><h1>${esc(c.title)}</h1><div class="row"><button data-m3-case="${c.id}" ${S.worked?'':'data-m3-worked="1"'}>${S.worked?'Hide the solution and try it':'Show the whole worked solution'}</button></div>${m2CaseHTML(c,S.worked)}<div class="row">${back}${prevBtn}${nextBtn}</div>`}

 function exams(){if(!S.paper)return `<h1>Practice finals</h1><p>Each practice final is set up like the real one: a select-the-test question with 13 scenarios, then written problems in lecture order, weighted toward the heavy units. The timer runs 90 minutes. Use only the printed tables, a calculator and two note sheets.</p>${D.papers.map(p=>`<div class="card"><h2>${esc(p.title)}</h2><p>${p.select.length} select-the-test scenarios, then ${p.cases.length} problems: ${p.cases.map(id=>esc(caseTitle(id).replace(/^Exam-style · /,''))).join(' · ')}</p><button class="primary" data-m3-paper="${p.id}">Start the 90 minutes</button></div>`).join('')}`;
  const P=D.papers.find(p=>p.id===S.paper),left=Math.max(0,S.end-Date.now()),done=S.done||left===0,score=P.select.filter(id=>okFor(item(id),S.picks[id])).length;
  return `<div class="card mf-timerbar"><strong>${esc(P.title)}</strong> · <span id="m3Clock">${fmt(left)}</span> left <button data-m3-finish>${done?'Graded':'Finish and grade'}</button> <button data-m3-leave>Leave</button></div>
  <div class="card"><h2>Question 1 · Select the test (${P.select.length} parts)</h2><ol type="a">${P.select.map(id=>{const it=item(id),v=S.picks[id];return `<li><p>${esc(it.text)}</p><select data-m3-ppick="${id}" ${done?'disabled':''}>${optList(v)}</select>${done?`<p class="feedback ${okFor(it,v)?'':'wrong'}">${okFor(it,v)?'✓':'✗'} ${ans(it)}. ${esc(it.why)}</p>`:''}</li>`}).join('')}</ol>${done?`<p><strong>${score} of ${P.select.length} right.</strong></p>`:''}</div>
  ${P.cases.map((id,i)=>{const c=m2Cases.get(id);return c?`<div class="card"><h2>Question ${i+2}</h2>${m2CasePrompt(c)}<div class="row"><button data-m3-case="${id}" data-m3-from="paper">Work it with checkpoints</button>${done?`<button data-m3-case="${id}" data-m3-worked="1" data-m3-from="paper">Worked solution</button>`:''}</div></div>`:''}).join('')}`}
 const fmt=ms=>{const s=Math.ceil(ms/1000);return `${Math.floor(s/60)}:${String(s%60).padStart(2,'0')}`};
 setInterval(()=>{const el=document.getElementById('m3Clock');if(el&&S.paper){const l=Math.max(0,S.end-Date.now());el.textContent=fmt(l);if(!l&&!S.done){S.done=true;save();render()}}},1000);

 function all(){return `<h1>All exam-style questions</h1><p>The supplemental final questions and their new versions, grouped by unit in lecture order.</p>${U.filter(u=>u.supplemental.length||u.examStyle.length).map(u=>caseList(`${U.indexOf(u)+1}. ${esc(u.title)}`,[...u.supplemental,...u.examStyle])).join('')}`}

 function quizStart(list,title){S.quiz={title,list:shuffle(list.slice()),at:0,picked:{}};save();go('m3quizrun')}
 function weightedQuiz(){const out=[];U.forEach(u=>out.push(...u.quiz));return out}
 function quizRun(){const Q=S.quiz;if(!Q)return home();const q=qById.get(Q.list[Q.at]);if(!q){return `<p>Question missing.</p>`}const p=Q.picked[q.id],right=Q.list.filter(id=>{const x=qById.get(id);return x&&Q.picked[id]===x.correct}).length;
  return `<span class="tag">MODULE III · QUIZ · ${esc(Q.title)}</span><h1>Question ${Q.at+1} of ${Q.list.length}</h1><p class="small muted">${right} right so far</p><div class="card"><p>${rich(q.stem)}</p>${(q.equations||[]).map(displayMath).join('')}<div class="m3-opts">${q.options.map((o,i)=>`<button data-m3-opt="${i}" class="${p===undefined?'':i===q.correct?'right':i===p?'wrong':''}" ${p===undefined?'':'disabled'}>${String.fromCharCode(65+i)}. ${rich(o)}</button>`).join('')}</div>${p!==undefined?`<div class="feedback ${p===q.correct?'':'wrong'}"><p><strong>${p===q.correct?'✓ Correct':'Not quite'}.</strong> ${rich(q.why||'')}</p></div>`:''}</div><div class="row"><button data-m3-qmove="-1" ${Q.at?'':'disabled'}>‹ Previous</button><button class="primary" data-m3-qmove="1" ${Q.at<Q.list.length-1?'':'disabled'}>Next ›</button><button data-view="m3home">Leave the quiz</button></div>`}
 function quizMenu(){return `<h1>Weighted quiz</h1><p>Questions from every unit, with more from the heavy units.</p><div class="card"><button class="primary" data-m3-wquiz>Start · ${weightedQuiz().length} questions</button></div>${U.filter(u=>u.quiz.length).map(u=>`<div class="card"><h3>${U.indexOf(u)+1}. ${esc(u.title)} <span class="m3-dots">${dots(u.weight)}</span></h3><button data-m3-quiz="${U.indexOf(u)}">${u.quiz.length} questions</button></div>`).join('')}`}

 function screen(){switch(view){case'm3unit':return unit();case'm3case':return caseScreen();case'm3exams':return exams();case'm3all':return all();case'm3quiz':return quizMenu();case'm3quizrun':return quizRun();default:return home()}}
 const prevRender=render;render=function(){prevRender.apply(this,arguments);if(!isM3())return;
  $('#content').innerHTML=screen();typesetContent();document.body.classList.remove('module-ii');document.body.classList.add('module-iii');
  const h=document.getElementById('courseHeading');if(h)h.textContent='BME423 / MODULE III';document.querySelector('.topbar .question-version')?.classList.add('hidden')};
 const prevCase=m2CaseHTML;m2CaseHTML=function(c,worked=false,subset=null){const html=prevCase(c,worked,subset);if(!ids.has(c.id)||!c.answerName)return html;return html.replace('Lower endpoint · numerical checkpoint',esc(c.answerName)+' · numerical checkpoint').replace('Check the lower bound. Use the displayed estimate minus margin.','Not yet. Check '+esc(c.answerName.charAt(0).toLowerCase()+c.answerName.slice(1))+' again, or show the next step.')};

 document.addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;const d=b.dataset;
  if(d.m3Unit!==undefined){S.unit=Number(d.m3Unit);save();go('m3unit')}
  if(d.m3Case){S.caseId=d.m3Case;S.worked=!!d.m3Worked;S.from=d.m3From||(view==='m3all'?'all':view==='m3case'?S.from:'unit');save();go('m3case')}
  if(d.m3Sel){S.selAt=Math.max(0,S.selAt+Number(d.m3Sel));save();render()}
  if(d.m3Paper){S.paper=d.m3Paper;S.picks={};S.done=false;S.end=Date.now()+90*60*1000;save();render();window.scrollTo(0,0)}
  if(d.m3Finish!==undefined){S.done=true;save();render()}if(d.m3Leave!==undefined){S.paper=null;save();render()}
  if(d.m3Quiz!==undefined){const u=U[Number(d.m3Quiz)];quizStart(u.quiz,u.title)}if(d.m3Wquiz!==undefined)quizStart(weightedQuiz(),'All units, weighted');
  if(d.m3Opt!==undefined&&S.quiz){S.quiz.picked[S.quiz.list[S.quiz.at]]=Number(d.m3Opt);save();render()}
  if(d.m3Qmove&&S.quiz){S.quiz.at=Math.max(0,Math.min(S.quiz.list.length-1,S.quiz.at+Number(d.m3Qmove)));save();render()}});
 document.addEventListener('change',e=>{const t=e.target;if(t.dataset.m3Pick){S.selPicks[t.dataset.m3Pick]=t.value;save();render()}if(t.dataset.m3Ppick){S.picks[t.dataset.m3Ppick]=t.value;save()}});
 const css=document.createElement('style');css.textContent='.m3-dots{color:#c2410c;letter-spacing:1px;font-size:.85em}.m3-units li{margin:.35rem 0}.m3-units button{text-align:left}.m3-unitnav{justify-content:space-between;margin:1rem 0}.m3-block>summary{cursor:pointer;padding:.2rem 0}.m3-opts{display:grid;gap:.5rem;margin:.8rem 0}.m3-opts button{text-align:left}.m3-opts button.right{border-color:#15803d;background:#dcfce7}.m3-opts button.wrong{border-color:#b91c1c;background:#fee2e2}';document.head.appendChild(css);
 const want=new URLSearchParams(location.search).get('view');if(want&&want.startsWith('m3')){view=want;render()}
})();
