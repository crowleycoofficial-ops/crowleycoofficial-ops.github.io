const lang=location.hash==='#en'?'en':'fr',fr=lang==='fr',tr=(a,b)=>fr?a:b;
document.documentElement.lang=lang;
const $=id=>document.getElementById(id);
function el(tag,t){const e=document.createElement(tag);e.textContent=t;return e;}
$('intro').textContent=tr('La provenance, la lecture, les corrections et la reproductibilité sont des dimensions distinctes. Aucun score universel de vérité.','Provenance, access, corrections and reproducibility are separate dimensions. No universal truth score.');
$('back').href='../expansio/#'+lang;
const labels={'editorial-synthesis':['Synthèse éditoriale','Editorial synthesis'],'aggregate-metadata':['Métadonnées agrégées','Aggregate metadata'],'excerpt-examined':['Extrait examiné','Excerpt examined'],'metadata-only':['Métadonnées seules','Metadata only'],'unknown':['Inconnu','Unknown'],'synthetic-reproduced':['Calcul fictif reproduit','Synthetic calculation reproduced'],'not-assessed':['Non évalué','Not assessed'],'educational-reference':['Référence pédagogique','Educational reference'],'review-required':['Examen nécessaire','Review required']};
const val=k=>labels[k]?.[fr?0:1]??k;
async function verified(file,manifest){
 const [a,b]=await Promise.all([fetch(file),fetch(manifest)]);if(!a.ok||!b.ok)throw Error('HTTP');
 const bytes=await a.arrayBuffer(),m=await b.json();
 const sha=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes)),v=>v.toString(16).padStart(2,'0')).join('');
 if(m.sha256!==sha||m.bytes!==bytes.byteLength)throw Error('integrity');
 return {data:JSON.parse(new TextDecoder('utf-8',{fatal:true}).decode(bytes)),m,sha};
}
(async()=>{
 try{
 const [r,m,x]=await Promise.all([verified('report.json','manifest.json'),verified('../expansio/memory/cards.json','../expansio/memory/manifest.json'),verified('../convergentia/exchange.json','../convergentia/manifest.json')]);
 const d=r.data;
 if(r.m.schema!=='oculus.critica.manifest.v1'||d.schema!=='oculus.critica.v1'||d.promotion!=='none'||d.inputs.memory_sha256!==m.sha||d.inputs.exchange_sha256!==x.sha||r.m.inputs.memory_sha256!==m.sha||r.m.inputs.exchange_sha256!==x.sha||d.documents.length!==18||d.collectors.length!==10)throw Error('contract');
 $('status').textContent=tr('Rapport vérifié : 18 notes, 54 passages, 73 notices non expertisées.','Verified report: 18 notes, 54 passages, 73 records not individually reviewed.');
 const out=$('results');out.append(el('h2',tr('Notes pédagogiques','Educational notes')));
 for(const v of d.documents){
  const block=el('details','');block.append(el('summary',v.id+' · '+v.title[lang]));
  const fields=[['kind','Nature','Kind'],['access','Accès','Access'],['review','Évaluation par les pairs','Peer review'],['correction','Corrections / rétractation','Corrections / retraction'],['reproduction','Reproduction','Reproduction'],['contradiction','Contradictions','Contradictions'],['disposition','Statut','Disposition']];
  const ul=el('ul','');for(const [k,f,e] of fields)ul.append(el('li',tr(f,e)+' : '+val(v[k])));
  block.append(ul,el('p',tr('Limites : ','Limits: ')+v.limits[lang]));
  out.append(block);
 }
 out.append(el('h2',tr('Collecte MINERS','MINERS collection')));
 for(const v of d.collectors)out.append(el('p',v.id+' · '+v.source_total+' · '+v.collection_status+' · '+val(v.disposition)));
 out.append(el('p',tr('Aucune publication externe expertisée intégralement, aucun contrôle de rétractation en direct, aucune mesure physique vérifiée.','No external publication fully reviewed, no live retraction checks, no physical measurements verified.')));
 }catch{$('status').textContent=tr('Qualification indisponible ou intégrité non vérifiée.','Qualification unavailable or integrity not verified.');}
})();