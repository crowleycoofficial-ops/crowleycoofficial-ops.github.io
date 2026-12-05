const lang=location.hash==='#en'?'en':'fr',fr=lang==='fr',tr=(a,b)=>fr?a:b;
document.documentElement.lang=lang;
const $=id=>document.getElementById(id);
const put=(id,t)=>{$(id).textContent=t;};
put('intro',tr('Interroge les notes scientifiques. Les extraits sont reproduits tels quels, avec leur provenance et leurs limites.','Explore scientific notes. Excerpts are reproduced verbatim with provenance and limitations.'));
put('label',tr('Question documentaire','Documentary question'));put('ask',tr('Chercher','Search'));
put('back',tr('Retour à OCULUS','Back to OCULUS'));$('back').href='../'+lang+'/';
put('examples',tr('Exemples : moyenne médiane ; données manquantes zéro ; calibration affine.','Examples: mean median; missing data zero; affine calibration.'));
put('principle',tr('Une couverture est une invitation à lire, pas une preuve. Un extrait ne remplace pas le document complet.','A cover invites reading; it is not evidence. An excerpt is no substitute for the full document.'));
function node(tag,text){const e=document.createElement(tag);e.textContent=text;return e;}
$('graph').href='../semantica/#'+lang;
let cards=[],prepared=null;
(async()=>{
 try{
  const [a,b]=await Promise.all([fetch('cards.json'),fetch('manifest.json')]);
  if(!a.ok||!b.ok)throw Error('HTTP');
  const bytes=await a.arrayBuffer(),m=await b.json();
  const sha=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes)),x=>x.toString(16).padStart(2,'0')).join('');
  if(m.schema!=='oculus.memoria.manifest.v1'||m.sha256!==sha||m.bytes!==bytes.byteLength)throw Error('Integrity');
  cards=Memoria.validate(JSON.parse(new TextDecoder('utf-8',{fatal:true}).decode(bytes)));
  prepared=Memoria.prepare(cards,lang);
  $('ask').disabled=false;put('status',tr('36 extraits bilingues vérifiés · 12 documents','36 verified bilingual excerpts · 12 documents'));
 }catch{put('status',tr('Index indisponible ou intégrité non vérifiée.','Index unavailable or integrity not verified.'));}
})();
$('search').addEventListener('submit',e=>{
 e.preventDefault();const out=$('results');out.replaceChildren();
 const matches=prepared?prepared($('question').value):[];
 if(!matches.length){out.append(node('p',tr('Aucun extrait suffisamment pertinent. Je ne peux pas conclure sur ce sujet à partir de cet index.','No sufficiently relevant excerpt. I cannot draw a conclusion on this topic from this index.')));return;}
 for(const c of matches){
  const card=node('article','');
  card.append(node('h2',c.title[lang]),node('h3',c.heading[lang]),node('blockquote',c.text[lang]));
  const a=node('a',tr('Lire la note source','Read source note'));a.href='../'+lang+'/'+c.path;
  card.append(node('p',c.id+' · '+c.date+' · v'+c.version),a,node('p',tr('Statut : synthèse éditoriale ; calcul pédagogique reproduit.','Status: editorial synthesis; educational calculation reproduced.')),node('p',tr('Limites : ','Limitations: ')+c.limits[lang]));
  if(c.references.length){
   const list=node('ul','');for(const r of c.references){const li=node('li',''),link=node('a',r.title);link.href=r.url;li.append(link);list.append(li);}
   card.append(node('p',tr('Références citées par la note :','References cited by the note:')),list);
  }
  out.append(card);
 }
});
