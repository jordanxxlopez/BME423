'use strict';
// Symbol meanings, everywhere on the site. Under every centered equation (or run of equations) a short
// "where ..." line says what each symbol in it means, the first time that symbol appears in the card or step.
// Symbols inside sentences show their meaning on hover. Meanings follow the topic (for example d is a
// difference in a paired test but a number of deaths in survival analysis).
(function(){
 if(typeof katex==='undefined')return;
 // [pattern on the TeX source, TeX shown, meaning, optional topic test]
 const T=(re,tex,m,ctx)=>({re,tex,m,ctx});
 const surv=/surviv|kaplan|log-rank|censor|at risk|hazard|median survival/i, mcn=/mcnemar|discordant|wart|cryotherap/i, ml=/cluster|k-means|kmeans|k-nn|knn|neighbo|centroid|confusion/i,
  reg=/regress|slope|intercept|line of means|lm\(|correlat|predict/i, logi=/logistic|odds|logit|glm/i, rmA=/repeated measures|ss_?\{?wit|ms_?\{?res|treatment/i, rank=/rank|mann|wilcoxon|kruskal|friedman/i, pairedC=/paired|difference|before|after|awake|asleep/i;
 const SYM=[
  T(/s_\{?\\bar\s*\{?d\}?\}?/,'s_{\\bar d}','the standard error of the mean difference'),
  T(/s_\{?\(?\\bar\s*\{?x\}?_\{?1\}?\s*-\s*\\bar\s*\{?x\}?_\{?2\}?\)?\}?/,'s_{\\bar x_1-\\bar x_2}','the standard error of the difference between the two sample means'),
  T(/s_\{?\\hat\s*\{?p\}?_\{?1\}?-\\hat\s*\{?p\}?_\{?2\}?\}?/,'s_{\\hat p_1-\\hat p_2}','the standard error of the difference between the two sample proportions'),
  T(/s_\{?\\hat\s*\{?p\}?\}?/,'s_{\\hat p}','the standard error of the sample proportion'),
  T(/s_\{?\\bar\s*\{?x\}?\}?/,'s_{\\bar x}','the standard error of the mean'),
  T(/s_\{?\\hat\s*\{?y\}?\}?/,'s_{\\hat y}','the standard error of the predicted mean of y at that x'),
  T(/s_\{?Y_\{?new\}?\}?/,'s_{Y_{new}}','the standard error for one new observation'),
  T(/s\^2_\{?\\text\{pooled\}\}?|s_\{?\\text\{pooled\}\}?\^2|s_p\^2/,'s^2_{\\text{pooled}}','the pooled variance (both sample variances averaged by their degrees of freedom)'),
  T(/s_\{?\\text\{pooled\}\}?/,'s_{\\text{pooled}}','the pooled standard deviation'),
  T(/s_\{?y\s*(\||\\mid)\s*x\}?/,'s_{y|x}','the standard deviation of the points about the regression line'),
  T(/\\sigma_\{?y\s*(\||\\mid)\s*x\}?/,'\\sigma_{y|x}','the population standard deviation of y about the line of means'),
  T(/s_\{?b_\{?1\}?\s*-\s*b_\{?2\}?\}?/,'s_{b_1-b_2}','the standard error of the difference between the two slopes'),
  T(/s_\{?U_\{?L\}?\}?/,'s_{U_L}','the standard error of the log-rank statistic'),
  T(/s_\{?\\hat\s*\{?S\}?/,'s_{\\hat S}','the standard error of the estimated survival fraction'),
  T(/s_b\b|s_\{b\}/,'s_b','the standard error of the slope'),
  T(/s_a\b|s_\{a\}/,'s_a','the standard error of the intercept'),
  T(/s_d\b|s_\{d\}/,'s_d','the standard deviation of the differences'),
  T(/s_x\b|s_\{x\}/,'s_x','the standard deviation of the x values'),
  T(/s_y\b|s_\{y\}/,'s_y','the standard deviation of the y values'),
  T(/s_\{?1\}?\^2|s_1\^\{2\}/,'s_1^2','the sample variance of group 1'),
  T(/s_\{?2\}?\^2|s_2\^\{2\}/,'s_2^2','the sample variance of group 2'),
  T(/s_\{?1\}?(?![\d^])/,'s_1','the sample standard deviation of group 1'),
  T(/s_\{?2\}?(?![\d^])/,'s_2','the sample standard deviation of group 2'),
  T(/\\bar\s*\{?d\}?/,'\\bar d','the mean of the differences'),
  T(/\\bar\s*\{?x\}?_\{?1\}?(?!\d)/,'\\bar x_1','the sample mean of group 1'),
  T(/\\bar\s*\{?x\}?_\{?2\}?(?!\d)/,'\\bar x_2','the sample mean of group 2'),
  T(/\\bar\s*\{?R\}?_\{?t\}?/,'\\bar R_t','the mean rank of group t'),
  T(/\\bar\s*\{?R\}?/,'\\bar R','the mean of all the ranks'),
  T(/\\bar\s*\{?x\}?/,'\\bar x','the sample mean'),
  T(/\\bar\s*\{?y\}?/,'\\bar y','the mean of the y values'),
  T(/\\hat\s*\{?y\}?/,'\\hat y','the predicted value of y from the regression line'),
  T(/\\hat\s*\{?p\}?_\{?1\}?(?!\d)/,'\\hat p_1','the sample proportion in group 1'),
  T(/\\hat\s*\{?p\}?_\{?2\}?(?!\d)/,'\\hat p_2','the sample proportion in group 2'),
  T(/\\hat\s*\{?p\}?/,'\\hat p','the sample proportion (pooled when two groups are combined)'),
  T(/\\hat\s*\{?S\}?(\s*\(t\))?/,'\\hat S(t)','the estimated fraction of subjects surviving past time t'),
  T(/\\mu_\{?y\s*(\||\\mid)\s*x\}?/,'\\mu_{y|x}','the population mean of y at a given x (the line of means)'),
  T(/\\mu_\{?T\}?/,'\\mu_T','the mean of T when the null hypothesis is true'),
  T(/\\mu_\{?W\}?/,'\\mu_W','the mean of W when the null hypothesis is true'),
  T(/\\sigma_\{?T\}?/,'\\sigma_T','the standard deviation of T when the null hypothesis is true'),
  T(/\\sigma_\{?W\}?/,'\\sigma_W','the standard deviation of W when the null hypothesis is true'),
  T(/\\mu_\{?d\}?/,'\\mu_d','the true mean difference in the population'),
  T(/\\mu_\{?1\}?(?!\d)/,'\\mu_1','the population mean of group 1'),
  T(/\\mu_\{?2\}?(?!\d)/,'\\mu_2','the population mean of group 2'),
  T(/\\mu(?![_a-zA-Z])/,'\\mu','the population mean'),
  T(/\\sigma(?![_a-zA-Z])/,'\\sigma','the population standard deviation'),
  T(/\\chi\^2_\{?r\}?|\\chi_\{?r\}?\^2/,'\\chi^2_r','the Friedman statistic'),
  T(/\\chi\^\{?2\}?/,'\\chi^2','the chi-square statistic'),
  T(/t_\{?\\alpha\}?\(\\nu\)|t_\{?0?\.\d+\}?\([^)]*\)/,'t_\\alpha(\\nu)','the two-tailed critical value from the t table for level α and ν degrees of freedom'),
  T(/z_\{?\\alpha\}?|z_\{?0?\.\d+\}?/,'z_\\alpha','the Normal cutoff, read from the infinity row of the t table'),
  T(/z_\{?T\}?/,'z_T','the standardized rank sum, compared with the Normal cutoff'),
  T(/z_\{?W\}?/,'z_W','the standardized signed-rank sum, compared with the Normal cutoff'),
  T(/\\nu/,'\\nu','the degrees of freedom'),
  T(/H_\{?0\}?/,'H_0','the null hypothesis'),
  T(/H_\{?A\}?/,'H_A','the alternative hypothesis'),
  T(/U_\{?L\}?/,'U_L','the log-rank statistic, the sum of observed minus expected deaths in one group'),
  T(/MS_\{?\\?\w*treat\w*\}?/,'MS_{treat}','the treatment mean square'),
  T(/MS_\{?\\?\w*res\w*\}?/,'MS_{res}','the residual mean square (leftover noise)'),
  T(/SS_\{?\\?\w*wit\w*\}?/,'SS_{wit\\,subjs}','the sum of squares within subjects'),
  T(/SS_\{?\\?\w*treat\w*\}?/,'SS_{treat}','the treatment sum of squares'),
  T(/SS_\{?\\?\w*res\w*\}?/,'SS_{res}','the residual sum of squares'),
  T(/SS_\{?\\?\w*tot\w*\}?/,'SS_{tot}','the total sum of squares'),
  T(/R\^2/,'R^2','the fraction of the variation in y explained by the model'),
  T(/R_\{?t\}?/,'R_t','the rank sum of treatment t'),
  T(/n_\{?S\}?(?![a-z])/,'n_S','the size of the smaller group'),
  T(/n_\{?B\}?(?![a-z])/,'n_B','the size of the bigger group'),
  T(/n_\{?1\}?(?!\d)/,'n_1','the size of group 1'),
  T(/n_\{?2\}?(?!\d)/,'n_2','the size of group 2'),
  T(/n_\{?t\}?/,'n_t','the number of observations in group t'),
  T(/n_\{?i\}?/,'n_i','the number at risk just before time i',surv),
  T(/d_\{?i\}?/,'d_i','the number of deaths at time i',surv),
  T(/d_\{?i\}?/,'d_i','the difference for subject i',null),
  T(/\\tau/,'\\tau','the number of tied values in one set of ties'),
  T(/CF/,'CF','the correction factor for ties'),
  T(/\\delta/,'\\delta','the true mean difference'),
  T(/\\phi/,'\\phi','the effect size δ/σ used with the power curve'),
  T(/\\Delta/,'\\Delta','the difference between the two population means'),
  T(/\\beta_\{?0\}?/,'\\beta_0','the intercept of the logit (log odds) line',logi),
  T(/\\beta_\{?1\}?/,'\\beta_1','the coefficient of x in the logit line',logi),
  T(/b_\{?0\}?(?!\d)/,'b_0','the estimated intercept'),
  T(/b_\{?1\}?(?!\d)/,'b_1','the estimated coefficient of the first explanatory variable'),
  T(/\\beta(?![_a-zA-Z])/,'\\beta','the population slope'),
  T(/\\alpha(?![_a-zA-Z(])/,'\\alpha','the population intercept',reg),
  T(/\\alpha(?![_a-zA-Z(])/,'\\alpha','the level of significance',null),
  T(/\\text\{logit\}|\\operatorname\{logit\}/,'\\text{logit}(p)','the log of the odds, ln(p/(1−p))'),
  T(/E(?![a-zA-Z_])/,'E','the expected count in each discordant cell',mcn),
  T(/O_\{?\d\d\}?/,'O_{12},O_{21}','the observed counts in the two discordant cells'),
  T(/\bb(?![a-zA-Z_^])/,'b','the number of subjects whose result changed one way (one discordant cell)',mcn),
  T(/\bc(?![a-zA-Z_^])/,'c','the number of subjects whose result changed the other way (the other discordant cell)',mcn),
  T(/\bT(?![a-zA-Z_^])/,'T','the sum of the ranks in the smaller group',rank),
  T(/\bW(?![a-zA-Z_^])/,'W','the sum of the signed ranks',rank),
  T(/\bH(?![a-zA-Z_^])/,'H','the Kruskal-Wallis statistic',rank),
  T(/\bF(?![a-zA-Z_^(])/,'F','the F statistic, a ratio of two variance estimates'),
  T(/\bN(?![a-zA-Z_^])/,'N','the total number of observations in all groups'),
  T(/\bk(?![a-zA-Z_^])/,'k','the number of clusters',ml),
  T(/\bK(?![a-zA-Z_^])/,'K','the number of nearest neighbors that vote',ml),
  T(/\bk(?![a-zA-Z_^])/,'k','the number of groups or treatments',null),
  T(/\bm(?![a-zA-Z_^])/,'m','the number of treatments each subject receives',rmA),
  T(/\bn(?![a-zA-Z_^])/,'n','the number of subjects (pairs)',pairedC),
  T(/\bn(?![a-zA-Z_^])/,'n','the sample size',null),
  T(/\br(?![a-zA-Z_^])/,'r','the correlation coefficient',reg),
  T(/\bb(?![a-zA-Z_^])/,'b','the sample slope',reg),
  T(/\ba(?![a-zA-Z_^])/,'a','the sample intercept',reg),
  T(/\bp(?![a-zA-Z_^])/,'p','the probability of the outcome',logi),
  T(/\bp(?![a-zA-Z_^])/,'p','the population proportion',null),
  T(/\bx(?![a-zA-Z_^])/,'x','the independent (explanatory) variable',reg),
  T(/\by(?![a-zA-Z_^])/,'y','the dependent (outcome) variable',reg),
  T(/\bt(?![a-zA-Z_^(])/,'t','the t statistic'),
  T(/\bz(?![a-zA-Z_^])/,'z','the z statistic, compared with the Normal cutoff'),
  T(/\bs(?![a-zA-Z_^])/,'s','the sample standard deviation'),
 ];
 const strip=t=>t.replace(/\\text\{[^}]*\}|\\mathrm\{[^}]*\}|\\operatorname\{[^}]*\}/g,m=>/logit/.test(m)?m:' ').replace(/\\(left|right|cdot|frac|sqrt|quad|qquad|ne|le|ge|times|pm|approx|Rightarrow|notin|in|lt|gt|displaystyle|,|;|!)\b/g,' ');
 function symbolsIn(tex,ctx){let rest=' '+tex+' ';const out=[];
  for(const s of SYM){if(s.ctx&&!s.ctx.test(ctx))continue;if(s.ctx===null&&SYM.some(o=>o!==s&&o.tex===s.tex&&o.ctx&&o.ctx.test(ctx)))continue;
   const single=/^\\b/.test(s.re.source);const src=single?strip(rest).replace(/\\[a-zA-Z]+/g,' ').replace(/_\{[^}]*\}|_[a-zA-Z0-9]|\^\{[^}]*\}/g,' '):rest;const m=src.match(s.re);if(m){if(!out.some(o=>o.tex===s.tex))out.push(s);rest=rest.replace(new RegExp(s.re.source,'g'),' ')}}
  return out}
 const texOf=el=>{const a=el.querySelector('annotation[encoding="application/x-tex"]');return a?a.textContent:''};
 const seen=new WeakMap();
 const boxOf=el=>el.closest('.step,.f4-a,.m2g-apply,details.lesson,details.f4-sub,details.f4-var,.card,section,details')||document.getElementById('content');
 const hidden=el=>!!el.closest('details:not([open])');
 const ctxCache=new WeakMap();const ctxOf=box=>{if(!ctxCache.has(box))ctxCache.set(box,(box.textContent||'').slice(0,2500));return ctxCache.get(box)};
 function annotate(scope){const root=scope||document.getElementById('content');if(!root)return;
  const ctxPage=(document.querySelector('#content h1')?.textContent||'')+' '+(document.querySelector('#content h2')?.textContent||'');
  root.querySelectorAll('.katex-display').forEach(d=>{if(hidden(d))return;const wrap=d.closest('.math-display')||d.parentElement;if(!wrap||wrap.dataset.sym)return;
   // inside a worked step, all of the step's equations form one group; elsewhere, a run of consecutive equations
   let run;const step=wrap.closest('.step');
   if(step){run=[...step.querySelectorAll('.math-display')].filter(x=>!x.parentElement.closest('.math-display'))}
   else{run=[wrap];let nx=wrap.nextElementSibling;while(nx&&nx.matches&&nx.matches('.math-display')){run.push(nx);nx=nx.nextElementSibling}}
   run.forEach(x=>x.dataset.sym='1');
   const box=boxOf(wrap);const ctx=ctxPage+' '+ctxOf(box);
   if(!seen.has(box))seen.set(box,new Set());const done=seen.get(box);
   const syms=[];run.forEach(x=>x.querySelectorAll('.katex').forEach(k=>symbolsIn(texOf(k),ctx).forEach(s=>{if(!done.has(s.tex)&&!syms.some(o=>o.tex===s.tex))syms.push(s)})));
   if(!syms.length)return;syms.forEach(s=>done.add(s.tex));
   const items=syms.map(s=>`${katex.renderToString(s.tex,{throwOnError:false})} is ${s.m}`);
   const text=items.length===1?items[0]:items.slice(0,-1).join(', ')+', and '+items[items.length-1];
   const p=document.createElement('p');p.className='sym-where';p.innerHTML='where '+text+'.';run[run.length-1].after(p)});
  root.querySelectorAll('.katex:not(.katex-display .katex)').forEach(k=>{if(k.dataset.symTip||k.closest('.sym-where')||hidden(k))return;k.dataset.symTip='1';const s=symbolsIn(texOf(k),ctxPage+' '+ctxOf(boxOf(k)));if(s.length){k.title=s.map(x=>x.tex.replace(/\\/g,'').replace(/[{}]/g,'')+' · '+x.m).join('\n');k.classList.add('sym-tip')}})}
 document.addEventListener('toggle',e=>{const d=e.target;if(d.tagName==='DETAILS'&&d.open&&d.closest('#content'))setTimeout(()=>{try{annotate(d)}catch(x){}},0)},true);
 const prevType=typesetContent;typesetContent=function(){prevType.apply(this,arguments);if(window.BME_SYM_OFF)return;try{annotate()}catch(e){console.error('symbols',e)}};
 const css=document.createElement('style');css.textContent='.sym-where{font-size:.9rem;opacity:.85;margin:.1rem 0 .8rem;text-align:center}.sym-tip{cursor:help}';document.head.appendChild(css);
 window.BME_SYMBOLS={symbolsIn};
})();
