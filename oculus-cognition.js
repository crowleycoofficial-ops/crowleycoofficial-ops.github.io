/* Bounded local context, evidence composition and auditable arithmetic. No remote inference. */
(function(root){
'use strict';
const normalize=s=>String(s||'').normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().replace(/[^a-z0-9]+/g,' ').trim();
const entities=[
 ['François Mathieu',/\b(francois mathieu|ton createur|your creator|l auteur|the author)\b/],
 ['MINERS',/\bminers\b/],['SkyWatch',/\bskywatch\b/],['Landauer',/\blandauer\b/],
 ['Carter 333',/\bcarter\s*333\b/],['Sheffield',/\bsheffield\b/],['DÆMON',/\b(daemon|d mon|d aemon)\b/],
 ['OCULUS',/\boculus\b/],['Lux Ferox',/\blux ferox\b/]
];
function create(){return {subject:null,lastQuestion:null,turns:[]};}
function detect(q){const t=normalize(q);return entities.find(e=>e[1].test(t))?.[0]||null;}
function resolve(s,q,lang){
 const t=normalize(q),fr=lang==='fr';
 // Explicit subjects take precedence over conversation context.
 if(detect(q)||!s.subject)return q;
 const personal=/\b(son|ses|sa|lui|il|his|he|him)\b/.test(t);
 const continuation=/^(et |and |what about |qu en est il |a quelle |at |pour |et si |why |pourquoi |comment cela |how so )/.test(t);
 const bareTemperature=/^(?:a |at )?\d+(?: \d+)?\s*(?:k|kelvin)$/.test(t);
 if(s.subject==='François Mathieu'&&personal)return q+' François Mathieu';
 if((continuation||bareTemperature)&&t.split(' ').length<=12)return q+' '+s.subject;
 return q;
}
function remember(s,q,res){
 if(!res||['unknown','unavailable'].includes(res.state))return;
 const subj=detect(q)||(res.links||[]).some(x=>x.path==='about/'||x.path==='craft/profile/')&&'François Mathieu'||null;
 if(subj)s.subject=subj;
 else if(!/^(merci|thanks|thank you|bonjour|salut|hello|hi|encore|again)$/.test(normalize(q)))s.subject=null;
 s.lastQuestion=q;
 s.turns.push({question:q,subject:s.subject,state:res.state});
 if(s.turns.length>6)s.turns.shift();
}
function reset(s){s.subject=null;s.lastQuestion=null;s.turns.length=0;}
function rewrite(q,lang){
 let s=q;const fr=lang==='fr';
 const rules=fr?[
  [/\b(?:co[uû]t|limite|minimal)\s+(?:thermodynamique|énergétique)\s+(?:de\s+)?(?:l['’])?effacement\b/gi,'borne de Landauer'],
  [/\b(?:métiers|compétences)\s+(?:du créateur|de l’auteur)\b/gi,'métiers maîtrise François Mathieu'],
  [/\b(?:biographie|curriculum vitae|cv)\b/gi,'parcours professionnel']
 ]:[
  [/\bminimum energy (?:cost )?(?:of|for) (?:bit )?erasure\b/gi,'Landauer bound'],
  [/\b(?:biography|resume|curriculum vitae)\b/gi,'professional background']
 ];
 for(const [a,b] of rules)s=s.replace(a,b);
 return s;
}
function reasoning(index,q,lang,engine){
 const fr=lang==='fr',t=normalize(q);
 if(!/\blandauer\b/.test(t))return null;
 const hit=q.match(/(\d+(?:[.,]\d+)?)\s*(?:kelvins?|K)\b/i);
 if(!hit)return null;
 const T=Number(hit[1].replace(',','.'));
 if(!Number.isFinite(T)||T<=0||T>1e8)return {state:'reasoning',clip:null,links:[],text:fr?'Température hors du domaine numérique retenu : indique une température positive en kelvins.':'Temperature outside the numerical scope: provide a positive temperature in kelvin.'};
 const source=index.docs.find(d=>d.p.route==='notes/thermodynamique-information-landauer'&&d.p.anchor==='part-1');
 if(!source||!source.body.includes('1,380649')&&!source.body.includes('1.380649'))return null;
 const E=1.380649e-23*T*Math.LN2;
 const formula='E = kB × T × ln(2) = 1.380649 × 10⁻²³ × '+T+' × ln(2) = '+E.toExponential(6)+' J';
 return {state:'reasoning',clip:null,links:[],text:fr?'Calcul de la borne idéale de Landauer pour l’effacement d’un bit classique équiprobable : '+formula+'. Ce résultat n’est pas une estimation de la consommation totale d’un ordinateur.':'Calculation of the ideal Landauer bound for erasing one equiprobable classical bit: '+formula+'. This is not an estimate of total computer energy consumption.',documents:[{title:source.p.title[lang],excerpt:source.body,path:source.p.route+'/#'+source.p.anchor,status:source.p.status?.[lang]||'',context:source.p.context?.[lang]||'',sources:source.p.sources}]};
}
function compare(q,lang,lookup){
 const fr=lang==='fr',t=normalize(q);
 if(!/^(?:compare|comparaison|difference|differences|comparez|what is the difference|quelle est la difference|quelles sont les differences)\b/.test(t))return null;
 const match=q.match(/(?:entre\s+|between\s+|compare(?:z)?\s+)(.+?)\s+(?:et|and|avec|with|versus|vs\.?)\s+(.+?)[?.!]*$/i);
 if(!match)return null;
 const a=lookup(match[1]),b=lookup(match[2]);
 if(!a?.documents?.length||!b?.documents?.length)return null;
 const docs=[a.documents[0],b.documents[0]];
 if(docs[0].path===docs[1].path)return null;
 return {state:'comparison',clip:null,links:[],text:fr?'Comparaison documentaire : voici les deux éléments retrouvés séparément. Ces extraits ne prouvent pas à eux seuls une équivalence, une causalité ou une supériorité.':'Documentary comparison: these two items were retrieved separately. The excerpts alone do not establish equivalence, causation or superiority.',documents:docs};
}
const api={create,detect,resolve,remember,reset,rewrite,reasoning,compare};
if(typeof module!=='undefined'&&module.exports)module.exports=api;else root.OculusCognition=api;
})(typeof globalThis!=='undefined'?globalThis:this);
