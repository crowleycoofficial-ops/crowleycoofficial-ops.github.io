/* QUAESTIO — local, lazy lexical search. No query leaves the browser. */
(()=>{
'use strict';
const el=document.querySelector('[data-quaestio]');if(!el)return;
const form=el.querySelector('[data-quaestio-form]'),input=el.querySelector('#quaestio-query'),status=el.querySelector('[data-quaestio-status]'),list=el.querySelector('[data-quaestio-results]'),more=el.querySelector('[data-quaestio-more]'),clear=el.querySelector('[data-quaestio-clear]');
const root=new URL(el.dataset.root,document.baseURI),indexURL=new URL(el.dataset.index,document.baseURI);
if(root.origin!==location.origin||indexURL.origin!==location.origin)return;
const lang=document.documentElement.lang==='en'?'en':'fr',fr=lang==='fr';
const t=(a,b)=>fr?a:b;
const labels=fr?{page:'Page du portail',book:'Livre',publication:'Publication',history:'Histoire des métiers',museum:'Notice muséale',project:'Technologies',method:'Méthode',note:'Note éditoriale',substack:'Article Substack',profile:'Parcours',archive:'Archives publiques'}:{page:'Portal page',book:'Book',publication:'Publication',history:'Craft history',museum:'Museum record',project:'Technology',method:'Method',note:'Editorial note',substack:'Substack article',profile:'Background',archive:'Public archives'};
const normalize=s=>String(s||'').normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().replace(/œ/g,'oe').replace(/æ/g,'ae');
const words=s=>normalize(s).match(/[a-z0-9]+/g)||[];
const stop=new Set((fr?'a au aux de des du en et la le les un une d l sur pour par dans':'a an the and of to in on for by with at from').split(' '));
const terms=s=>[...new Set(words(s).filter(w=>!stop.has(w)))];
const routeOK=/^(?:[a-z0-9][a-z0-9_-]*(?:\/[a-z0-9][a-z0-9_-]*)*)?$/;
const anchorOK=/^[A-Za-z0-9_-]*$/;
const fields=['title','text','route','anchor','context','status','keywords','kind'];
let cache=null,pending=null,generation=0,hits=[],shown=0;
function state(name,message){el.dataset.quaestioState=name;status.textContent=message;}
function href(x){return new URL((x.route?x.route+'/':'./')+(x.anchor?'#'+x.anchor:''),root).href;}
function prepare(x){
 if(!x||!fields.every(k=>typeof x[k]==='string')||!x.title||!routeOK.test(x.route)||!anchorOK.test(x.anchor))throw Error('Invalid entry');
 const t=normalize(x.title),c=normalize(x.context),k=normalize(x.keywords),b=normalize(x.text),r=normalize(x.route);
 return {...x,t,c,k,b,r,hay:t+' '+c+' '+k+' '+b+' '+r};
}
async function load(){
 if(cache)return cache;
 if(!pending)pending=fetch(indexURL,{credentials:'same-origin',redirect:'error',cache:'default'})
 .then(r=>{if(!r.ok)throw Error('HTTP '+r.status);return r.json();})
 .then(p=>{if(p.schema!=='lf.quaestio.v1'||p.language!==lang||!Array.isArray(p.entries)||!p.entries.length||p.entries.length>50000)throw Error('Invalid index');cache=p.entries.map(prepare);return cache;})
 .finally(()=>{pending=null;});
 return pending;
}
function rank(rows,q,ts){
 const phrase=ts.join(' '), best=new Map();
 for(const x of rows){
  if(!ts.every(t=>x.hay.includes(t)))continue;
  let score=x.t===phrase?120:x.t.includes(phrase)?55:0;
  if(x.k.includes(phrase))score+=35;
  for(const t of ts){
   score+=x.t.includes(t)?16:0;
   score+=x.k.includes(t)?10:0;
   score+=x.c.includes(t)?5:0;
   score+=x.r.includes(t)?4:0;
   score+=x.b.includes(t)?2:0;
  }
  if(x.kind==='page')score+=1;
  const url=href(x),key=url,old=best.get(key);
  if(!old||score>old.score)best.set(key,{x,url,score});
 }
 return [...best.values()].sort((a,b)=>b.score-a.score||a.x.title.localeCompare(b.x.title,lang)||a.url.localeCompare(b.url));
}
function node(tag,text){const n=document.createElement(tag);if(text)n.textContent=text;return n;}
function resetResults(){hits=[];shown=0;list.replaceChildren();list.hidden=true;more.hidden=true;}
function display(){
 const end=Math.min(hits.length,shown+12);
 for(const {x,url} of hits.slice(shown,end)){
  const li=node('li'),a=node('a',x.title);a.href=url;
  li.append(node('small',labels[x.kind]||t('Passage documentaire','Documentary passage')),a);
  if(x.context&&x.context!==x.title)li.append(node('p',x.context));
  if(x.text)li.append(node('p',x.text.length>260?x.text.slice(0,260)+'…':x.text));
  if(x.status)li.append(node('small',x.status));
  list.append(li);
 }
 shown=end;list.hidden=!shown;more.hidden=shown>=hits.length;
 state('ready',hits.length?t(shown+' sur '+hits.length+' destinations trouvées.',shown+' of '+hits.length+' destinations found.'):t('Aucun résultat dans les contenus indexés.','No results in the indexed content.'));
}
form.addEventListener('submit',async e=>{
 e.preventDefault();const id=++generation,q=input.value.trim(),ts=terms(q);resetResults();
 if(!ts.length||!ts.some(t=>t.length>=2)){state('empty',t('Saisissez un terme de recherche.','Enter a search term.'));return;}
 if(ts.length>12){state('empty',t('Utilisez au maximum douze termes.','Use no more than twelve terms.'));return;}
 state('loading',t('Chargement de l’index public…','Loading the public index…'));
 try{const rows=await load();if(id!==generation)return;hits=rank(rows,q,ts);display();}
 catch{if(id===generation)state('error',t('Index indisponible. Réessayez ou utilisez l’explorateur documentaire.','Index unavailable. Try again or use the document explorer.'));}
});
clear.addEventListener('click',()=>{generation++;input.value='';resetResults();state('idle','');input.focus();});
more.addEventListener('click',display);
form.hidden=false;state('idle','');
})();
