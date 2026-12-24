"use strict";
let csrf = "";
const out = document.getElementById("result");
const login = document.getElementById("login");
function enable(active) {
  if (!active) clearLegend();
  for (const id of ["risk","verify","logout","legendary"]) document.getElementById(id).disabled = !active;
}
async function post(path, body) {
  const r = await fetch(path,{method:"POST",headers:{"Content-Type":"application/json","X-CSRF-Token":csrf},body:JSON.stringify(body)});
  const data = await r.json();
  if (!r.ok) throw new Error(data.error || "Request failed");
  return data;
}
async function action(fn) {
  try { out.textContent = JSON.stringify(await fn(),null,2); }
  catch(e) { out.textContent = e.message; }
}
login.addEventListener("submit", e => {
  e.preventDefault();
  action(async () => {
    const data = Object.fromEntries(new FormData(login));
    login.reset();
    csrf = (await post("/login",data)).csrf;
    enable(true);
    return {status:"Signed in"};
  });
});
document.getElementById("risk").onclick = () => action(() => post("/api/v1/risk",{}));
document.getElementById("history").onsubmit = e => {
  e.preventDefault();
  action(() => post("/api/v1/history/verify",JSON.parse(new FormData(e.target).get("record"))));
};
document.getElementById("logout").onclick = () => action(async () => {
  await post("/logout",{}); csrf=""; enable(false); return {status:"Signed out"};
});

let latest=null;
const el=id=>document.getElementById(id);
function clearLegend(){
 latest=null;el("legend-export").disabled=true;el("legend-metrics").replaceChildren();
 el("legend-detail").textContent="";el("legend-status").textContent="";
 for(const id of ["loss-chart","draw-chart"]){const c=el(id);c.getContext("2d").clearRect(0,0,c.width,c.height);}
}
function chart(id,labels,values){
 const c=el(id),ctx=c.getContext("2d"),w=c.width,h=c.height;
 ctx.clearRect(0,0,w,h);
 const low=Math.min(0,...values),high=Math.max(1,...values),y=v=>20+(high-v)/(high-low)*(h-65);
 ctx.strokeStyle="#8790a5";ctx.beginPath();ctx.moveTo(35,y(0));ctx.lineTo(w-15,y(0));ctx.stroke();
 const step=(w-55)/values.length;ctx.font="14px system-ui";ctx.textAlign="center";
 values.forEach((v,i)=>{const x=40+i*step+step*.15;
 ctx.fillStyle=i%2?"#22b8cf":"#8b5cf6";ctx.fillRect(x,Math.min(y(v),y(0)),step*.7,Math.max(1,Math.abs(y(v)-y(0))));
 ctx.fillStyle=getComputedStyle(c).color;ctx.fillText(v.toFixed(2),x+step*.35,Math.max(14,Math.min(h-35,y(v)-5)));ctx.fillText(labels[i],x+step*.35,h-12);});
}
el("legendary").onclick=async()=>{
 clearLegend();el("legendary").disabled=true;el("legend-status").textContent="Running fixed study…";
 try{const token=csrf,r=await post("/api/v1/legendary",{});if(token!==csrf)return;latest=r;
 for(const [label,value] of [["Expected loss",r.mean_nominal_expected_loss.toFixed(2)+" VU"],["Observed loss",r.mean_loss.toFixed(2)+" VU"],["Mean peak drawdown",r.mean_peak_drawdown.toFixed(2)+" VU"],["Loss-limit stops",(100*r.loss_limit_stop_fraction).toFixed(1)+"%"],["Cap violations",String(r.loss_cap_violations)]]){
 const card=document.createElement("article"),title=document.createElement("small"),val=document.createElement("strong");title.textContent=label;val.textContent=value;card.append(title,val);el("legend-metrics").append(card);}
 chart("loss-chart",["Expected","Observed"],[r.mean_nominal_expected_loss,r.mean_loss]);
 const bins=[0,0,0,0,0];r.drawdown_samples.forEach(v=>bins[Math.min(4,Math.floor(v/5))]++);
 chart("draw-chart",["0–<5","5–<10","10–<15","15–<20","20+"],bins);
 el("legend-detail").textContent="95% stop interval: "+r.stop_interval_wilson_95.map(v=>(v*100).toFixed(1)+"%").join(" – ")+". Drawdown counts: "+bins.join(", ")+". "+r.caveat;
 el("legend-status").textContent=r.loss_cap_violations===0?"Study complete. No cap violations observed.":"Warning: cap violation detected.";el("legend-export").disabled=false;
 }catch(e){el("legend-status").textContent=e.message;}finally{el("legendary").disabled=!csrf;}
};
el("legend-export").onclick=()=>{if(!latest)return;const url=URL.createObjectURL(new Blob([JSON.stringify(latest,null,2)],{type:"application/json"}));const a=document.createElement("a");a.href=url;a.download="gork-legendary-research.json";a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);};
