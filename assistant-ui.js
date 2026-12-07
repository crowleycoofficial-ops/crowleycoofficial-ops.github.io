/* Browser interface; all questions and results remain in memory. */
(async function(){
'use strict';
const el=document.querySelector('[data-assistant]');if(!el)return;
const fr=document.documentElement.lang==='fr',lang=fr?'fr':'en';
const $=s=>el.querySelector(s), form=$('[data-assistant-form]'), q=$('textarea'), kind=$('[data-assistant-kind]'), out=$('[data-assistant-results]'), state=$('[data-assistant-state]'), submit=$('button[type="submit"]'), exp=$('[data-assistant-export]');
const tr=(a,b)=>fr?a:b;
let index=null,history=[],manifestData,proofPromise;
const proof=globalThis.OculusProof;
function highlightExcerpt(node,excerpt,span){
 const f=span?.focus,begin=f&&f.start-span.start,end=f&&f.end-span.start;
 if(!f||!Number.isInteger(begin)||!Number.isInteger(end)||begin<0||end>excerpt.length||begin>=end){node.textContent=excerpt;return;}
 const mark=document.createElement('mark');mark.textContent=excerpt.slice(begin,end);
 node.append(document.createTextNode(excerpt.slice(0,begin)),mark,document.createTextNode(excerpt.slice(end)));
}
function node(tag,text,cls){const n=document.createElement(tag);if(text!==undefined)n.textContent=text;if(cls)n.className=cls;return n;}
function anchor(text,url){const a=node('a',text);a.href=url;return a;}
function link(p){return new URL(p.route+'/'+(p.anchor?'#'+p.anchor:''),new URL(el.dataset.root,location.href)).href;}
try{
 const [corpus,manifest]=await Promise.all([fetch(el.dataset.corpus,{credentials:'same-origin',cache:'no-cache'}),fetch(el.dataset.manifest,{credentials:'same-origin',cache:'no-cache'})]);
 if(!corpus.ok||!manifest.ok)throw Error('HTTP');
 const bytes=await corpus.arrayBuffer(),m=await manifest.json(),record=m.files.find(x=>x.path==='assistant-corpus.json');
 if(!record||record.bytes!==bytes.byteLength||!globalThis.crypto?.subtle)throw Error('Integrity metadata unavailable');
 const digest=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes)),b=>b.toString(16).padStart(2,'0')).join('');
 if(digest!==record.sha256)throw Error('Integrity mismatch');
 const payload=JSON.parse(new TextDecoder('utf-8',{fatal:true}).decode(bytes));
 manifestData=m;
 index=LFDocumentary.createIndex(payload,lang);
 state.textContent=index.docs.length+tr(' passages · intégrité vérifiée',' passages · integrity checked');
 submit.disabled=false;
}catch(e){state.textContent=tr('Corpus indisponible ou contrôle d’intégrité échoué.','Corpus unavailable or integrity check failed.');return;}
async function answer(question){
 if(proof?.match(question)){
  const data=await (proofPromise??(proofPromise=proof.load(manifestData,new URL(el.dataset.manifest,location.href)).catch(()=>null)));
  const r=proof.answer(question,lang,data),turn=node('section',undefined,'assistant-turn');
  turn.append(node('h2',question,'assistant-question'),node('p',r.text));
  for(const a of r.links)turn.append(anchor(a.title,new URL(a.path,new URL(el.dataset.root,location.href)).href));
  out.prepend(turn);history.push({question,status:r.proofLevel,results:[],qualification:r.text});exp.hidden=false;return;
 }
 const result=LFDocumentary.search(index,question,kind.value,4);
 if(proof?.blocked(result.results.map(r=>r.p))){result.results=[];result.status='no-match';}
 const turn=node('section',undefined,'assistant-turn');
 turn.append(node('h2',question,'assistant-question'));
 const labels={empty:tr('Précisez le sujet de votre question.','Please specify the subject of your question.'),'no-match':tr('Aucun passage suffisamment pertinent trouvé. Le corpus ne permet pas de répondre à cette question.','No sufficiently relevant passage found. The corpus cannot answer this question.'),partial:tr('Correspondances partielles : ces extraits ne constituent pas une réponse complète.','Partial matches: these excerpts do not constitute a complete answer.'),matched:tr('Passages pertinents du corpus public :','Relevant passages from the public corpus:')};
 turn.append(node('p',labels[result.status]));
 const exportItems=[];
 result.results.forEach((r,i)=>{
  const p=r.p,card=node('article',undefined,'assistant-evidence'),label='['+(i+1)+'] '+p.title[lang];
  card.append(node('span',p.context?.[lang]||p.kind,'kicker'));
  card.append(node('h3',label));
  if(p.status)card.append(node('p',p.status[lang]+' · '+tr('Statut déclaré / éditorial','Reported / editorial status'),'research-status'));
  const quote=node('blockquote');highlightExcerpt(quote,r.excerpt,r.span);card.append(quote);
  card.append(anchor(tr('Lire la section originale','Read original section')+' ↗',link(p)));
  if(p.sources.length){
   const details=node('details'),summary=node('summary',tr('Sources associées au dossier','Sources associated with the dossier')),list=node('ul');
   for(const s of p.sources){const li=node('li');li.append(anchor(s.title,s.url));list.append(li);}
   details.append(summary,list);card.append(details);
  }else card.append(node('p',tr('Notice du portail ; aucune source externe associée.','Portal record; no associated external source.'),'muted'));
  turn.append(card);
  exportItems.push({id:p.id,span:r.span,title:p.title[lang],excerpt:r.excerpt,url:link(p),sources:p.sources,status:p.status});
 });
 out.prepend(turn);
 history.push({question,status:result.status,results:exportItems});exp.hidden=false;
}
form.addEventListener('submit',e=>{e.preventDefault();const question=q.value.trim();if(!question)return;answer(question);});
for(const button of el.querySelectorAll('[data-example]'))button.addEventListener('click',()=>{q.value=button.dataset.example;kind.value='';form.requestSubmit();});
$('[data-assistant-clear]').addEventListener('click',()=>{q.value='';kind.value='';history=[];out.replaceChildren();exp.hidden=true;q.focus();});
exp.addEventListener('click',()=>{const blob=new Blob([JSON.stringify({mode:'extractive',language:lang,turns:history},null,2)],{type:'application/json'}),url=URL.createObjectURL(blob),a=node('a');a.href=url;a.download='lux-ferox-documentary-session.json';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);});
})();
