'use strict';
// Final exam layer for MODULE II: exam facts, select-the-test trainer, supplemental final questions,
// the Session 27 review deck by section, and two 90-minute practice papers. Data: m2-final-data.js.
(function(){
 if(typeof BME_M2_FINAL==='undefined')return;
 const F=BME_M2_FINAL, KEY='bme423-final-v1';
 const S=Object.assign({tab:'start',order:null,at:0,picks:{},seen:{},paper:null,paperPicks:{},paperEnd:0,paperDone:false,deckSec:'I'},JSON.parse(localStorage.getItem(KEY)||'{}'));
 const save=()=>localStorage.setItem(KEY,JSON.stringify(S));
 const ids=new Set(F.supplemental.map(c=>c.id));
 F.supplemental.forEach(c=>{if(!m2Cases.has(c.id)){M2.cases.push(c);m2Cases.set(c.id,c)}});
 try{const s27=M2.syllabus.moduleII.sessions.find(s=>String(s.id)==='27');if(s27){s27.available=true;s27.title='Final exam review (see Final exam · start here)'}}catch(e){}
 const item=id=>F.items.find(x=>x.id===id);
 const EL=F.examList||F.options.length;const one=(o,i,sel)=>`<option value="${i+1}" ${String(sel)===String(i+1)?'selected':''}>${i+1}) ${esc(o)}</option>`;
 const optList=sel=>`<option value="">Choose a test number…</option><optgroup label="The exam's list (1 to ${EL})">${F.options.slice(0,EL).map((o,i)=>one(o,i,sel)).join('')}</optgroup>${F.options.length>EL?`<optgroup label="Also fair game (${EL+1} to ${F.options.length})">${F.options.slice(EL).map((o,i)=>one(o,i+EL,sel)).join('')}</optgroup>`:''}`;
 const okFor=(it,v)=>Number(v)===it.answer||it.also.includes(Number(v));
 const ansText=it=>`${it.answer}) ${esc(F.options[it.answer-1])}${it.also.length?` (also accepted: ${it.also.map(a=>a+') '+esc(F.options[a-1])).join(', ')})`:''}`;

 M2_NAV.splice(0,0,['m2final','Final exam · start here']);m2Views.add('m2final');
 const tabs=[['start','Exam facts and plan'],['select','Select the test'],['supp','Supplemental questions'],['deck','Session 27 review deck'],['paper','90-minute practice papers']];
 const tabBar=()=>`<div class="row mf-tabs">${tabs.map(([k,l])=>`<button data-mf-tab="${k}" class="${S.tab===k?'primary':''}">${l}</button>`).join('')}</div>`;

 function start(){const E=F.exam;return `<div class="card"><span class="tag">FINAL EXAM</span><h2>${esc(E.when)} · ${esc(E.where)}</h2><p>${esc(E.length)}, ${esc(E.questions)}. ${esc(E.covers)}</p><h3>Bring</h3><ul>${E.bring.map(x=>`<li>${esc(x)}</li>`).join('')}</ul><h3>Select-the-test question</h3><p>${esc(E.select)}</p><h3>R on the exam</h3><ul>${E.r.map(x=>`<li>${esc(x)}</li>`).join('')}</ul><h3>Where the questions come from</h3><ul>${E.review.map(x=>`<li>${esc(x)}</li>`).join('')}</ul></div>
 <div class="card"><h2>How each answer is graded</h2><ol>${E.rules.map(x=>`<li>${esc(x)}</li>`).join('')}</ol><p class="muted">${esc(E.rulesSource)}</p></div>
 <div class="card"><h2>Study order</h2><ol><li>Run the <button data-mf-tab="select">Select the test</button> drill until every scenario is right on the first try.</li><li>Work the <button data-mf-tab="supp">five supplemental questions</button> with the answer hidden, then compare each step.</li><li>Go through the <button data-mf-tab="deck">Session 27 review deck</button> one section at a time and open the matching session collection for any section that is unclear.</li><li>Sit one <button data-mf-tab="paper">90-minute practice paper</button> with the tables and two note sheets only.</li></ol></div>`}

 function select(){
  if(!S.order||S.order.length!==F.items.length){S.order=shuffle(F.items.map(x=>x.id));S.at=0;S.picks={};save()}
  const it=item(S.order[S.at]),pick=S.picks[it.id],right=Object.values(S.picks).length?F.items.filter(x=>S.picks[x.id]!==undefined&&okFor(x,S.picks[x.id])).length:0;
  return `<div class="card"><p>For each description, give the number of the test or approach from the list. Interval data are Normally distributed with equal variances unless noted.</p><ol class="muted">${F.asked.map(q=>`<li>${esc(q)}</li>`).join('')}</ol></div>
  <div class="card"><span class="tag">SCENARIO ${S.at+1} OF ${F.items.length} · ${right} right so far</span><p class="mf-scn">${esc(it.text)}</p>
  <label>Test number <select data-mf-pick="${it.id}">${optList(pick)}</select></label>
  ${pick!==undefined&&pick!==''?`<div class="feedback ${okFor(it,pick)?'':'wrong'}" role="status"><p><strong>${okFor(it,pick)?'✓ Correct':'Not this one'}.</strong> Answer: ${ansText(it)}</p><p>${esc(it.why)}</p><p class="muted">Data: ${esc(it.scale)} · Design: ${esc(it.design)} · ${esc(it.source)}</p></div>`:''}
  <div class="row"><button data-mf-move="-1" ${S.at?'':'disabled'}>Previous</button><button class="primary" data-mf-move="1" ${S.at<F.items.length-1?'':'disabled'}>Next scenario</button><button data-mf-reshuffle>Shuffle and restart</button></div></div>
  <details class="card"><summary>The full list of tests</summary><ol>${F.options.map((o,i)=>`<li>${esc(o)}${i>=EL?' (not on the printed exam list, also fair game)':''}</li>`).join('')}</ol></details>`}

 function supp(){return `<div class="card"><p>These are the supplemental final questions, each with the complete worked solution step by step. Each one opens with the answer hidden, so it can be tried first.</p><ul class="m2n-list">${F.supplemental.map(c=>`<li><span class="m2n-title">${esc(c.title)}</span><span class="m2n-actions"><button data-m2-practice="${c.id}">Try it first</button><button data-m2-case="${c.id}">Worked solution</button></span></li>`).join('')}</ul></div><div class="card"><h3>Notes on the printed solutions</h3><ul>${F.supplementalNotes.map(n=>`<li>${esc(n)}</li>`).join('')}</ul></div>`}

 function deck(){const D=F.deck,sec=D.sections.find(s=>s.id===S.deckSec)||D.sections[0];const pages=D.pages.filter(p=>p.section===sec.id);
  return `<div class="card"><p>The final review deck, grouped by its twelve sections. Each section links to the full session collection that teaches it. <a href="${D.pdf}" target="_blank" rel="noopener">Original PDF</a></p><div class="row">${D.sections.map(s=>`<button data-mf-sec="${s.id}" class="${s.id===sec.id?'primary':''}">${s.id}. ${esc(s.title)}</button>`).join('')}<button data-mf-sec="END" class="${S.deckSec==='END'?'primary':''}">Exam information and test chooser</button></div></div>
  <div class="card"><h2>${S.deckSec==='END'?'Exam information and test chooser':sec.id+'. '+esc(sec.title)}</h2>${S.deckSec==='END'?'':`<p>Taught in ${sec.sessions.map(n=>`<button data-module="${n}">Session ${n}</button>`).join(' ')}</p>`}
  <div class="mf-deck">${(S.deckSec==='END'?D.pages.filter(p=>p.section==='END'):pages).map(p=>`<figure><img data-zoom loading="lazy" src="assets/session27/${p.page}.webp" alt="Session 27 · page ${p.page}"><figcaption>Page ${p.page}</figcaption></figure>`).join('')}</div></div>`}

 function paper(){
  if(!S.paper)return `<div class="card"><p>Each paper follows the final exam: a select-the-test question with 13 scenarios and written problems from different sessions. The timer runs 90 minutes. Use only the printed tables, a calculator and two note sheets.</p>${F.papers.map(p=>`<div class="card"><h3>${esc(p.title)}</h3><p>${p.select.length} select-the-test scenarios and ${p.cases.length} written problems (${p.cases.map(id=>{const c=m2Cases.get(id);return c?'Session '+c.module:''}).join(', ')}).</p><button class="primary" data-mf-paper="${p.id}">Start the 90 minutes</button></div>`).join('')}</div>`;
  const P=F.papers.find(p=>p.id===S.paper),left=Math.max(0,S.paperEnd-Date.now()),done=S.paperDone||left===0;
  const score=P.select.filter(id=>okFor(item(id),S.paperPicks[id])).length;
  return `<div class="card mf-timerbar"><strong>${esc(P.title)}</strong> · <span id="mfClock">${fmt(left)}</span> left <button data-mf-finish>${done?'Graded':'Finish and grade'}</button> <button data-mf-quit>Leave the paper</button></div>
  <div class="card"><h2>Question 1 · Select the test (${P.select.length} parts)</h2><ol type="a">${P.select.map(id=>{const it=item(id),v=S.paperPicks[id];return `<li><p>${esc(it.text)}</p><select data-mf-ppick="${id}" ${done?'disabled':''}>${optList(v)}</select>${done?`<p class="feedback ${okFor(it,v)?'':'wrong'}">${okFor(it,v)?'✓':'✗'} ${ansText(it)}. ${esc(it.why)}</p>`:''}</li>`}).join('')}</ol>${done?`<p><strong>${score} of ${P.select.length} right.</strong></p>`:''}</div>
  ${P.cases.map((id,i)=>{const c=m2Cases.get(id);if(!c)return '';return `<div class="card"><h2>Question ${i+2} · ${esc(c.title)}</h2>${m2CasePrompt(c)}<div class="row"><button data-m2-practice="${id}">Work it with checkpoints</button>${done?`<button data-m2-case="${id}">Worked solution</button>`:''}</div></div>`}).join('')}`}
 const fmt=ms=>{const s=Math.ceil(ms/1000);return `${Math.floor(s/60)}:${String(s%60).padStart(2,'0')}`};
 setInterval(()=>{const el=document.getElementById('mfClock');if(el&&S.paper){const left=Math.max(0,S.paperEnd-Date.now());el.textContent=fmt(left);if(!left&&!S.paperDone){S.paperDone=true;save();render()}}},1000);

 function finalScreen(){const body={start,select,supp,deck,paper}[S.tab]||start;return `<h1>Final exam · Sessions 17 to 26</h1>${tabBar()}${body()}`}
 const TABLE_MAP=[['CI for means, t tests, regression slopes and correlation','t table','Row = degrees of freedom, column = combined two-tail probability (0.05 for 95%).'],
  ['CI for proportions, z tests, Mann-Whitney and Wilcoxon beyond their tables, log-rank test, survival CIs','t table, infinity row (page 2)','The infinity row is the Normal cutoff: 1.960 at 0.05, 2.576 at 0.01, 2.807 at 0.005.'],
  ['One-way and repeated measures ANOVA, multiple regression F','F table','Numerator df across the top, denominator df down the side; lightface 0.05, boldface 0.01.'],
  ["Chi-square contingency, McNemar's test","Chi-square table",'df = (r − 1)(c − 1), and df = 1 for McNemar.'],
  ['Kruskal-Wallis H','Chi-square table','df = k − 1 (number of groups minus 1).'],
  ['Friedman χ²_r, when k and n are in the table','Friedman table','Match k and n, read the statistic with its P. For k = 4 the right-hand P column is cut off in the class PDF, so use the copy in Session 25 (page 11).'],
  ['Friedman beyond the table, or with ties','Chi-square table','df = k − 1, with the tie-corrected statistic.'],
  ['Mann-Whitney T, n_B ≤ 8','Mann-Whitney T table','Match n_S and n_B, read the pair of critical values and their P.'],
  ['Wilcoxon W, n ≤ 8','Wilcoxon W table','Match n, read the critical value of |W| and its P.']];
 const tableCard=()=>`<div class="card"><span class="tag">FINAL EXAM</span><h2>Which printed table each test uses</h2>${m2Table({headers:['Test','Table','How to read it'],rows:TABLE_MAP})}</div>`+`<div class="card"><h2>Power of the t test (power curve)</h2><p>Power of a two-sided t test at α = 0.05 against φ = δ/σ for n = 5, 10, 20 and 40. Find φ on the horizontal axis, go up to the curve for the sample size, and read the power on the vertical axis.</p><img data-zoom src="sources/tables/extra/Power_of_t_test.png" alt="Power of the t test with α = 0.05 for n = 5, 10, 20 and 40" style="max-width:560px;width:100%"><div class="row"><a href="sources/tables/extra/Power_of_t_test.png" target="_blank" rel="noopener">Open original image</a></div></div>`;
 const prevScreen=m2Screen;m2Screen=function(){if(view==='m2final')return finalScreen();const h=prevScreen();if(view==='m2tables'){const at=h.indexOf('</p>');return at<0?h+tableCard():h.slice(0,at+4)+tableCard()+h.slice(at+4)}return h};
 const prevHome=m2Home;m2Home=function(){return prevHome().replace('<h2>Lecture collections</h2>',`<div class="card"><span class="tag">FINAL EXAM · ${esc(F.exam.when)}</span><h2>Final exam · start here</h2><p>Exam facts, a ${F.items.length}-scenario select-the-test drill, the five supplemental questions worked out, the Session 27 review deck by section, and two 90-minute practice papers.</p><button class="primary" data-view="m2final">Open the final exam page</button></div><h2>Lecture collections</h2>`)};
 const prevCase=m2CaseHTML;m2CaseHTML=function(c,worked=false,subset=null){const html=prevCase(c,worked,subset);if(!ids.has(c.id)||!c.answerName)return html;
  return html.replace('Lower endpoint · numerical checkpoint',esc(c.answerName)+' · numerical checkpoint').replace('Check the lower bound. Use the displayed estimate minus margin.','Not yet. Check '+esc(c.answerName.charAt(0).toLowerCase()+c.answerName.slice(1))+' again, or show the next step.')};

 document.addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;const d=b.dataset;
  if(d.mfTab){S.tab=d.mfTab;save();if(view!=='m2final')go('m2final');else render();window.scrollTo(0,0)}
  if(d.mfMove){S.at=Math.max(0,Math.min(F.items.length-1,S.at+Number(d.mfMove)));save();render()}
  if(d.mfReshuffle!==undefined){S.order=null;save();render()}
  if(d.mfSec){S.deckSec=d.mfSec;save();render()}
  if(d.mfPaper){S.paper=d.mfPaper;S.paperPicks={};S.paperDone=false;S.paperEnd=Date.now()+90*60*1000;save();render();window.scrollTo(0,0)}
  if(d.mfFinish!==undefined){S.paperDone=true;save();render()}
  if(d.mfQuit!==undefined){S.paper=null;save();render()}});
 document.addEventListener('change',e=>{const t=e.target;if(t.dataset.mfPick){S.picks[t.dataset.mfPick]=t.value;save();render()}if(t.dataset.mfPpick){S.paperPicks[t.dataset.mfPpick]=t.value;save()}});
 const css=document.createElement('style');css.textContent='.mf-tabs{flex-wrap:wrap;gap:.4rem;margin:.6rem 0 1rem}.mf-scn{font-size:1.08rem;line-height:1.55}.mf-deck{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:.8rem}.mf-deck img{width:100%;border-radius:8px;border:1px solid #0001}.mf-deck figcaption{font-size:.85rem;opacity:.7}.mf-timerbar{position:sticky;top:0;z-index:5}.ps-tier-m2c{background:#e8f0ff;color:#24408e}';document.head.appendChild(css);
})();
