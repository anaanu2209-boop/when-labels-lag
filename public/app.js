const paper = {
  "id": "001",
  "folder": "stats1",
  "field": "Statistics + machine learning",
  "title": "Late signals",
  "question": "When demand reports arrive late, can a forecast still tell us how uncertain it is?",
  "dataset": "Capital Bikeshare",
  "sample": "731 days",
  "unit": "Daily rentals",
  "method": "Online regression",
  "code": "F",
  "idea": [
    [
      "The operational decision",
      "A bike-share planner wants a defensible range for tomorrow’s citywide rentals before committing reserve staff. Final counts may arrive days late. A narrow band that misses a surge can be more costly than a wide one. Citywide rentals cannot tell a planner which stations will be empty."
    ],
    [
      "What is already known",
      "Online adaptation [F2], time-series aggregation [F3] and control-based calibration [F4] already exist. A recent preprint studies delayed feedback explicitly [F5]. The contribution proposed here is an auditable acceptance test for a reporting pipeline. It measures the consequences of late labels for both the learner and its error calibration."
    ],
    [
      "A falsifiable gap",
      "For a fixed publication delay, can a dispatch analyst identify an update rule that reduces the worst four-week coverage deficit without a material increase in interval score? Studies of long-run average coverage alone do not answer that local decision. This is a candidate applied gap. A systematic search and operator interviews are still needed."
    ],
    [
      "What the prototype does",
      "Replay the same dates with a weekly baseline or online ridge model. Freeze an error radius, refresh it daily, or adapt its quantile after each delayed observation. Compare all three against exactly the same outcomes [F1]. Download the daily ledger to inspect every miss."
    ],
    [
      "Try to break the result",
      "Start with the default pilot. Change the delay from two extra days to six, then swap the point model. If the ranking changes, the proposed release rule depends on the data pipeline. A single favourable month is weak evidence for deployment."
    ]
  ],
  "thesis": [
    [
      "Proposed MSc · A release test for delayed feedback",
      "Primary hypothesis for new cities: at two extra reporting days, adaptive calibration improves minimum 28-day coverage by at least 3 percentage points over rolling calibration, while mean interval score increases by at most 5%. These are proposed engineering margins, selected after looking at this pilot. Confirm their relevance with operators before registration."
    ],
    [
      "Define the experiment",
      "Unit of replication: city, with one untouched final year per city. Predefine 90% coverage, 90 residuals, gain 0.02 and online ridge. Obtain independently licensed daily demand and availability timestamps. Exclude partial years by a written rule. Reserve prior years for tuning. Run the same time-ordered replay with release times respected. Report unavailable days and refusals to forecast."
    ],
    [
      "Inference and stopping",
      "Compute paired city differences in minimum coverage and score ratio. Give each city equal weight. Require the lower one-sided 95% limit to exceed +3 points and the upper ratio limit to fall below 1.05. Calibrate a city-level bootstrap in simulation before use. Vary city counts, seasonal dependence and outage lengths until joint power reaches 80% under a justified alternative. If too few independent cities exist, publish descriptive estimates only."
    ],
    [
      "Stress tests",
      "Compare frozen, rolling, adaptive, weekly and published aggregation or PID baselines [F3, F4]. Vary delay, irregular arrivals, missing days, the update gain, block lengths and holidays. Report width, signed misses and service costs. Mark all additional contrasts exploratory. Check for common shocks across cities before pooling."
    ],
    [
      "Proposed PhD · Decisions under incomplete feedback",
      "Develop a policy that abstains or widens a band when pending labels hide a change point. Seek a finite-window bound under explicit dependence and bounded delays, and construct counterexamples outside those assumptions. Compare with delay-aware work [F5] and online ensemble baselines [F7] before claiming novelty. Evaluate reserve costs prospectively in shadow mode."
    ],
    [
      "Deliverables",
      "Months 1–2: review and data agreements. Months 3–5: timestamped benchmark, leakage tests and preregistration. Months 6–9: held-out evaluation and reproducibility report. Release a Python adapter, a negative-results table, an operator brief and a methods manuscript if the evidence supports it."
    ]
  ],
  "knowledge": [
    [
      "Data contract · [F1]",
      "The UCI day.csv series supplies date and total rentals only. 2011 initializes the model and residual history. Every 2012 date is evaluated once in order. Calendar features are known at issuance. No observed same-day weather, casual counts or registered counts enter the model. The reporting delay is simulated."
    ],
    [
      "Information boundary",
      "For target index t and extra delay d, the latest known count is t − d − 1. Delays range from zero to six, so t − 7 is always observed. The weekly baseline repeats it. Ridge uses an intercept, time in years, annual sine and cosine, weekend flag and four weekly lags in thousands. Training begins at index 28. Recursive updates solve expanding least squares with unit L2 penalty including the intercept."
    ],
    [
      "Calibrating the bands",
      "For n available absolute errors use rank ceil((n + 1)(1 − α)), capped to [1,n]. Frozen calibration holds the initial radius fixed. Rolling calibration uses the newest n errors. Adaptive calibration updates α ← clip(α + γ(target miss rate − observed miss), 0.01, 0.50) when the corresponding test label arrives. Lower endpoints stop at zero. Clipping, delay and dependence preclude importing a formal guarantee from [F2]."
    ],
    [
      "Scoring · [F6]",
      "A hit includes both endpoints. Score = width + (2 / target miss rate) × distance outside the band. Smaller scores reward sharp, calibrated forecasts. The worst window is the minimum over 339 overlapping 28-day windows. A poor minimum can occur by chance. Never treat these windows as independent replicates."
    ],
    [
      "Uncertainty",
      "Use 1,000 paired circular block resamples of the issued daily score differences, blocks of 14 days, seed 2026. The central 95% range is descriptive. It assumes repeatable short-range dependence, wraps December into January and does not refit. Seasonality, tuning and extreme events limit interpretation."
    ],
    [
      "Reproduce",
      "Run tools/bikes.py to extract dates and counts. lab.py contains predict, replay, paired_blocks and forecast. GET /api/forecast returns all settings and rows. Test leakage by changing every unavailable count and verifying earlier bands remain identical."
    ]
  ],
  "future": [
    [
      "01 · Reproduce independently",
      "A direct ridge solver reproduced recursive predictions at every origin for all three delay settings. Next, replicate the full bands in a different language and obtain actual point-in-time availability. A mismatch in any issued band blocks release."
    ],
    [
      "02 · Validate the actual use case",
      "Ask a fleet operator for a delay distribution, demand revisions and shortage costs. If daily citywide data cannot change a staffing decision, redesign around zones and shifts. Test with historical data before any live use."
    ],
    [
      "03 · Challenge the model",
      "Benchmark against aggregation, PID and multi-step methods. Add predictive features only when their archived forecast versions are available. Examine event days and shifts separately. Report the null result if adaptation fails."
    ],
    [
      "04 · Build a reusable service",
      "Package the replay as a versioned library accepting prediction, issue time, outcome and release time. Add schema validation, revision histories, backfills, drift alarms and a rollback policy. Prove deterministic replay before connecting to a production feed."
    ]
  ],
  "refs": [
    [
      "H. Fanaee-T · UCI, 2013",
      "Bike Sharing",
      "https://doi.org/10.24432/C5W894",
      "Data · day.csv, 2011–12. Date and daily count extracted under CC BY 4.0. No reporting timestamps supplied."
    ],
    [
      "I. Gibbs & E. Candès · NeurIPS, 2021",
      "Adaptive Conformal Inference Under Distribution Shift",
      "https://proceedings.neurips.cc/paper/2021/hash/0d441de75945e5acbc865406fc9a2559-Abstract.html",
      "Method · Online adjustment of target miscoverage. The local implementation modifies the update."
    ],
    [
      "M. Zaffran et al. · ICML, 2022",
      "Adaptive Conformal Predictions for Time Series",
      "https://proceedings.mlr.press/v162/zaffran22a.html",
      "Comparator · Adaptive time-series calibration and aggregation across learning rates."
    ],
    [
      "A. Angelopoulos, E. Candès & R. Tibshirani · NeurIPS, 2023",
      "Conformal PID Control for Time Series Prediction",
      "https://proceedings.neurips.cc/paper_files/paper/2023/hash/47f2fad8c1111d07f83c91be7870f8db-Abstract-Conference.html",
      "Prior art · Controllers that account for systematic variation in forecast errors."
    ],
    [
      "L. El Halabi & A. Brandt · arXiv, 2026",
      "Adaptive Conformal Inference Under Delayed Feedback: Coverage Guarantees and a Delay-to-Memory Diagnostic",
      "https://arxiv.org/abs/2609.07251",
      "Preprint · Closely related delay analysis. Forecast horizon and delayed publication at a fixed horizon are distinct mechanisms."
    ],
    [
      "T. Gneiting & A. Raftery · JASA, 2007",
      "Strictly Proper Scoring Rules, Prediction, and Estimation",
      "https://sites.stat.washington.edu/raftery/Research/PDF/Gneiting2007jasa.pdf",
      "Scoring · Section 6.2 motivates the interval score and its width penalty."
    ],
    [
      "C. Xu & Y. Xie · ICML, 2021",
      "Conformal prediction interval for dynamic time-series",
      "https://proceedings.mlr.press/v139/xu21h.html",
      "Comparator · Sequential calibration around ensemble predictors. EnbPI is a future baseline."
    ]
  ],
  "map": [
    [
      "references",
      "Evidence",
      "Capital Bikeshare · 731 days"
    ],
    [
      "knowledge",
      "Method",
      "Online regression"
    ],
    [
      "poc",
      "Perturbation",
      "Delay the arrival of demand labels"
    ],
    [
      "idea",
      "Decision",
      "When should planners reject a band?"
    ],
    [
      "thesis",
      "Test",
      "Worst-month coverage and sharpness"
    ],
    [
      "future",
      "Unresolved",
      "Real release timestamps across cities"
    ]
  ]
}
const main=document.querySelector('main')
const id = 'forecast'
const page = location.pathname.split('/')[2] || 'idea'
const tabs={idea:'Idea',poc:'Working POC',thesis:'Thesis proposal',references:'References',knowledge:'Knowledge',future:'Future work'}
const pct=(n,d=1)=>(n*100).toFixed(d)+'%', num=n=>Math.round(n).toLocaleString('en-US')
const names={frozen:'Frozen',rolling:'Rolling',adaptive:'Adaptive'}
const link=(slug,key,text)=>`<a href="/${slug}/${key}">${text}</a>`
const path=(arr,x,y)=>arr.map((v,i)=>(i?'L':'M')+x(i).toFixed(1)+' '+y(v).toFixed(1)).join('')
const btn=(href,label)=>`<a class="btn" href="${href}">${label} <span>↗</span></a>`
const title=(kicker,heading,subtitle)=>`<section class="intro"><div class="eyebrow">${kicker}</div><h1>${heading}</h1><p>${subtitle}</p></section>`
const select=(n,vals)=>`<select id="${n}" name="${n}">${vals.map(v=>`<option value="${v[0]}">${v[1]}</option>`).join('')}</select>`
const refs=s=>s.replace(/([FBGTCNS])(\d+)/g,(_,a,b)=>`<a class="cite" href="/${id}/references#${a+b}">${a+b}</a>`)
function map(){
  document.title=paper.title+' · Knowledge map'
  main.className=id
  main.innerHTML=title(paper.title,'Knowledge map',paper.question)+
    '<section class="branches"><article>'+paper.map.map(([route,label,detail])=>
      link(id,route,'<small>'+label+'</small>'+detail+' <span>↗</span>')).join('')+'</article></section>'
 }
function project(){
 document.title=paper.title+' · '+tabs[page]+' | Anushka'
 main.className=id
 main.innerHTML=`<section class="mast"><div><div class="eyebrow"><a href="/">Overview</a> / ${paper.id} &nbsp; · &nbsp; ${paper.field}</div><h1>${paper.title}</h1><p>${paper.question}</p></div>
 ${page==='poc'?'<button id="download" disabled>Download results ↓</button>':btn('/'+id+'/poc','Open experiment')}</section>
 <nav class="tabs" aria-label="Project">${Object.entries(tabs).map(([k,t])=>`<a href="/${id}/${k}" ${k===page?'aria-current="page"':''}>${t}</a>`).join('')}</nav><div id="panel"></div>`
 const panel=document.querySelector('#panel')
 if(page==='poc') return experiment(panel)
 const isRefs=page==='references'
 const sections=isRefs?paper.refs:paper[page]
 panel.innerHTML=`<div class="reading"><aside><div class="eyebrow">${paper.id} / ${tabs[page]}</div>
 <h2>${isRefs?sections.length+' sources':paper.method}</h2><p>${isRefs?'Targeted literature review, 31 Dec 2026. Follow links for the original work.':'Research pilot · '+paper.folder+' · '+paper.sample}</p>
 <button id="print">Print / save PDF</button></aside><div>
 ${sections.map(([a,b,c,d],i)=>isRefs?`<section class="ref" id="${paper.code+(i+1)}"><small>[${paper.code+(i+1)}] &nbsp; ${a}</small><h3><a href="${c}" target="_blank" rel="noopener">${b} ↗</a></h3><p>${d}</p><span class="printurl">${c}</span></section>`:`<section><h3>${a}</h3><p>${refs(b)}</p></section>`).join('')}
 <div class="actions">${btn('/'+id+'/poc','Run the pilot')}${link(id,page==='future'?'idea':Object.keys(tabs)[Object.keys(tabs).indexOf(page)+1],'Continue →')}</div></div></div>`
 document.querySelector('#print').onclick=()=>window.print()
 if(location.hash)document.getElementById(location.hash.slice(1))?.scrollIntoView()
}
const opts=(vals,suffix='')=>vals.map(v=>[v,v+suffix])
const controls={
 forecast:[
 ['model','Point forecast',[['ridge','Online ridge'],['weekly','Last week']]],
 ['target','Coverage target',opts([90,80,95],'%')],
 ['window','Error history',opts([90,45,180],' days')],
 ['delay','Extra delay',opts([2,0,6],' days')],
 ['gain','Update rate',[[2,'0.02'],[1,'0.01'],[5,'0.05']]]],
}
async function experiment(panel){
 const search=new URLSearchParams(location.search)
 panel.innerHTML=`<form>${controls[id].map(([n,t,v])=>`<label>${t}${select(n,v)}</label>`).join('')}<button type="reset">Reset</button></form>
 <div id="out" aria-live="polite"></div>`
 const form=panel.querySelector('form'),out=panel.querySelector('#out'),down=document.querySelector('#download')
 for(const el of form.querySelectorAll('select'))if([...el.options].some(o=>o.value===search.get(el.name)))el.value=search.get(el.name)
 let request=0
 async function update(){
  const ticket=++request,q=new URLSearchParams(new FormData(form))
  down.disabled=true
  out.innerHTML='<p>Computing the comparison…</p>'
  try{
   const res=await fetch('/api/'+id+'?'+q)
   if(!res.ok)throw Error('API error')
   const data=await res.json()
   if(ticket!==request)return
   history.replaceState(null,'','?'+q)
   out.innerHTML=forecastPanel(data)+
   `<div class="actions"><button id="csv">Export rows · CSV ↓</button>${link(id,'knowledge','Methods and assumptions →')}</div>`
   const view=out.querySelector('#view')
   const redraw=()=>chart(data,view.value)
   view.onchange=redraw
   redraw()
   down.disabled=false
   down.onclick=()=>download(JSON.stringify(data,null,2),'json')
   out.querySelector('#csv').onclick=()=>{
    const keys=Object.keys(data.rows[0])
    const csv=v=>typeof v==='string'?'"'+v.replaceAll('"','""')+'"':v??''
    download([keys.join(','),...data.rows.map(r=>keys.map(k=>csv(r[k])).join(','))].join('\n'),'csv')
   }
  }catch(e){if(ticket===request)out.innerHTML='<p role="alert">Could not load this run. Check the local container and retry.</p>';console.error(e)}
 }
 form.onchange=update
 form.onreset=()=>setTimeout(update,0)
 await update()
}
function download(s,ext){
 const a=document.createElement('a')
 a.href=URL.createObjectURL(new Blob([s],{type:ext==='json'?'application/json':'text/csv'}))
 a.download=paper.folder+'-'+id+'.'+ext
 a.click()
 setTimeout(()=>URL.revokeObjectURL(a.href),1000)
}
const metrics=items=>`<div class="metrics">${items.map(([name,value,sub])=>`<div><small>${name}</small><strong>${value}</strong><span>${sub}</span></div>`).join('')}</div>`
const figure=(heading,options)=>`<section class="figure"><div class="fighead"><h2>${heading}</h2><label>View ${select("view",options)}</label></div><div id="plot"></div></section>`
const table=(summary,cols,rows)=>`<details open><summary>${summary}</summary><div class="scroll"><table><thead><tr>${cols.map(x=>'<th>'+x+'</th>').join('')}</tr></thead><tbody>${rows.map(row=>'<tr>'+row.map(v=>'<td>'+v+'</td>').join('')+'</tr>').join('')}</tbody></table></div></details>`
function forecastPanel({summary:s,delta,interval,parameters:p}){
 const a=s.adaptive
 return metrics([['Adaptive coverage',pct(a.coverage),a.misses+' misses · 366 days'],['Worst 28 days',pct(a.worst),a.start+' – '+a.end],['Mean width',num(a.width),'Rentals · adaptive'],['Score difference',(delta>0?'+':'')+num(delta),'Adaptive − rolling']])+
 figure('Demand replay · 2012',[['coverage','28-day coverage'],['adaptive','Adaptive band'],['rolling','Rolling band'],['frozen','Frozen band']])+
 `<aside class="notice"><b>Interpretation</b> Adaptive calibration has a ${delta>0?'higher (worse)':'lower or equal'} mean interval score than rolling calibration. The 95% paired block resampling range for the difference is <b>${num(interval[0])} to ${num(interval[1])}</b> rentals. ${interval[0]<=0&&interval[1]>=0?'The range includes zero.':''} This is one historical replay, with simulated delays and no guarantee of future coverage.</aside>`+
 table('Compare calibration rules',['Rule','Coverage','Misses','Worst 28 days','Mean width','Mean score ↓'],Object.entries(s).map(([k,v])=>[names[k],pct(v.coverage),v.misses,pct(v.worst),num(v.width),num(v.score)]))+
 `<p class="note">Daily rental totals from UCI [F1]. Extra delay of ${p.delay} days means the most recent count is ${p.delay+1} day(s) old. All three rules share one point model. Interval score penalizes both width and the distance of misses. ${link(id,'references','Sources ↗')}</p>`
}
function chart({rows,parameters:p},mode){
 const area=document.querySelector('#plot'),mobile=area.offsetWidth<560
 const W=mobile?400:1050,H=mobile?275:290,l=50,r=W-23,top=18,b=H-37
 const green='#126457',blue='#3c60b4',orange='#bd501d',grey='#646d73'
 const x=i=>l+(r-l)*i/(rows.length-1)
 const cov=mode==='coverage'
 const key=k=>rows.map(z=>z[k])
 const max=cov?1:Math.ceil(Math.max(...key('observed'),...key(mode+'_hi'))/2000)*2000
 const min=cov?Math.max(0,Math.floor(Math.min(...Object.keys(names).flatMap(m=>key(m+'_local').slice(27)))*10-1)/10):0
 const y=v=>b-(b-top)*(v-min)/(max-min)
 const fmt=v=>cov?pct(v,0):num(v)
 let svg='',legend=[]
 for(let j=0;j<=4;j++){
  const v=min+(max-min)*j/4,yy=y(v)
  svg+=`<path d="M${l} ${yy}H${r}" stroke="#e3e6df"/><text x="${l-8}" y="${yy+4}" text-anchor="end">${fmt(v)}</text>`
 }
 const ticks=[0,91,182,274,335]
 for(const i of ticks)svg+=`<text x="${x(i)}" y="${b+24}" text-anchor="middle">${new Date(rows[i].date+'T12:00Z').toLocaleString('en',{month:'short',timeZone:'UTC'})}</text>`
 function line(arr,color,label,dashed=false){
  const start=arr.findIndex(v=>v!==null)
  svg+=`<path d="${path(arr.slice(start),i=>x(start+i),y)}" stroke="${color}" stroke-width="${dashed?1.6:2}" fill="none" ${dashed?'stroke-dasharray="6 4"':''}/>`
  legend.push([color,label])
 }
 function band(lo,hi,label){
  const points=[...hi.map((v,i)=>x(i)+','+y(v)),...lo.map((v,i)=>x(i)+','+y(v)).reverse()]
  svg+='<polygon points="'+points.join(' ')+'" fill="#bce2d9" opacity=".69"/>'
  legend.push(['#8ecdbd',label])
 }
 let info
 if(cov){
  line(rows.map(()=>p.target/100),grey,'Target',true)
  line(key('frozen_local'),blue,'Frozen')
  line(key('rolling_local'),orange,'Rolling')
  line(key('adaptive_local'),green,'Adaptive')
 }else{
  band(key(mode+'_lo'),key(mode+'_hi'),names[mode]+' band')
  line(key('observed'),green,'Observed')
  line(key('prediction'),blue,'Forecast',true)
  rows.forEach((z,i)=>{if(!z[mode+'_hit'])svg+=`<circle cx="${x(i)}" cy="${y(z.observed)}" r="3.2" fill="${orange}"/>`})
  legend.push([orange,'Miss'])
 }
 info=z=>z.date+' · '+(cov?(z.adaptive_local===null?'28-day window incomplete':Object.keys(names).map(m=>names[m]+' '+pct(z[m+'_local'])).join(' · ')):'Observed '+num(z.observed)+' · Forecast '+num(z.prediction)+' · Band '+num(z[mode+'_lo'])+'–'+num(z[mode+'_hi']))
 area.innerHTML=`<div class="legend">${legend.map(([c,t])=>'<span><svg width="12" height="12"><circle cx="6" cy="6" r="5" fill="'+c+'"/></svg>'+t+'</span>').join('')}</div>
 <svg class="chart" viewBox="0 0 ${W} ${H}" role="img" aria-label="${document.querySelector('#view').selectedOptions[0].text}"><g>${svg}</g><line id="cursor" y1="${top}" y2="${b}" stroke="#314c46" stroke-dasharray="2 3"/></svg>
 <input aria-label="Inspect chart observations" type="range" min="0" max="${rows.length-1}"><output></output>`
 const slider=area.querySelector('input'),graph=area.querySelector('.chart')
 function inspect(i){
  slider.value=i
  const line=area.querySelector('#cursor')
  line.setAttribute('x1',x(i));line.setAttribute('x2',x(i))
  area.querySelector('output').textContent=info(rows[i])
 }
 inspect(rows.length-1)
 slider.oninput=()=>inspect(+slider.value)
 graph.onpointermove=graph.onclick=e=>{
  const rect=graph.getBoundingClientRect()
  inspect(Math.min(rows.length-1,Math.max(0,Math.round(((e.clientX-rect.left)*W/rect.width-l)/(r-l)*(rows.length-1)))))
 }
}
document.querySelector('header nav a[href="'+(location.pathname==='/map'?'/map':'/')+'"]').setAttribute('aria-current','page')
if(location.pathname==='/map')map()
else project()
