(()=>{"use strict";
const SOURCE="https://raw.githubusercontent.com/crowleycoofficial-ops/crowleycoofficial-ops.github.io/observatorium-memory/speculum.json";
const fr=document.documentElement.lang==="fr", t=(a,b)=>fr?a:b;
const el=id=>document.getElementById(id);
const n=v=>Number.isSafeInteger(v)&&v>=0;
const day=v=>typeof v==="string"&&/^\d{4}-\d{2}-\d{2}$/.test(v)&&Number.isFinite(Date.parse(v))&&new Date(v).toISOString().slice(0,10)===v;
const hash=v=>typeof v==="string"&&/^[a-f0-9]{64}$/.test(v);
const fmt=v=>v.toLocaleString(fr?"fr-FR":"en-GB");
const topics={"materials":t("Matériaux","Materials"),"energy":t("Énergie","Energy"),"metrology":t("Métrologie","Metrology"),"civil-robotics":t("Robotique industrielle","Manufacturing robotics"),"biomedical":t("Épidémiologie","Epidemiology")};
const state=s=>({ok:t("Réponse exploitable","Usable response"),partial:t("Partiel","Partial"),error:t("Échec","Failed"),degraded:t("Dégradé","Degraded")})[s]||t("Inconnu","Unknown");
function check(x){
 if(!x||x.schema!=="observatorium.speculum.v1"||x.scope!=="civil_scientific_metadata"||x.publication_state!=="not_reviewed"||x.archive_replay!=="passed_at_generation"||!hash(x.index_sha256)||!hash(x.snapshot_sha256))throw Error("contract");
 for(const k of ["seed_document_ids","archive_days","capacity_days","document_ids","references_requiring_review","documents_with_notice_flags","identity_conflict_count"])if(!n(x[k]))throw Error("count");
 if(x.capacity_days!==366||x.archive_days>x.capacity_days||!Array.isArray(x.history)||x.history.length!==x.archive_days||!Array.isArray(x.latest_reports)||!Number.isFinite(Date.parse(x.generated_at)))throw Error("history");
 let prior=x.seed_document_ids,last=null;
 for(const r of x.history){
  if(!day(r.day)||(last&&r.day<=last)||!["ok","degraded"].includes(r.status)||!["records","new_ids","repeated_notices","cumulative_ids"].every(k=>n(r[k]))||r.records>150||r.new_ids+r.repeated_notices!==r.records||r.cumulative_ids!==prior+r.new_ids)throw Error("series");
  prior=r.cumulative_ids;last=r.day;
 }
 if(x.last_day!==last||prior!==x.document_ids||x.references_requiring_review!==x.document_ids||x.documents_with_notice_flags>x.document_ids)throw Error("total");
 const pairs=new Set();
 if(x.latest_reports.length!==(last?15:0))throw Error("reports");
 for(const r of x.latest_reports){
  const k=r.topic+":"+r.source;
  if(!Object.hasOwn(topics,r.topic)||!["crossref","zenodo","europe-pmc"].includes(r.source)||pairs.has(k)||!["ok","partial","error"].includes(r.status)||!n(r.records)||r.records>10||!Number.isFinite(Date.parse(r.retrieved_at)))throw Error("source");
  pairs.add(k);
 }
 if(last&&(x.latest_reports.reduce((a,r)=>a+r.records,0)!==x.history.at(-1).records||(x.latest_reports.every(r=>r.status==="ok"&&r.records>0)?"ok":"degraded")!==x.history.at(-1).status))throw Error("latest counts");
 return x;
}
function row(parent,values){
 const tr=document.createElement("tr");for(const v of values){const td=document.createElement("td");td.textContent=v;tr.append(td)}parent.append(tr);
}
function graph(history){
 const svg=el("speculum-graph"),ns="http://www.w3.org/2000/svg";
 svg.replaceChildren();
 if(!history.length)return;
 const rows=history.slice(-30),max=Math.max(1,...rows.map(r=>r.cumulative_ids));
 const x=i=>36+(rows.length===1?260:i*520/(rows.length-1)),y=v=>150-v*120/max;
 const make=(tag,attrs,text)=>{const a=document.createElementNS(ns,tag);for(const [k,v] of Object.entries(attrs))a.setAttribute(k,v);if(text)a.textContent=text;svg.append(a);return a};
 make("path",{d:"M36 15 V150 H556",stroke:"currentColor",fill:"none",opacity:".5"});
 make("text",{x:4,y:26,fill:"currentColor","font-size":11},fmt(max));
 make("text",{x:4,y:150,fill:"currentColor","font-size":11},"0");
 make("polyline",{points:rows.map((r,i)=>x(i)+","+y(r.cumulative_ids)).join(" "),stroke:"#b99a58","stroke-width":3,fill:"none"});
 rows.forEach((r,i)=>make("circle",{cx:x(i),cy:y(r.cumulative_ids),r:3,fill:"#b99a58"}));
 make("text",{x:36,y:173,fill:"currentColor","font-size":11},rows[0].day);
 if(rows.length>1)make("text",{x:556,y:173,"text-anchor":"end",fill:"currentColor","font-size":11},rows.at(-1).day);
}
function render(x){
 const last=x.history.at(-1), age=last?(Date.now()-Date.parse(last.day+"T00:00:00Z"))/86400000:null;
 const health=!last?t("Mémoire initialisée, aucun cycle","Memory initialized, no cycle"):age<0?t("Date incohérente","Inconsistent date"):age>2?t("Données anciennes : vérifier les exécutions","Stale data: check workflow runs"):state(last.status);
 el("speculum-status").textContent=health;
 el("speculum-date").textContent=x.last_day||"—";
 el("speculum-total").textContent=fmt(x.document_ids);
 el("speculum-records").textContent=last?fmt(last.records):"—";
 el("speculum-new").textContent=last?fmt(last.new_ids):"—";
 el("speculum-repeated").textContent=last?fmt(last.repeated_notices):"—";
 el("speculum-review").textContent=fmt(x.references_requiring_review);
 el("speculum-notices").textContent=fmt(x.documents_with_notice_flags);
 el("speculum-conflicts").textContent=fmt(x.identity_conflict_count);
 el("speculum-capacity").textContent=fmt(x.archive_days)+" / "+fmt(x.capacity_days);
 el("speculum-meter").value=x.archive_days;
 el("speculum-hash").textContent=x.index_sha256;
 el("speculum-generated").textContent=x.generated_at;
 const tbody=el("speculum-sources"),hist=el("speculum-history");tbody.replaceChildren();hist.replaceChildren();
 x.latest_reports.forEach(r=>row(tbody,[topics[r.topic],r.source,state(r.status),fmt(r.records),r.retrieved_at]));
 x.history.slice(-30).reverse().forEach(r=>row(hist,[r.day,fmt(r.records),fmt(r.new_ids),fmt(r.repeated_notices),fmt(r.cumulative_ids),state(r.status)]));
 graph(x.history);
 el("speculum-data").hidden=false;
}
async function refresh(){
 el("speculum-data").hidden=true;el("speculum-status").textContent=t("Lecture de la mémoire…","Reading memory…");
 const controller=new AbortController(),timeout=setTimeout(()=>controller.abort(),10000);
 try{
  const response=await fetch(SOURCE,{cache:"no-store",signal:controller.signal,credentials:"omit",referrerPolicy:"no-referrer"});
  if(!response.ok)throw Error("HTTP "+response.status);
  const raw=await response.text();if(raw.length>1000000)throw Error("size");
  render(check(JSON.parse(raw)));
 }catch(e){el("speculum-status").textContent=t("Instantané indisponible ou invalide. Aucun compteur confirmé.","Snapshot unavailable or invalid. No confirmed counters.");}
 finally{clearTimeout(timeout);}
}
el("speculum-refresh").addEventListener("click",refresh);refresh();
})();