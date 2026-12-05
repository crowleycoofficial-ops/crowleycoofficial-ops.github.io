const lang=location.hash==='#en'?'en':'fr',fr=lang==='fr',tr=(a,b)=>fr?a:b;
document.documentElement.lang=lang;
const expanded=document.documentElement.dataset.edition==='expanded';
const $=id=>document.getElementById(id);
function el(tag,text){const n=document.createElement(tag);n.textContent=text;return n;}
function put(id,t){$(id).textContent=t;}
put('intro',tr('Recherche sourcée dans 12 notes pédagogiques. Qwen est facultatif : il peut proposer un ordre de lecture, mais ne rédige ni faits ni citations.','Source-based search in 12 educational notes. Qwen is optional: it may propose a reading order, but does not write facts or citations.'));
put('label',tr('Question scientifique','Scientific question'));put('ask',tr('Chercher','Search'));
put('load',tr('Activer Qwen (facultatif, environ 520 Mo)','Activate Qwen (optional, about 520 MB)'));
put('rank',tr('Tester le classement neuronal','Test neural ranking'));put('stop',tr('Arrêter Qwen','Stop Qwen'));
put('back',tr('Retour à OCULUS','Back to OCULUS'));$('back').href='../'+lang+'/';$('persona').href='../cognitio/#'+lang;
if(expanded)put('intro',tr('18 notes scientifiques sélectionnées et 54 passages bilingues, avec relations sourcées. Le classement neuronal reste réservé au corpus de référence.','18 selected scientific notes and 54 bilingual passages with sourced relationships. Neural ranking remains restricted to the reference corpus.'));
if($('expansion'))$('expansion').href='../expansio/#'+lang;
let cards,graph,prepared=null,current=null,worker=null,ready=false,busy=false,epoch=0,timer;
async function verified(file,manifest){
 const [a,b]=await Promise.all([fetch(file),fetch(manifest)]);if(!a.ok||!b.ok)throw Error('HTTP');
 const bytes=await a.arrayBuffer(),m=await b.json();
 const sha=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes)),v=>v.toString(16).padStart(2,'0')).join('');
 if(m.sha256!==sha||m.bytes!==bytes.byteLength)throw Error('Integrity');
 return {data:JSON.parse(new TextDecoder('utf-8',{fatal:true}).decode(bytes)),sha,m};
}
function cite(c){const a=el('a',c.id+' · '+tr('Lire la source','Read source'));a.href='../'+lang+'/'+c.path;return a;}
function render(result){
 const out=$('results');out.replaceChildren();
 if(result.status==='abstain'){out.append(el('p',tr('Aucun passage suffisamment pertinent. Impossible de conclure à partir de ce fonds.','No sufficiently relevant excerpt. No conclusion can be drawn from this collection.')));return;}
 out.append(el('h2',tr('Éléments documentaires','Documentary evidence')));
 for(const c of result.evidence){
  const n=el('article','');n.append(el('h3',c.title[lang]+' / '+c.heading[lang]),el('blockquote',c.text[lang]),cite(c),el('p',c.date+' · v'+c.version+' · '+tr('Synthèse éditoriale ; calcul fictif reproduit.','Editorial synthesis; reproduced synthetic calculation.')),el('p',tr('Limites : ','Limitations: ')+c.limits[lang]));out.append(n);
 }
 if(result.relations.length){
  out.append(el('h2',tr('Relations conceptuelles éditoriales','Curated conceptual relations')));
  for(const e of result.relations){const n=el('article','');n.append(el('p',e.statement[lang]),cite(e.source),el('p',tr('Limites : ','Limitations: ')+e.source.limits[lang]));out.append(n);}
 }
}
function controls(){
 $('load').disabled=expanded||!cards||!!worker;$('stop').disabled=!worker;
 $('rank').disabled=!ready||busy||current?.status!=='evidence'||current.evidence.length<2;
}
function stop(msg){
 clearTimeout(timer);worker?.terminate();worker=null;ready=false;busy=false;controls();
 put('neural',msg||tr('Qwen arrêté. Les documents restent accessibles.','Qwen stopped. Documents remain accessible.'));
}
(async()=>{
 try{
  const [m,g]=await Promise.all(expanded?[verified('memory/cards.json','memory/manifest.json'),verified('graph/graph.json','graph/manifest.json')]:[verified('../memoria/cards.json','../memoria/manifest.json'),verified('../semantica/graph.json','../semantica/manifest.json')]);
  if(m.m.schema!==(expanded?'oculus.memoria.manifest.v2':'oculus.memoria.manifest.v1')||g.m.schema!=='oculus.semantica.manifest.v1'||g.data.memoria_sha256!==m.sha||g.m.memoria_sha256!==m.sha)throw Error('Version mismatch');
  cards=Memoria.validate(m.data);graph=Semantica.validate(g.data,cards);prepared=Memoria.prepare(cards,lang);
  $('ask').disabled=false;put('status',tr('Sources et graphe vérifiés. Recherche locale prête.','Verified sources and graph. Local search ready.'));controls();
 }catch{put('status',tr('Sources non vérifiées : recherche désactivée.','Sources not verified: search disabled.'));}
})();
$('search').addEventListener('submit',e=>{e.preventDefault();if(!prepared||!cards||!graph)return;epoch++;current=Synthesis.compose(cards,graph,$('query').value,lang,prepared);render(current);controls();});
$('load').addEventListener('click',()=>{
 if(expanded||worker||!cards)return;
 try{
  worker=new Worker('../cognitio/synthesis-worker.js',{type:'module'});const active=worker;
  put('neural',tr('Chargement du modèle…','Loading model…'));
  worker.onmessage=({data:d})=>{
   if(worker!==active)return;
   if(d.type==='progress'){put('neural',Math.round(d.value)+' %');return;}
   if(d.type==='ready'){clearTimeout(timer);ready=true;controls();put('neural',tr('Qwen prêt. Classement expérimental.','Qwen ready. Experimental ranking.'));return;}
   if(d.type==='error'){stop(tr('Modèle indisponible : ','Model unavailable: ')+d.message);return;}
   if(d.type==='rank'){clearTimeout(timer);busy=false;
    if(d.epoch===epoch&&current){const next=Synthesis.select(current,d.raw);current=next.result;render(current);put('neural',next.accepted?tr('Ordre de lecture proposé par Qwen ; pertinence non certifiée.','Reading order proposed by Qwen; relevance not certified.'):tr('Proposition rejetée ; ordre documentaire conservé.','Proposal rejected; documentary order retained.'));}
    controls();
   }
  };
  worker.onerror=()=>stop(tr('Erreur du moteur neuronal.','Neural runtime error.'));
  worker.postMessage({type:'load'});controls();timer=setTimeout(()=>stop(tr('Chargement trop long.','Loading timed out.')),300000);
 }catch(e){stop(e.message);}
});
$('rank').addEventListener('click',()=>{
 if(expanded||!worker||!ready||busy||current?.status!=='evidence')return;
 busy=true;controls();put('neural',tr('Classement local…','Local ranking…'));
 // Only IDs of already verified educational excerpts; no free-form user prompt.
 worker.postMessage({type:'rank',lang,ids:current.evidence.map(c=>c.id),epoch});
 timer=setTimeout(()=>stop(tr('Calcul trop long.','Inference timed out.')),90000);
});
$('stop').addEventListener('click',()=>stop());window.addEventListener('pagehide',()=>stop());
