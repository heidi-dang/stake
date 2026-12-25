"use strict";
const $=id=>document.getElementById(id);
const esc=x=>String(x??"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const pages=[["dashboard","▦","Overview"],["simulation","≋","Simulation"],["fairness","◇","Fairness"],["history","◷","History"],["audit","⊞","Audit centre"],["settings","⚙","Settings"],["login","◎","Local access"],["analysts","✧","Analysts"],["researchv3","≋","V3 Research"],["studio","▤","Research Studio"]];
let route="login",csrf="",authenticated=false,theme="dark",busy=false,version=0,latest=null,baseline=null,verified=null,records=[],filter="all",query="",recordId=0;
try{theme=localStorage.getItem("gork-theme")||"dark"}catch{}
const media=matchMedia("(prefers-color-scheme: dark)");
const badge=(t,c="")=>'<span class="badge '+c+'">'+esc(t)+'</span>';
const btn=(t,a,primary=false,disabled=false)=>'<button type="button" class="btn '+(primary?"primary":"")+'" data-action="'+a+'" '+(disabled?"disabled":"")+'>'+esc(t)+'</button>';
const head=(t,d,a="")=>'<div class="pagehead"><div><p class="eyebrow">GORK Intelligence</p><h1>'+esc(t)+'</h1><p class="desc">'+esc(d)+'</p></div>'+a+'</div>';
const card=(t,b,s=6,e="")=>'<section class="card span'+s+'"><div class="cardhead"><h2>'+esc(t)+'</h2>'+e+'</div>'+b+'</section>';
const note=t=>'<div class="note">'+t+'</div>';
const kpi=(i,l,v,s)=>'<section class="card span3"><div class="kpi-ico" aria-hidden="true">'+i+'</div><div class="kpi-label">'+esc(l)+'</div><div class="kpi">'+esc(v)+'</div><p class="small muted">'+esc(s)+'</p></section>';
const chart=(id,label)=>'<div class="chart"><canvas id="'+id+'" role="img" aria-label="'+esc(label)+'"></canvas></div>';
const format=n=>Number(n).toFixed(2), pct=n=>(Number(n)*100).toFixed(1)+"%";
function notify(msg){$("toast").textContent=msg;$("toast").classList.remove("hidden");clearTimeout(notify.timer);notify.timer=setTimeout(()=>$("toast").classList.add("hidden"),3500)}
function nav(){const button=(p,m=false)=>'<button type="button" data-nav="'+p[0]+'" class="'+(route===p[0]||(m&&p[0]==="settings"&&["audit","login","analysts","studio","researchv3"].includes(route))?"active":"")+'" '+(route===p[0]?'aria-current="page"':'')+' '+(!authenticated&&p[0]!=="login"&&p[0]!=="settings"?"disabled":"")+'><span class="navico" aria-hidden="true">'+p[1]+'</span>'+esc(m&&p[0]==="settings"?"More":p[2])+'</button>';
 $("desktopnav").innerHTML=pages.map((p,i)=>(i===5?'<div class="navlabel sectiongap">PREFERENCES</div>':"")+button(p)).join("");
 $("mobilenav").innerHTML=[...pages.slice(0,4),pages[5]].map(p=>button(p,true)).join("");
 $("crumb").textContent=pages.find(p=>p[0]===route)[2];}
function setTheme(t,redraw=true){theme=["dark","light","system"].includes(t)?t:"dark";try{localStorage.setItem("gork-theme",theme)}catch{};document.documentElement.dataset.theme=theme==="system"?(media.matches?"dark":"light"):theme;$("themeQuick").textContent=document.documentElement.dataset.theme==="dark"?"☼":"☾";if(redraw)render()}
function go(p){if(!pages.some(x=>x[0]===p))return;if(!authenticated&&!["login","settings"].includes(p))p="login";route=p;history.replaceState(null,"","#"+p);render();scrollTo(0,0);$("view").focus({preventScroll:true})}
function activity(rows){return rows.length?'<div class="list">'+rows.map(r=>'<div class="listrow"><div class="listicon" aria-hidden="true">'+(r.type==="Integrity"?"◇":"≋")+'</div><div class="grow"><h3>'+esc(r.name)+'</h3><p>'+esc(r.date)+' · '+esc(r.type)+'</p></div>'+badge(r.status,r.status.includes("mismatch")?"pending":"demo")+'</div>').join("")+'</div>':'<div class="empty">No research records in this session.</div>'}
function addRecord(type,name,status,data){records.unshift({id:"R-"+String(++recordId).padStart(3,"0"),type,name,status,date:new Date().toLocaleString("en-AU"),data});if(records.length>100)records.pop()}
function dashboard(){return head("Research overview","Your offline workspace for reproducible analysis and historical integrity.",btn("Open simulation","simulation",true))+'<div class="bento"><section class="card span8 hero"><div><span class="badge demo">Research mode</span><h2>Clarity through evidence.</h2><p>Explore statistical uncertainty, inspect completed records and review safety boundaries in one workspace.</p>'+btn("Explore Legendary","simulation",true)+'</div><div class="orb" aria-hidden="true"><span>G</span></div></section>'+card("Safety boundaries",'<div class="list"><div class="listrow"><div class="listicon">✓</div><div class="grow"><h3>Real-money execution</h3><p>Disabled</p></div>'+badge("Blocked","safe")+'</div><div class="listrow"><div class="listicon">✓</div><div class="grow"><h3>External data traffic</h3><p>Same-origin research only</p></div>'+badge("Blocked","safe")+'</div><div class="listrow"><div class="listicon">◇</div><div class="grow"><h3>Data source</h3><p>Synthetic and completed records</p></div></div></div>',4)+kpi("≋","Research records",records.length,"This session only")+kpi("◇","Mean observed loss",latest?format(latest.mean_loss)+" VU":"—","Latest fixed study")+kpi("⊞","Cap violations",latest?latest.loss_cap_violations:"—","Latest fixed study")+kpi("⊘","Real-money access","None","Offline by design")+card("Expected vs observed loss",latest?chart("overviewChart","Expected and observed mean loss in virtual units")+'<p class="small muted">Expected '+format(latest.mean_nominal_expected_loss)+' VU · observed '+format(latest.mean_loss)+' VU</p>':'<div class="empty">Run Legendary to populate this chart.</div>',8,badge("Synthetic","demo"))+card("Research activity",activity(records.slice(0,3))+'<div class="sectiongap">'+btn("View history","history")+'</div>',4)+'</div>'}
function simulation(){const r=latest;const config='<div class="params"><div class="param"><span class="small muted">Replications</span><b>100</b></div><div class="param"><span class="small muted">Maximum events / run</span><b>1,000</b></div><div class="param"><span class="small muted">Starting index</span><b>100 VU</b></div><div class="param"><span class="small muted">Loss cap</span><b>10 VU</b></div></div><div class="sectiongap">'+note('<strong>Fixed educational model.</strong> No live accounts, wagering controls, reward optimization or strategy selection.')+'</div><div class="sectiongap">'+btn(busy?"Research running…":"Run Legendary","run",true,busy)+' '+btn("Run baseline","baseline",false,busy)+'</div><p id="research-status" role="status" class="small muted tinygap">'+(busy?"Working…":"")+'</p>';
return head("Statistical simulation","Legendary risk laboratory · fixed synthetic study.",btn("Export latest report","export-latest",false,!r))+'<div class="bento">'+card("Experiment configuration",config,4)+card("Mean loss comparison",r?chart("lossChart","Expected versus observed mean loss")+'<p class="small muted">Expected '+format(r.mean_nominal_expected_loss)+' VU · observed '+format(r.mean_loss)+' VU</p>':'<div class="empty">No study yet. Run Legendary to populate results.</div>',8,badge("Synthetic","demo"))+(r?kpi("≋","Mean observed loss",format(r.mean_loss)+" VU","Negative values represent net gains in this sample")+kpi("◇","Mean peak drawdown",format(r.mean_peak_drawdown)+" VU","Peak-to-trough, not session loss")+kpi("⊞","Loss-limit stops",pct(r.loss_limit_stop_fraction),"95% interval "+r.stop_interval_wilson_95.map(pct).join(" – "))+kpi("⊘","Cap violations",r.loss_cap_violations,"Limit is relative to starting index")+card("Peak drawdown distribution",chart("drawChart","Number of replications by peak drawdown in VU")+'<p class="small muted" id="bins-text"></p>',8)+card("Risk monitoring",'<div class="list"><div class="listrow"><div class="grow"><h3>Mandatory loss cap</h3><p>Relative to starting index, not peak</p></div>'+badge(r.loss_cap+" VU","demo")+'</div><div class="listrow"><div class="grow"><h3>Cap violations observed</h3><p>Across '+r.replications+' replications</p></div>'+badge(String(r.loss_cap_violations),r.loss_cap_violations?"pending":"safe")+'</div><div class="listrow"><div class="grow"><h3>Observed depletion</h3><p>Within capped experiment only</p></div>'+badge(pct(r.observed_depletion_fraction),"demo")+'</div></div><p class="small muted sectiongap">'+esc(r.caveat)+'</p>',4):"")+(r&&r.risk_intelligence?card("Risk Intelligence",'<div class="list"><p>95th percentile observed loss: '+esc(format(r.risk_intelligence.loss_p95_vu))+' VU</p><p>Mean synthetic exposure: '+esc(format(r.risk_intelligence.mean_exposure_vu))+' VU</p><p>Uncapped hypothetical depletion probability: '+esc(pct(r.risk_intelligence.uncapped_depletion_probability_1000_events))+'</p><p>Ten losses in a specified block: '+esc(pct(r.risk_intelligence.ten_consecutive_losses_probability))+'</p></div>'+note(esc(r.risk_intelligence.uncapped_model_note)+' '+esc(r.risk_intelligence.stress_note)),12):"")+(baseline?card("Baseline report",'<p class="result-text">'+esc(JSON.stringify(baseline,null,2))+'</p>',12):"")+card("Interpretation",note("<strong>Uncertainty is not opportunity.</strong> A negative expected return is not eliminated by a favorable observed sample. No claim about live outcomes."),12)+'</div>'}
const fixture={revealed_seed:"gork-demo-revealed",commitment:"7c90c848c6d96bfe0eeafdf3b0a45a191e28bb1bb937e245d9fb47c10e3587a8",client_seed:"gork-demo-client",nonce:0,recorded_cents:1989};
function fairness(){return head("Historical fairness","Compare a completed, revealed historical record using the experimental local verifier.")+'<div class="bento">'+card("Completed historical record",'<form id="history-form"><div class="formgrid"><div class="field full"><label for="revealed_seed">Revealed historical server seed</label><input id="revealed_seed" name="revealed_seed" required maxlength="256" autocomplete="off"></div><div class="field full"><label for="commitment">SHA-256 commitment</label><input class="mono" id="commitment" name="commitment" required minlength="64" maxlength="64" pattern="[0-9a-f]{64}" autocomplete="off"></div><div class="field full"><label for="client_seed">Historical client seed</label><input id="client_seed" name="client_seed" required maxlength="256" autocomplete="off"></div><div class="field"><label for="nonce">Nonce</label><input type="number" id="nonce" name="nonce" min="0" max="9007199254740991" step="1" required></div><div class="field"><label for="recorded_cents">Recorded roll × 100</label><input type="number" id="recorded_cents" name="recorded_cents" min="0" max="10000" step="1" required></div></div><div class="sectiongap"><button class="btn primary" '+(busy?"disabled":"")+'>Compare record</button> '+btn("Load synthetic fixture","fixture",false,busy)+'</div></form>'+note("<strong>Experimental only.</strong> No active seeds or secrets. Matching a synthetic fixture does not certify Stake parity."),7)+card("Verification result",verified?'<div class="callout"><h2>'+esc(verified.status.replaceAll("_"," "))+'</h2><p class="small muted">Experimental result; not a platform certification.</p></div>':'<div class="empty">No completed record compared yet.</div>',5)+card("Verification boundaries",note("<strong>Read-only.</strong> Revealed seed commitment and recorded outcome comparison only. No future prediction; submitted seed contents are not added to research history."),12)+'</div>'}
function historyTable(){const rows=records.filter(r=>(filter==="all"||r.type===filter)&&[r.id,r.type,r.name,r.status,r.date].join(" ").toLowerCase().includes(query.toLowerCase()));return rows.length?'<table><thead><tr><th>Record</th><th>Research</th><th>Type</th><th>Status</th><th>Date</th></tr></thead><tbody>'+rows.map(r=>'<tr><td>'+esc(r.id)+'</td><td>'+esc(r.name)+'</td><td>'+esc(r.type)+'</td><td>'+esc(r.status)+'</td><td>'+esc(r.date)+'</td></tr>').join("")+'</tbody></table>':'<div class="empty">No matching records.</div>'}
function historyPage(){return head("Research history","Review research performed in this session.",btn("Export records","export-history",false,!records.length))+'<div class="bento">'+card("Research records",'<div class="row spread history-filter"><div class="seg">'+["all","Simulation","Integrity"].map(f=>'<button type="button" data-filter="'+f+'" class="'+(filter===f?"active":"")+'" aria-pressed="'+(filter===f)+'">'+(f==="all"?"All":f)+'</button>').join("")+'</div><input class="search" id="search" aria-label="Search records" placeholder="Search research…" value="'+esc(query)+'"></div><div class="tablebox sectiongap" id="historytable">'+historyTable()+'</div>',12,badge("Session data","demo"))+card("Data lifecycle",note("<strong>Temporary.</strong> Records are cleared on sign-out, session expiry or reload. Export a JSON file to keep a local copy."),12)+'</div>'}
function audit(){return head("Audit centre","Review the application safety boundaries and research limitations.")+'<div class="bento">'+card("Safety controls",'<div class="list">'+[["Legacy financial endpoints","Disabled"],["External connections","Same-origin only"],["Research model","Fixed synthetic"],["Local access","Authentication and CSRF required"]].map(([a,b])=>'<div class="listrow"><div class="listicon">✓</div><div class="grow"><h3>'+a+'</h3><p>'+b+'</p></div></div>').join("")+'</div>',6,badge("Offline","safe"))+card("Verification limitations",note("<strong>Not a production certification.</strong> Historical platform parity and deployment isolation require independent validation; these cannot be inferred from a matching synthetic fixture."),6)+card("Latest study controls",latest?'<p>Cap violations: '+latest.loss_cap_violations+' / '+latest.replications+'</p><p class="small muted">Loss-limit stops: '+pct(latest.loss_limit_stop_fraction)+'</p>':'<p class="muted">Run a study to populate monitoring results.</p>',12)+'</div>'}
let historicalPreview=null,labResult=null,apiDiagnostics=null;
let v3Result=null;
let v4Job=null,v4Status=null,v4History=[],v4Report=null,v4Busy=false,v4Timer=null,v4Epoch=0,v4Selected="",v4Plot=null,v4Record=null,v4Range=null,v4Cursor=0;
const v4Terminal=()=>["complete","cancelled","failed"].includes(v4Status?.status);
function v4Panel(){
 const finished=v4Terminal();
 const progress=v4Status?.event_budget?'<p class="small">Events processed: '+esc(v4Status.events_processed)+' / '+esc(v4Status.event_budget)+'</p><progress aria-label="Events processed" max="'+esc(v4Status.event_budget)+'" value="'+esc(v4Status.events_processed)+'"></progress>':"";
 return card("V4 verified research",'<p class="small muted">Fixed offline experiment. Database configuration required.</p><div class="v4-controls">'+btn("Submit experiment","v4-submit",true,v4Busy||!!v4Job)+btn("Check status","v4-status",false,v4Busy||!v4Job)+btn("Cancel job","v4-cancel",false,v4Busy||!v4Job||finished)+btn("Release finished job","v4-discard",false,v4Busy||!v4Job||!finished)+btn("Refresh saved history","v4-list",false,v4Busy)+'</div><p role="status">'+esc(v4Status?.status||"No active job")+'</p>'+progress+(v4Status?.result?'<p>Verified experiment: '+esc(v4Status.result.experiment_id)+'</p>':"")+'<label for="v4-selected">Saved experiment</label><select id="v4-selected">'+v4History.map(id=>'<option value="'+esc(id)+'" '+(id===v4Selected?'selected':'')+'>'+esc(id.slice(0,16))+'</option>').join("")+'</select>'+btn("Analyse selected experiment","v4-report",false,v4Busy||!v4History.length)+(v4Report?'<div class="tablebox"><pre>'+esc(JSON.stringify(v4Report,null,2))+'</pre></div>':""),12)+v4ChartPanel();
}

function v4ChartPanel(){
 if(!v4Plot)return "";
 const pts=v4Plot.points;
 return card("Verified balance and drawdown",'<div class="verified-chart-wrap"><p class="verified-chart-summary">Initial '+esc(pts[0].balance)+' · Final '+esc(pts.at(-1).balance)+' · Peak '+esc(v4Plot.peak)+' · Trough '+esc(v4Plot.trough)+' · Maximum drawdown '+esc(v4Plot.worst)+' VU</p><p class="small muted">Balance (violet), running peak (teal), starting balance (dashed amber), drawdown (red). Amber markers show observed extrema and termination. Display sampling preserves extrema; VU are virtual units.</p><canvas id="v4-balance-chart" role="img" aria-label="Verified balance, running peak, and starting balance reference"></canvas><canvas id="v4-drawdown-chart" role="img" aria-label="Verified drawdown from running peak"></canvas><label for="v4-point">Inspect event</label><input type="range" id="v4-point" min="'+v4Range[0]+'" max="'+v4Range[1]+'" value="'+v4Cursor+'"><p id="v4-point-summary" class="small" aria-live="polite"></p><div class="v4-controls">'+btn("Zoom in","v4-zoom-in")+btn("Reset zoom","v4-zoom-reset")+btn("Export verified data","v4-export-data")+'</div></div>',12);
}
function drawV4Charts(){
 if(!v4Plot||!v4Range)return;
 const points=v4Plot.points, [first,last]=v4Range;
 const shown=VerifiedChart.sample(points,first,last,100);
 const current=points[v4Cursor];
 if($("v4-point-summary"))$("v4-point-summary").textContent="Event "+current.event+" · Balance "+current.balance+" VU · Running peak "+current.peak+" VU · Drawdown "+current.drawdown+" VU";
 const style=getComputedStyle(document.documentElement), color=key=>style.getPropertyValue(key).trim();
 for(const [id,fields] of [["v4-balance-chart",["balance","peak"]],["v4-drawdown-chart",["drawdown"]]]){
  const canvas=$(id);if(!canvas)continue;
  const w=canvas.clientWidth,h=canvas.clientHeight,dpr=Math.min(3,window.devicePixelRatio||1);
  if(!w||!h)continue;
  if(canvas.width!==Math.round(w*dpr))canvas.width=Math.round(w*dpr);if(canvas.height!==Math.round(h*dpr))canvas.height=Math.round(h*dpr);
  const ctx=canvas.getContext("2d");if(!ctx)continue;
  ctx.setTransform(canvas.width/w,0,0,canvas.height/h,0,0);ctx.clearRect(0,0,w,h);
  const l=45,r=w-12,t=16,b=h-30, x=event=>l+(r-l)*(event-first)/Math.max(1,last-first);
  const vals=shown.flatMap(p=>fields.map(f=>p[f]));
  if(id==="v4-balance-chart")vals.push(points[0].balance);
  else vals.push(0);
  const lo=Math.min(...vals),hi=Math.max(...vals),y=value=>b-(b-t)*(value-lo)/Math.max(1,hi-lo);
  ctx.strokeStyle=color("--border");ctx.fillStyle=color("--muted");ctx.font="11px sans-serif";
  for(const val of [...new Set([lo,hi])]){ctx.beginPath();ctx.moveTo(l,y(val));ctx.lineTo(r,y(val));ctx.stroke();ctx.fillText(String(val),3,y(val)+4)}
  ctx.fillText(String(first),l,b+18);ctx.textAlign="right";ctx.fillText(String(last),r,b+18);ctx.textAlign="left";
  if(id==="v4-balance-chart"){
   ctx.strokeStyle=color("--amber");ctx.setLineDash([4,4]);ctx.beginPath();ctx.moveTo(l,y(points[0].balance));ctx.lineTo(r,y(points[0].balance));ctx.stroke();ctx.setLineDash([]);
  }
  for(const field of fields){
   ctx.strokeStyle=color(field==="peak"?"--cyan":field==="drawdown"?"--red":"--violet");ctx.lineWidth=2;ctx.beginPath();
   shown.forEach((p,i)=>i?ctx.lineTo(x(p.event),y(p[field])):ctx.moveTo(x(p.event),y(p[field])));ctx.stroke();
  }
  const field=fields[0], markers=id==="v4-balance-chart"?[
    points.find(p=>p.balance===v4Plot.peak),points.find(p=>p.balance===v4Plot.trough),points.at(-1)
  ]:[points.find(p=>p.drawdown===v4Plot.worst),points.at(-1)];
  ctx.fillStyle=color("--amber");for(const p of markers){if(p&&p.event>=first&&p.event<=last){ctx.beginPath();ctx.arc(x(p.event),y(p[field]),4,0,2*Math.PI);ctx.fill()}}
  if(current.event>=first&&current.event<=last){ctx.strokeStyle=color("--muted");ctx.lineWidth=1;ctx.beginPath();ctx.moveTo(x(current.event),t);ctx.lineTo(x(current.event),b);ctx.stroke();ctx.fillStyle=color("--text");ctx.beginPath();ctx.arc(x(current.event),y(current[field]),4,0,2*Math.PI);ctx.fill()}
 }
}
function v4Inspect(i){
 if(!v4Plot||!v4Range)return;
 const next=Math.min(v4Range[1],Math.max(v4Range[0],i));if(next===v4Cursor)return;v4Cursor=next;
 if($("v4-point"))$("v4-point").value=String(v4Cursor);
 drawV4Charts();
}
function v4Pointer(e){
 if(!["v4-balance-chart","v4-drawdown-chart"].includes(e.target.id)||!v4Range)return;
 const rect=e.target.getBoundingClientRect(),width=Math.max(1,rect.width-57);
 const ratio=Math.max(0,Math.min(1,(e.clientX-rect.left-45)/width));
 v4Inspect(Math.round(v4Range[0]+ratio*(v4Range[1]-v4Range[0])));
}
document.addEventListener("pointermove",v4Pointer);
document.addEventListener("pointerdown",v4Pointer);
document.addEventListener("input",e=>{if(e.target.id==="v4-point")v4Inspect(Number(e.target.value))});
function v4Render(){if(route==="researchv3")render()}
function v4Schedule(){
 clearTimeout(v4Timer);v4Timer=null;
 if(!authenticated||!v4Job||v4Terminal()||v4Status?.status==="poll_error")return;
 v4Timer=setTimeout(async()=>{
  if(v4Busy){v4Schedule();return}
  await v4Action("v4-status");
 },1000);
}
async function v4Action(a){
 if(!authenticated||v4Busy)return;
 if(a==="v4-export-data"){exportData({experiment:v4Record,report:v4Report},"gork-verified-experiment.json");return}
 if((a==="v4-zoom-in"||a==="v4-zoom-reset")&&v4Plot){
  const limit=v4Plot.points.length-1;
  if(a==="v4-zoom-reset")v4Range=[0,limit];
  else{
   const half=Math.max(1,Math.floor((v4Range[1]-v4Range[0])/4));
   v4Range=[Math.max(v4Range[0],v4Cursor-half),Math.min(v4Range[1],v4Cursor+half)];
  }
  v4Cursor=Math.min(v4Range[1],Math.max(v4Range[0],v4Cursor));v4Render();return;
 }
 const selected=$("v4-selected")?.value||v4Selected,ticket=v4Epoch;
 v4Busy=true;v4Render();
 try{
  const history=a==="v4-list"||a==="v4-report";
  const body=a==="v4-submit"?{action:"submit",config:{}}:a==="v4-list"?{action:"list"}:a==="v4-report"?{action:"report",id:selected}:{action:a.slice(3),id:v4Job};
  const d=await post(history?"/api/v1/verified-history":"/api/v1/research-jobs",body);
  if(!authenticated||ticket!==v4Epoch)return;
  if(a==="v4-submit"){v4Job=d.id;v4Status={status:"submitted"}}
  if(a==="v4-status"){
   v4Status=d;
   const id=d.result?.experiment_id;
   if(id&&!v4History.includes(id)){v4History=[id,...v4History];v4Selected=id;v4Plot=v4Record=v4Report=v4Range=null}
  }
  if(a==="v4-cancel")v4Status={...v4Status,status:d.cancelled?"cancelling":"Awaiting final status"};
  if(a==="v4-discard"){v4Job=null;v4Status=null}
  if(a==="v4-list"){v4History=d.records;if(!v4History.includes(v4Selected)){v4Selected=v4History[0]||"";v4Plot=v4Record=v4Report=v4Range=null}}
  if(a==="v4-report"){
   const stored=await post("/api/v1/verified-history",{action:"get",id:selected});
   if(!authenticated||ticket!==v4Epoch)return;
   const plot=VerifiedChart.series(stored.result.result);
   v4Report=d;v4Record=stored.result;v4Plot=plot;v4Range=[0,plot.points.length-1];v4Cursor=0;
  }
 }catch(err){
  if(ticket===v4Epoch&&authenticated){notify(err.message);if(a==="v4-status"){v4Status={status:"poll_error"}}}
 }finally{if(ticket===v4Epoch){v4Busy=false;v4Render();v4Schedule()}}
}
document.addEventListener("change",e=>{if(e.target.id==="v4-selected"){v4Selected=e.target.value;v4Plot=v4Record=v4Report=v4Range=null;v4Render()}});
document.addEventListener("click",e=>{
 const a=e.target.closest("button")?.dataset.action;
 if(a?.startsWith("v4-"))void v4Action(a);
});
function v3Panel(){return v4Panel()+card("Legendary V3 research",'<p class="small muted">Fixed offline RNG validation and theoretical benchmarks. Persistent storage requires server configuration.</p>'+btn("Run fixed research","v3-record",true,busy||!authenticated)+btn("Saved experiments","v3-list",false,busy||!authenticated)+btn("Theoretical benchmarks","v3-benchmark",false,busy||!authenticated)+'<form id="v3-form"><label for="v3-id">Experiment ID</label><input id="v3-id" name="id" required maxlength="64"><button class="btn" '+(busy||!authenticated?"disabled":"")+'>Retrieve experiment</button></form><form id="v3-compare"><label for="v3-first">First experiment ID</label><input id="v3-first" name="first" required maxlength="64"><label for="v3-second">Second experiment ID</label><input id="v3-second" name="second" required maxlength="64"><button class="btn" '+(busy||!authenticated?"disabled":"")+'>Compare experiments</button></form>'+(v3Result?'<div class="tablebox"><pre>'+esc(JSON.stringify(v3Result,null,2))+'</pre></div>'+btn("Export research","v3-export"):""),12)}
function researchv3(){const r=v3Result?.result;return head("Legendary V3 research","Offline statistical validation and saved experiments.")+'<div class="bento">'+kpi("≋","Observed outcomes",r?format(r.events):"—","Fixed synthetic sample")+kpi("◇","Observed wins",r?format(r.wins):"—","Not a financial result")+kpi("⊞","Statistical Z-score",r?format(r.z_score):"—","Descriptive only")+kpi("⊘","Real-money access","None","Offline by design")+v3Panel()+card("Convergence checkpoints",r?.checkpoints?'<div class="tablebox"><table><thead><tr><th>Events</th><th>Wins</th><th>Win rate</th></tr></thead><tbody>'+r.checkpoints.map(c=>'<tr><td>'+esc(c.events)+'</td><td>'+esc(c.wins)+'</td><td>'+esc((100*c.win_rate).toFixed(3))+'%</td></tr>').join("")+'</tbody></table></div>':'<div class="empty">Retrieve or run a fixed experiment.</div>',12)+'</div>'}
function settings(){return head("Settings","Personalize the workspace without changing its safety boundaries.")+'<div class="bento">'+card("Appearance",'<p class="muted small">Choose your preferred color scheme.</p><div class="seg sectiongap">'+["light","dark","system"].map(t=>'<button type="button" data-theme-set="'+t+'" class="'+(theme===t?"active":"")+'" aria-pressed="'+(theme===t)+'">'+t[0].toUpperCase()+t.slice(1)+'</button>').join("")+'</div>',6)+card("Offline safety",note("<strong>Non-configurable.</strong> Real-money execution and arbitrary strategies are disabled. Historical preview is optional and read-only."),6)+card("Historical API",'<form id="preview-form"><label for="preview-id">Completed record ID</label><input id="preview-id" name="id" required maxlength="36"><button class="btn primary" type="submit" '+(busy?"disabled":"")+'>Retrieve completed record</button></form><p class="small muted">Requires server configuration. No credentials in browser.</p>'+(historicalPreview?'<pre>'+esc(JSON.stringify(historicalPreview,null,2))+'</pre>':""),6)+card("Virtual transaction lab",'<p class="small muted">Fixed accounting exercise. No real funds or live wagering.</p>'+btn("Run accounting exercise","execution-lab",true,busy)+(labResult?'<p>Opening: '+esc(labResult.opening)+' VU · Closing: '+esc(labResult.closing)+' VU</p><p>Debits: '+esc(labResult.total_debits)+' · Credits: '+esc(labResult.total_credits)+'</p><pre>'+esc(JSON.stringify(labResult.transactions,null,2))+'</pre>':""),6)+card("Connection diagnostics",btn("Check configuration","api-diagnostics",false,busy)+(apiDiagnostics?'<pre>'+esc(JSON.stringify(apiDiagnostics,null,2))+'</pre>':"")+'<p class="small muted">Configuration check only; does not contact provider.</p>',6)+card("Legendary V3",btn("Open research dashboard","researchv3",true,!authenticated)+btn("Research Studio","studio",true,!authenticated),6)+card("Workspace access",'<p class="small muted">'+(authenticated?"Authenticated local session":"Not signed in")+'</p><div class="sectiongap">'+btn("Local access","login")+'</div>',6)+card("Audit and data",'<div class="more-nav">'+btn("Audit centre","audit",false,!authenticated)+btn("Research history","history",false,!authenticated)+btn("Analysts","analysts",false,!authenticated)+btn("Clear session records","reset",false,!authenticated||busy)+'</div>',6)+'</div>'}
function login(){return '<div class="loginbox"><section class="card"><div class="logo">G</div><p class="eyebrow">Local access</p><h1>Welcome to GORK.</h1><p class="desc">Private offline research workspace.</p>'+(authenticated?'<div class="sectiongap">'+btn("Open workspace","dashboard",true)+btn("Sign out","logout",false,busy)+'</div>':'<form id="login-form"><div class="field"><label for="username">Local username</label><input id="username" name="username" required autocomplete="username" maxlength="256"></div><div class="field"><label for="password">Local password</label><input id="password" name="password" type="password" required autocomplete="current-password" maxlength="256"></div><button class="btn primary wide" '+(busy?"disabled":"")+'>Sign in</button></form>')+'<div class="sectiongap">'+note("<strong>Local credentials only.</strong> Never enter gambling account credentials or API keys.")+'</div></section></div>'}
let analystMode="chief",draft="",original="",versions=[];
function analysts(){return head("Analysts","Cortex · deterministic offline research reports")+'<div class="bento">'+card("Specialist analyst",'<label for="analyst-mode">Analyst</label><select id="analyst-mode">'+["chief","quant","risk","strategy","auditor","reporter"].map(m=>'<option '+(m===analystMode?"selected":"")+'>'+m+'</option>').join("")+'</select>'+btn("Generate analysis","analyst-generate",true,busy),4)+card("Editable analysis",'<textarea id="analyst-editor" aria-label="Editable analysis" rows="18" maxlength="50000">'+esc(draft)+'</textarea><div class="sectiongap">'+btn("Copy all","analyst-copy")+btn("Save version","analyst-save")+btn("Restore original","analyst-restore")+btn("Export TXT","analyst-txt")+btn("Export Markdown","analyst-md")+btn("Export JSON","analyst-json")+btn("Clear editor","analyst-clear")+'</div><p class="small muted">Drafts and versions are temporary session data. '+versions.length+' saved versions.</p>'+versions.map((v,i)=>btn("Restore version "+(i+1),"analyst-version-"+i)).join("")+'</div>',8)+'</div>'}

const studioDefaults={name:"Synthetic study",balance:100,model:"fixed",sample:10000,maximum:1000,loss:10,drawdown:10,seed:42,repetitions:10,confidence:95};
let studioConfig={...studioDefaults},studioPresets=[],studioRun=null,studioTimer=null;
function studioReset(){clearTimeout(studioTimer);studioRun=null;studioConfig={...studioDefaults};studioPresets=[];studioAdvanced=false}
function studioValidate(c){
 for(const [k,min,max] of [["balance",1,100000],["sample",100,1000000],["maximum",1,10000],["loss",1,100000],["drawdown",1,100000],["seed",0,4294967295],["repetitions",1,1000]])if(!Number.isInteger(c[k])||c[k]<min||c[k]>max)throw Error("Invalid "+k);
 if(c.loss>c.balance||c.drawdown>c.balance||c.maximum*c.repetitions>c.sample||!["fixed","fair"].includes(c.model)||![90,95,99].includes(c.confidence)||!c.name.trim()||c.name.length>80)throw Error("Invalid research configuration or sample budget");
 return {...c};
}
let studioAdvanced=false;
function studioPage(){
 const c=studioConfig,r=studioRun,locked=r&&["running","paused"].includes(r.status);
 const field=(k,label,min,max)=>'<label for="studio-'+k+'">'+label+'</label><input id="studio-'+k+'" data-studio="'+k+'" type="number" min="'+min+'" max="'+max+'" step="1" value="'+esc(c[k])+'" '+(locked?"disabled":"")+'>';
 const select=(k,label,opts)=>'<label for="studio-'+k+'">'+label+'</label><select id="studio-'+k+'" data-studio="'+k+'" '+(locked?"disabled":"")+'>'+opts.map(([v,t])=>'<option value="'+v+'" '+(String(c[k])===String(v)?"selected":"")+'>'+t+'</option>').join("")+'</select>';
 return head("Quick Simulation","Four simple controls for offline synthetic research.")+'<div class="bento">'+card("Simulation settings",field("maximum","Number of simulated events",1,10000)+select("model","Reference model",[["fixed","Fixed synthetic reference"],["fair","Fair coin reference"]])+field("loss","Virtual stop-loss (VU)",1,100)+ '<label for="studio-unit">Virtual amount per event</label><input id="studio-unit" type="number" value="1" readonly aria-describedby="studio-unit-note"><p id="studio-unit-note" class="small muted">Fixed unit for reproducible research.</p>'+btn(studioAdvanced?"Hide advanced settings":"Advanced settings","studio-advanced",false,!!locked)+(studioAdvanced?'<div class="sectiongap"><label for="studio-name">Experiment name</label><input id="studio-name" data-studio="name" maxlength="80" value="'+esc(c.name)+'" '+(locked?"disabled":"")+'>'+field("balance","Virtual starting balance",1,100000)+select("sample","Research sample budget",[[100,"100"],[1000,"1,000"],[10000,"10,000"],[100000,"100,000"],[1000000,"1,000,000"]])+field("drawdown","Drawdown ceiling",1,100000)+field("seed","Random seed",0,4294967295)+field("repetitions","Research repetitions",1,1000)+select("confidence","Confidence level",[[90,"90%"],[95,"95%"],[99,"99%"]])+note("Sample budget must cover maximum events × repetitions.")+'</div>':"")+note("Virtual units only. No wagering or progression strategies."),6)+card("Execution",'<div class="sectiongap">'+btn("Start","studio-start",true,!!locked)+btn(r?.status==="paused"?"Resume":"Pause","studio-pause",false,!locked)+btn("Stop","studio-stop",false,!locked)+'</div><label for="studio-progress">Research progress</label><progress id="studio-progress" max="'+(r?.config.repetitions||1)+'" value="'+(r?.completed||0)+'"></progress><p id="studio-status" role="status">'+esc(r?r.status+" · "+r.completed+"/"+r.config.repetitions:"Ready")+'</p><div class="chart"><canvas id="studio-chart" role="img" aria-label="Cumulative synthetic profit and loss in virtual units"></canvas></div><p class="small muted">Cumulative net across repetitions, excluding virtual balance resets.</p><div class="tablebox"><pre id="studio-output">'+esc(r?JSON.stringify(studioSummary(r),null,2):"No results")+'</pre></div>'+btn("Export experiment","studio-export",false,!r),6)+(studioAdvanced?card("Research presets",btn("Save configuration","studio-save",false,!!locked)+studioPresets.map((p,i)=>btn(p.name,"studio-load-"+i,false,!!locked)).join(""),12):"")+'</div>';
}
function studioChart(){const r=studioRun,c=$("studio-chart");if(!r||!c)return;const w=c.clientWidth,h=c.clientHeight;if(!w||!h)return;const d=Math.min(devicePixelRatio||1,2);c.width=w*d;c.height=h*d;const ctx=c.getContext("2d");ctx.scale(d,d);const pts=r.points;const low=Math.min(-1,...pts.map(p=>p.net)),high=Math.max(1,...pts.map(p=>p.net));const x=n=>48+n/Math.max(1,r.events)*(w-60),y=n=>12+(high-n)/(high-low)*(h-42);const style=getComputedStyle(document.documentElement);ctx.font="11px system-ui";ctx.fillStyle=style.getPropertyValue("--muted");ctx.strokeStyle=style.getPropertyValue("--border");for(const v of [low,0,high]){ctx.beginPath();ctx.moveTo(48,y(v));ctx.lineTo(w-12,y(v));ctx.stroke();ctx.fillText(v.toFixed(0),4,y(v)+4)}ctx.strokeStyle=style.getPropertyValue("--cyan");ctx.lineWidth=2;ctx.beginPath();pts.forEach((p,i)=>i?ctx.lineTo(x(p.event),y(p.net)):ctx.moveTo(x(p.event),y(p.net)));ctx.stroke();ctx.fillText("0",48,h-6);ctx.textAlign="right";ctx.fillText(String(r.events)+" events",w-12,h-6)}
function studioSummary(r){const n=r.completed,mean=n?r.sum/n:null,sd=n>1?Math.sqrt(Math.max(0,(r.squares-r.sum*r.sum/n)/(n-1))):null,z={90:1.645,95:1.96,99:2.576}[r.config.confidence];return {mode:"offline_random_walk",status:r.status,config:r.config,completed:n,events:r.events,cumulative_net:r.net,wins:r.wins,losses:r.events-r.wins,chart_points:r.points,mean_terminal_change:mean,approximate_interval:n>1?[mean-z*sd/Math.sqrt(n),mean+z*sd/Math.sqrt(n)]:null,interval_note:"Normal approximation across completed repetitions only; stopped samples are descriptive."}}
function studioTick(){
 const r=studioRun;if(!authenticated||!r||r.status!=="running")return;
 if(r.points.at(-1).event%r.stride!==0)r.points.pop();
 const c=r.config,p=c.model==="fair"?0.5:0.495;
 for(let i=0;i<2000&&r.completed<c.repetitions;i++){
  if(r.steps>=c.maximum||r.balance-1<c.balance-c.loss||r.peak-r.balance+1>c.drawdown||r.balance<1){
   const change=r.balance-c.balance;r.sum+=change;r.squares+=change*change;r.completed++;r.steps=0;r.balance=r.peak=r.previousBalance=c.balance;continue;
  }
  r.seed=(Math.imul(1664525,r.seed)+1013904223)>>>0;r.balance+=r.seed/4294967296<p?1:-1;r.peak=Math.max(r.peak,r.balance);r.steps++;r.events++;r.net+=r.balance>r.previousBalance?1:-1;r.wins+=(r.balance>r.previousBalance?1:0);r.previousBalance=r.balance;if(r.events%r.stride===0)r.points.push({event:r.events,net:r.net});
 }
 if(r.completed===c.repetitions)r.status="complete";
 if(r.points.at(-1).event!==r.events){if(r.points.at(-1).event%r.stride!==0)r.points.pop();r.points.push({event:r.events,net:r.net})}
 if(route==="studio"){const el=$("studio-progress");if(el)el.value=r.completed;if($("studio-status"))$("studio-status").textContent=r.status+" · "+r.completed+"/"+c.repetitions;if($("studio-output"))$("studio-output").textContent=JSON.stringify(studioSummary(r),null,2);studioChart();if(r.status==="complete")render()}
 if(r.status==="running")studioTimer=setTimeout(studioTick,0);
}
document.addEventListener("input",e=>{const k=e.target.dataset.studio;if(k&&Object.hasOwn(studioConfig,k))studioConfig[k]=["name","model"].includes(k)?e.target.value:Number(e.target.value)});
document.addEventListener("click",e=>{const a=e.target.closest("button")?.dataset.action;if(!authenticated||!a?.startsWith("studio-"))return;try{
 if(a==="studio-advanced"){studioAdvanced=!studioAdvanced;render()}
 if(a==="studio-start"){if(studioRun&&["running","paused"].includes(studioRun.status))return;const c=studioValidate(studioAdvanced?studioConfig:{...studioDefaults,maximum:studioConfig.maximum,model:studioConfig.model,loss:studioConfig.loss,drawdown:studioConfig.loss,repetitions:1,sample:10000});studioRun={config:c,status:"running",seed:c.seed,completed:0,events:0,steps:0,balance:c.balance,peak:c.balance,sum:0,squares:0,net:0,wins:0,previousBalance:c.balance,stride:Math.max(1,Math.ceil(c.sample/500)),points:[{event:0,net:0}]};render();studioTimer=setTimeout(studioTick,0)}
 if(a==="studio-pause"&&studioRun){clearTimeout(studioTimer);if(studioRun.status==="running")studioRun.status="paused";else if(studioRun.status==="paused"){studioRun.status="running";studioTimer=setTimeout(studioTick,0)}render()}
 if(a==="studio-stop"&&studioRun){clearTimeout(studioTimer);studioRun.status="stopped";render()}
 if(a==="studio-save"){if(studioPresets.length>=10)studioPresets.shift();studioPresets.push(studioValidate(studioConfig));render()}
 if(a.startsWith("studio-load-")){const p=studioPresets[Number(a.slice(12))];if(p){studioConfig={...p};render()}}
 if(a==="studio-export"&&studioRun)exportData(studioSummary(studioRun),"gork-studio.json");
 }catch(err){notify(err.message)}});

const studioRenderer=studioPage;
const renderers={studio:studioRenderer,dashboard,simulation,fairness,history:historyPage,audit,settings,login,analysts,researchv3};
document.addEventListener("change",e=>{if(e.target.id==="analyst-mode")analystMode=e.target.value});
document.addEventListener("input",e=>{if(e.target.id==="analyst-editor")draft=e.target.value});
function textExport(ext){const url=URL.createObjectURL(new Blob([draft],{type:"text/plain;charset=utf-8"}));const a=document.createElement("a");a.href=url;a.download="gork-analysis."+ext;a.click();setTimeout(()=>URL.revokeObjectURL(url),1000)}
document.addEventListener("click",async e=>{const a=e.target.closest("button")?.dataset.action;if(!authenticated||!a?.startsWith("analyst-"))return;
if(a==="analyst-generate")job("/api/v1/analysts",{mode:analystMode},r=>{original=draft=r.text});
if(a==="analyst-copy"){try{await navigator.clipboard.writeText(draft);notify("Copied analysis.")}catch{const editor=$("analyst-editor");editor.focus();editor.select();notify("Text selected. Use your device copy command.")}}
if(a==="analyst-save"){if(versions.length>=20)versions.shift();versions.push(draft);render()}
if(a==="analyst-restore"){draft=original;render()}
if(a==="analyst-clear"){draft="";render()}
if(a==="analyst-txt")textExport("txt");
if(a==="analyst-md")textExport("md");
if(a==="analyst-json")exportData({text:draft,mode:analystMode},"gork-analysis.json");
if(a.startsWith("analyst-version-")){draft=versions[Number(a.slice("analyst-version-".length))]??draft;render()}
});
function render(){nav();$("view").innerHTML=renderers[route]()+'<p class="footerline">GORK · Offline research · Virtual units only</p>';requestAnimationFrame(()=>{drawCharts();studioChart();drawV4Charts()})}
function resetData(){clearTimeout(v4Timer);v4Timer=null;v4Epoch++;v4Busy=false;v4Selected="";v4Plot=v4Record=v4Range=null;v4Cursor=0;v4Job=v4Status=v4Report=null;v4History=[];studioReset();v3Result=null;historicalPreview=labResult=apiDiagnostics=null;draft=original="";versions=[];latest=baseline=verified=null;records=[];recordId=0;filter="all";query=""}
function expire(){version++;csrf="";authenticated=false;busy=false;resetData();go("login")}
async function requestJSON(path,options={}){const response=await fetch(path,{credentials:"same-origin",cache:"no-store",...options});let data;try{data=await response.json()}catch{throw Error("Invalid server response")};if(response.status===401&&path!=="/login"){expire();throw Error("Session expired. Sign in again.")}if(!response.ok)throw Error(data.error||"Request failed ("+response.status+")");return data}
function post(path,body){return requestJSON(path,{method:"POST",headers:{"Content-Type":"application/json","X-CSRF-Token":csrf},body:JSON.stringify(body)})}
async function job(path,body,done){if(busy)return;busy=true;const ticket=++version;render();try{const data=await post(path,body);if(ticket!==version)return;done(data);notify("Research complete.")}catch(e){notify(e.message)}finally{if(ticket===version){busy=false;render()}}}
async function signIn(form){if(busy)return;const body=Object.fromEntries(new FormData(form));form.reset();busy=true;render();try{const data=await post("/login",body);csrf=data.csrf;authenticated=true;resetData();go("dashboard");notify("Signed in.")}catch(e){notify(e.message)}finally{busy=false;render()}}
async function signOut(){if(busy)return;busy=true;render();try{await post("/logout",{});expire();notify("Signed out.")}catch(e){notify(e.message)}finally{busy=false;render()}}
function exportData(data,name){if(!authenticated||!data)return;const url=URL.createObjectURL(new Blob([JSON.stringify(data,null,2)],{type:"application/json"}));const a=document.createElement("a");a.href=url;a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);notify("Research report prepared.")}
document.addEventListener("click",e=>{const b=e.target.closest("button");if(!b)return;if(b.dataset.nav){go(b.dataset.nav);return}if(b.dataset.themeSet){setTheme(b.dataset.themeSet);return}if(b.dataset.filter){filter=b.dataset.filter;render();return}const a=b.dataset.action;if(renderers[a]){go(a);return}if(["v3-record","v3-list","v3-benchmark"].includes(a)&&authenticated)job("/api/v1/research-v3",{action:a.slice(3)},d=>{v3Result=d});if(a==="v3-export"&&v3Result)exportData(v3Result,"gork-v3.json");if(a==="execution-lab")job("/api/v1/execution-lab",{},d=>{labResult=d});if(a==="api-diagnostics"&&authenticated&&!busy){const ticket=version;requestJSON("/api/v1/history/diagnostics").then(d=>{if(authenticated&&ticket===version){apiDiagnostics=d;render()}}).catch(e=>notify(e.message))}if(a==="run")job("/api/v1/legendary",{},d=>{latest=d;addRecord("Simulation","Legendary fixed study","Computed locally",d)});if(a==="baseline")job("/api/v1/risk",{},d=>{baseline=d;addRecord("Simulation","Fixed baseline","Computed locally",d)});if(a==="fixture")for(const [k,v] of Object.entries(fixture))$(k).value=v;if(a==="export-latest")exportData(latest,"gork-legendary-research.json");if(a==="export-history")exportData({mode:"synthetic_offline",records},"gork-research-history.json");if(a==="logout")signOut();if(a==="reset"&&confirm("Clear temporary research records?")){resetData();render();notify("Session records cleared.")}
});
document.addEventListener("submit",e=>{e.preventDefault();if(["v3-form","v3-compare"].includes(e.target.id)&&authenticated){const d=Object.fromEntries(new FormData(e.target));d.action=e.target.id==="v3-form"?"get":"compare";job("/api/v1/research-v3",d,r=>{v3Result=r})}if(e.target.id==="login-form")signIn(e.target);if(e.target.id==="preview-form"){const d=Object.fromEntries(new FormData(e.target));job("/api/v1/history/preview",d,r=>{historicalPreview=r})}if(e.target.id==="history-form"){const d=Object.fromEntries(new FormData(e.target));d.nonce=Number(d.nonce);d.recorded_cents=Number(d.recorded_cents);job("/api/v1/history/verify",d,r=>{verified=r;addRecord("Integrity","Completed record comparison",r.status,r)})}});
document.addEventListener("input",e=>{if(e.target.id==="search"){query=e.target.value;$("historytable").innerHTML=historyTable()}});
$("themeQuick").onclick=()=>setTheme(document.documentElement.dataset.theme==="dark"?"light":"dark");$("profile").onclick=()=>go("login");media.addEventListener("change",()=>{if(theme==="system")setTheme("system")});
function histogram(r){const bins=[0,0,0,0,0];r.drawdown_samples.forEach(v=>bins[Math.min(4,Math.floor(v/5))]++);return bins}
function plot(id,labels,values,integer=false){const c=$(id);if(!c)return;const w=c.clientWidth,h=c.clientHeight;if(!w||!h)return;const dpr=Math.min(devicePixelRatio||1,2);c.width=w*dpr;c.height=h*dpr;const ctx=c.getContext("2d");ctx.scale(dpr,dpr);const style=getComputedStyle(document.documentElement),color=k=>style.getPropertyValue(k).trim();const l=44,right=w-10,b=h-30,t=17,low=Math.min(0,...values),high=Math.max(1,...values),y=v=>t+(high-v)/(high-low)*(b-t);ctx.font="12px system-ui";ctx.fillStyle=color("--muted");ctx.textAlign="right";for(let i=0;i<=4;i++){const v=low+(high-low)*i/4;ctx.strokeStyle=color("--border");ctx.beginPath();ctx.moveTo(l,y(v));ctx.lineTo(right,y(v));ctx.stroke();ctx.fillText(integer?String(Math.round(v)):v.toFixed(1),l-5,y(v)+4)}const step=(right-l)/values.length;ctx.textAlign="center";values.forEach((v,i)=>{const x=l+i*step+step*.16;ctx.fillStyle=color(i%2?"--cyan":"--violet");ctx.fillRect(x,Math.min(y(v),y(0)),step*.68,Math.abs(y(v)-y(0)));ctx.fillStyle=color("--text");ctx.fillText(integer?String(v):v.toFixed(2),x+step*.34,Math.max(12,Math.min(b-5,y(v)-5)));ctx.fillStyle=color("--muted");ctx.fillText(labels[i],x+step*.34,h-7)})}
function drawCharts(){if(!latest)return;const v=[latest.mean_nominal_expected_loss,latest.mean_loss];plot("overviewChart",["Expected","Observed"],v);plot("lossChart",["Expected","Observed"],v);const bins=histogram(latest);plot("drawChart",["0–<5","5–<10","10–<15","15–<20","20+"],bins,true);if($("bins-text"))$("bins-text").textContent="Replications: "+bins.join(" · ")+" (ascending drawdown bins, VU)."}
window.addEventListener("resize",()=>{drawCharts();studioChart();drawV4Charts()});
setTheme(theme,false);render();
(async()=>{try{const data=await requestJSON("/api/v1/session");if(data.authenticated){csrf=data.csrf;authenticated=true;const requested=location.hash.slice(1);go(renderers[requested]&&requested!=="login"?requested:"dashboard")}}catch(e){notify(e.message)}})();
setInterval(async()=>{if(!authenticated||busy)return;const old=csrf;try{const d=await requestJSON("/api/v1/session");if(old===csrf&&(!d.authenticated||d.csrf!==old)){expire();notify("Session expired. Sign in again.")}}catch(e){if(old===csrf){expire();notify("Local session unavailable.")}}},30000);
