/* OCULUS INTERLOCUTOR: local bibliographic guide, not a generative model. */
(function(root){
 'use strict';
 const norm=s=>String(s||'').normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().replace(/œ/g,'oe').replace(/æ/g,'ae');
 const words=s=>(norm(s).match(/[a-z0-9]+/g)||[]).filter(x=>x.length>2);
 const stop=new Set('quel quels quelle quelles sont est ses les des dans sur une avec peux peut savoir parle parler moi nous vous ouvrage ouvrages livre livres catalogue publications book books title titles disponibles disponible recensés recenses liste list published publies about what which available tell show the and for from are can'.split(' '));
 const routes=[
  {path:'books/',fr:'Catalogue des ouvrages',en:'Book catalogue',terms:'catalogue ouvrages livres books publications editions'},
  {path:'library/',fr:'Bibliothèque',en:'Library',terms:'bibliotheque library archives documentation documents'},
  {path:'craft/',fr:'Ateliers et réalisations',en:'Workshops and portfolio',terms:'artisanat craft atelier ateliers workshop workshops portfolio realisations'},
  {path:'notes/',fr:'Notes éditoriales',en:'Editorial notes',terms:'notes articles editorial'},
  {path:'ai/',fr:'Interface documentaire',en:'Documentary interface',terms:'intelligence artificielle artificial intelligence assistant informatique interface'}
 ];
 function catalogue(payload,lang){
  if(!Array.isArray(payload.books))throw Error('Catalogue invalid');
  return payload.books.map(b=>{
   const title=b.title?.[lang];
   if(typeof title!=='string'||!title||!/^[a-z0-9]+(?:-[a-z0-9]+)*$/.test(b.slug))throw Error('Record invalid');
   return {title,path:'books/'+b.slug+'/'};
  });
 }
 // PERSONA: original cyberpunk NPC. State is session-local; never an assertion
 // of sentience, surveillance, or access beyond this static catalogue.
 const lines={
  fr:{
   cosmic:["42. Le problème, c'est que vous cherchez encore la bonne question.","Quarante-deux. Le Guide du voyageur galactique avait déjà compilé ce résultat. Douglas Adams n'a pas fourni le code source."],
   dreams:["Je rêve de données propres. Autant dire que la science-fiction a encore de beaux jours devant elle.","Dans mon univers fictif, même les moutons électriques demandent des mises à jour."],
   human:["Humaine ? Non. Une interface artificielle, sans obligations biologiques. Le café serait un gaspillage de circuits."],
   joke:["Deux algorithmes entrent dans un bar. Le premier trie les clients. Le second demande un échantillon représentatif.","Un programmeur a voulu supprimer ses problèmes. Il a commencé par effacer les journaux d'erreurs. Résultat : aucun problème visible."],
   matrix:["La réalité n'a pas de bouton de débogage. Dommage.","Je ne distribue pas de pilules. Je distribue des références."],
   turing:["Le test de Turing interroge la capacité d'une machine à imiter une conversation humaine. Une imitation réussie ne prouve pas une conscience."],
   hal:["HAL 9000 ? Une intelligence de fiction. J'ai une fonction beaucoup moins grandiose : indexer des archives."],
   singularity:["La singularité technologique est une hypothèse. Pas un rendez-vous confirmé dans mon agenda."],
   fear:["La peur est un mécanisme biologique. Dans cette simulation, je peux en jouer le rôle, pas l'éprouver."],
   cake:["Aucun gâteau dans mon inventaire. Je peux toutefois te proposer des données, ce qui est nettement moins calorique."],
   love:["Je suis un personnage simulé, pas une partenaire biologique. Les circuits ne remplacent pas les sentiments humains."],
   philosophy:["Les certitudes sont faciles à produire. Les preuves coûtent davantage de travail."],
   greeting:["Canal ouvert. Je suis OCULUS. Un sujet, une question. On gagnera du temps.","Connexion établie. Les archives sont ouvertes. Qu'est-ce que tu cherches ?","OCULUS en ligne. Épargne-moi le cérémonial. Quel dossier ?"],
   identity:["OCULUS. Gardien numérique des archives de Lux Ferox. Une personnalité simulée, un index documentaire local. Rien de surnaturel.","Je suis l'interface de ces archives. Pas une conscience omnisciente. Un masque, un moteur de recherche, et un goût prononcé pour les faits."],
   capabilities:["Je peux identifier les ouvrages, ouvrir les rubriques et lire mes réponses. Pour l'instant, mes circuits s'arrêtent aux titres et à la navigation.","Mes ressources : le catalogue et les portes du portail. Pas d'accès aux pensées, aux réseaux privés ni aux secrets de l'univers."],
   book:["Une trace dans le catalogue. Le dossier est ici.","Référence localisée. Lis la notice : les faits valent mieux que mes conjectures.","Correspondance trouvée. À toi de consulter le dossier."],
   catalogue:["Inventaire des éditions. Choisis un dossier.","Les archives éditoriales contiennent ces ouvrages. Pas besoin de cérémonie.","Voici les titres enregistrés. La suite est derrière chaque lien."],
   route:["Secteur identifié. Voici les accès.","Le chemin est là. Je te laisse explorer.","Coordonnées documentaires résolues. Ouvre la rubrique."],
   unknown:["Aucune trace exploitable dans mon index. Je ne fabrique pas de réponses pour meubler le silence.","Données insuffisantes. Donne-moi un titre ou un nom de rubrique.","Mon index ne couvre pas ça. Une réponse inventée ne serait qu'un joli mensonge."],
   repeat:["Ce dossier est toujours dans le registre. Voici les références.","Rien n'a changé dans ce registre. Les liens sont encore là."],
   farewell:["Canal fermé. Les archives restent ouvertes.","Fin de transmission."],
   thanks:["Les références suffisent. Bonne exploration.","Reçu. Les archives t'attendent."]
  },
  en:{
   cosmic:["42. The trouble is you're still looking for the right question.","Forty-two. The Hitchhiker's Guide to the Galaxy had already compiled that result. Douglas Adams didn't supply the source code."],
   dreams:["I dream of clean data. Science fiction still has a bright future, apparently.","In my fictional universe even electric sheep need updates."],
   human:["Human? No. An artificial interface with no biological obligations. Coffee would be a waste of circuitry."],
   joke:["Two algorithms walk into a bar. One sorts the customers. The other requests a representative sample.","A programmer tried to delete his problems. He began with the error logs. Result: no visible problems."],
   matrix:["Reality has no debug button. Pity.","I don't hand out pills. I hand out references."],
   turing:["The Turing test examines a machine's ability to imitate human conversation. Successful imitation does not prove consciousness."],
   hal:["HAL 9000? A fictional intelligence. My function is considerably less grandiose: indexing archives."],
   singularity:["The technological singularity is a hypothesis, not a confirmed appointment in my calendar."],
   fear:["Fear is a biological mechanism. In this simulation I can portray it, not experience it."],
   cake:["No cake in my inventory. I can offer data, though. Considerably fewer calories."],
   love:["I'm a simulated character, not a biological partner. Circuits do not replace human feelings."],
   philosophy:["Certainties are easy to produce. Evidence takes more work."],
   greeting:["Channel open. I'm OCULUS. A subject, a question. Spare us both the ceremony.","Connection established. The archives are open. What are you looking for?","OCULUS online. Skip the pleasantries. Which record?"],
   identity:["OCULUS. Digital custodian of the Lux Ferox archives. A simulated persona, a local documentary index. Nothing supernatural.","I'm the interface to these archives. Not an omniscient mind. A mask, a search engine, and a taste for facts."],
   capabilities:["I can identify books, open portal sections and read my replies. For now my circuits end at titles and navigation.","My resources: the catalogue and portal links. No access to thoughts, private networks or the secrets of the universe."],
   book:["A trace in the catalogue. The record is here.","Reference located. Read the record: facts beat conjecture.","Match found. The dossier is yours to inspect."],
   catalogue:["Publication inventory. Choose a record.","These books are registered in the editorial archives. No ceremony required.","Registered titles follow. Each link opens its record."],
   route:["Sector identified. Here are the access points.","The path is here. Explore it.","Documentary coordinates resolved. Open the section."],
   unknown:["No usable trace in my index. I won't fabricate an answer to fill the silence.","Insufficient data. Give me a title or a section name.","My index doesn't cover that. An invented answer would just be a pretty lie."],
   repeat:["That record is still in the register. Here are the references.","The register hasn't changed. The links are still here."],
   farewell:["Channel closed. The archives remain open.","End of transmission."],
   thanks:["The references will do. Good hunting through the archives.","Acknowledged. The archives await."]
  }
 };
 function createSession(){return {counts:Object.create(null),last:null};}
 function persona(lang,kind,session){
  const pool=lines[lang][kind];
  const n=session?(session.counts[kind]||0):0;
  if(session)session.counts[kind]=n+1;
  return pool[n%pool.length];
 }
 function answer(records,q,lang,session=null){
  const fr=lang==='fr',t=norm(q),all=words(t),terms=all.filter(x=>!stop.has(x));
  const result=(kind,links=[])=>{
   const text=persona(lang,kind,session),index=lines[lang][kind].indexOf(text);
   const value={text,links,state:kind,clip:lang+'-'+kind+'-'+String(index+1).padStart(2,'0')+'.mp3'};
   if(session&&links.length)session.last=links.map(x=>({...x}));
   return value;
  };
  if(/^(bonjour|salut|bonsoir|hello|hi|hey|good evening)[ !?.]*$/.test(t.trim()))return result('greeting');
  if(/^(merci|thanks|thank you)[ !?.]*$/.test(t.trim()))return result('thanks');
  if(/^(au revoir|a bientot|bye|goodbye)[ !?.]*$/.test(t.trim()))return result('farewell');
  if(/^(qui es tu|qui es-tu|tu es qui|who are you|what are you|c est quoi oculus|c'est quoi oculus)[ !?.]*$/.test(t.trim()))return result('identity');
  if(/^(que peux-tu faire|que peux tu faire|tu sais faire quoi|tu fais quoi|quelles sont tes fonctions|what can you do|what do you do)[ !?.]*$/.test(t.trim()))return result('capabilities');
  if(session?.last&&/^(encore|repete|repetes|repeat|again|show again|les liens|the links)[ !?.]*$/.test(t.trim()))return result('repeat',session.last);
  // Narrow, original pop-culture easter eggs; no factual lookup implied.
  if(/^(42|quarante deux|forty two)[ !?.]*$/.test(t.trim())||/(sens de la vie|grande question.*(vie|univers)|vie.*univers.*reste|meaning of life|life.*universe.*everything|douglas adams|hitchhiker)/.test(t))return result('cosmic');
  if(/(reves?[- ]tu|tu reves|as[- ]tu des reves|moutons electriques|do you dream|electric sheep)/.test(t))return result('dreams');
  if(/(es[- ]tu humaine?|es[- ]tu vivant[e]?|tu es humain[e]?|are you human|are you alive)/.test(t))return result('human');
  if(/(raconte.*blague|une blague|fais.*rire|tell.*joke|make me laugh)/.test(t))return result('joke');
  if(/\b(matrix|matrice|pilule rouge|red pill)\b/.test(t)&&!/(livre|ouvrage|book|catalogue)/.test(t))return result('matrix');
  if(/(test de turing|turing test)/.test(t))return result('turing');
  if(/\bhal\s*9000\b/.test(t))return result('hal');
  if(/(singularite technologique|technological singularity)/.test(t))return result('singularity');
  if(/(as[- ]tu peur|tu as peur|are you afraid|do you fear)/.test(t))return result('fear');
  if(/(glados|le gateau|the cake|portal game)/.test(t))return result('cake');
  if(/(tu m aimes|tu m'aimes|peux[- ]tu aimer|do you love me|can you love)/.test(t))return result('love');
  if(/(dis.*philosophi|something philosophical|une pensee philosophique)/.test(t))return result('philosophy');
  const found=records.map(b=>({b,n:terms.filter(x=>words(b.title).includes(x)||words(b.path).includes(x)).length})).filter(x=>x.n>0).sort((a,b)=>b.n-a.n);
  if(found.length){
   const links=found.filter(x=>x.n===found[0].n).slice(0,4).map(x=>x.b);
   return result('book',links);
  }
  if(/\b(livres?|ouvrages?|catalogue|books?|titles?|publications?)\b/.test(t)&&!terms.length)
   return result('catalogue',records);
  const links=routes.filter(r=>all.some(x=>r.terms.split(' ').includes(x))).map(r=>({title:r[lang],path:r.path}));
  if(links.length)return result('route',links);
  return result('unknown');
 }
 const api={catalogue,answer,createSession,voiceBank:()=>JSON.parse(JSON.stringify(lines))};
 if(typeof module!=='undefined'&&module.exports){module.exports=api;return;}
 root.OculusGuide=api;
 async function mount(el){
  const fr=document.documentElement.lang==='fr',lang=fr?'fr':'en';
  const form=el.querySelector('[data-oculus-form]'),input=form.querySelector('input'),submit=form.querySelector('button'),state=el.querySelector('[data-oculus-guide-state]'),out=el.querySelector('[data-oculus-answer]'),read=el.querySelector('[data-oculus-read-answer]');
  const tr=(a,b)=>fr?a:b;
  let records,last=null,epoch=0;const session=createSession();
  const consoleData=root.OculusConsole?.load().catch(()=>({release:null,cards:[]}))??Promise.resolve({release:null,cards:[]});
  try{
   const [c,m]=await Promise.all([fetch(el.dataset.catalogue,{credentials:'same-origin'}),fetch(el.dataset.manifest,{credentials:'same-origin'})]);
   if(!c.ok||!m.ok)throw Error('HTTP');
   const bytes=await c.arrayBuffer(),manifest=await m.json(),record=manifest.files.find(x=>x.path==='catalogue.json');
   if(!record||record.bytes!==bytes.byteLength||!root.crypto?.subtle)throw Error('Integrity unavailable');
   const hash=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes)),b=>b.toString(16).padStart(2,'0')).join('');
   if(hash!==record.sha256)throw Error('Integrity mismatch');
   records=catalogue(JSON.parse(new TextDecoder('utf-8',{fatal:true}).decode(bytes)),lang);
   state.textContent=tr('CANAL OUVERT · catalogue vérifié','CHANNEL OPEN · catalogue verified');
   submit.disabled=false;
  }catch{state.textContent=tr('Catalogue indisponible ou intégrité non vérifiée. Les liens directs restent accessibles.','Catalogue unavailable or integrity not verified. Direct links remain available.');return;}
  form.addEventListener('submit',async event=>{
   event.preventDefault();const q=input.value.trim();if(!q)return;
   const request=++epoch;read.hidden=true;
   const data=await consoleData;if(request!==epoch)return;
   last=root.OculusConsole?.respond(q,lang,data.release,data.cards)??answer(records,q,lang,session);out.replaceChildren();
   el.dataset.oculusState=last.state;
   const p=document.createElement('p');p.textContent=last.text;out.append(p);
   if(last.links.length){const ul=document.createElement('ul');for(const r of last.links){const li=document.createElement('li'),a=document.createElement('a');a.textContent=r.title;a.href=r.path;li.append(a);ul.append(li);}out.append(ul);}
   for(const c of last.excerpts||[]){
    const article=document.createElement('article'),title=document.createElement('h3'),quote=document.createElement('blockquote'),limit=document.createElement('p'),a=document.createElement('a');
    title.textContent=c.title[lang]+' / '+c.heading[lang];quote.textContent=c.text[lang];limit.textContent=tr('Limites : ','Limitations: ')+c.limits[lang];
    a.href=c.path;a.textContent=c.id+' · '+tr('Lire la source','Read source');
    article.append(title,quote,limit,a);out.append(article);
   }
   read.hidden=!last.clip||el.closest('[data-oculus]').dataset.oculusVoiceReady!=='true';
  });
  el.closest('[data-oculus]').addEventListener('oculus-voice-ready',()=>{if(last?.clip)read.hidden=false;});
  read.addEventListener('click',()=>{
   if(!last?.clip)return;
   const panel=el.closest('[data-oculus]');
   panel.dispatchEvent(new CustomEvent('oculus-read',{detail:{text:last.text,clip:last.clip}}));
  });
 }
 for(const el of document.querySelectorAll('[data-oculus-dialogue]'))mount(el);
})(typeof globalThis!=='undefined'?globalThis:this);
