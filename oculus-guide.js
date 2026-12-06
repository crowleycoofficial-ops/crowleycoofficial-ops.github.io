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
  {path:'ai/',fr:'Interface documentaire',en:'Documentary interface',terms:'intelligence artificielle artificial intelligence assistant informatique interface'},
  {path:'research/',fr:'Recherche et publications',en:'Research and publications',terms:'recherche research publication publications article articles ssrn zenodo'},
  {path:'technology/',fr:'Technologies et systèmes',en:'Technology and systems',terms:'technologie technologies technology systems systemes projets projects'},
  {path:'miners/',fr:'MINERS · registre scientifique',en:'MINERS · scientific registry',terms:'miners collecte references sources veille scientifique scientific monitoring'},
  {path:'craft/profile/',fr:'Parcours de François Mathieu',en:'François Mathieu profile',terms:'francois mathieu createur creator auteur author parcours biographie biography competences skills formation education'},
  {path:'craft/contact/',fr:'Contact documentaire',en:'Documentary contact',terms:'contact contacter joindre reach email ecrire write'}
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
   capabilities:["Je recherche dans le corpus public, retrouve des passages exacts, cite leurs dossiers et conserve le sujet des questions de suivi.","Je peux explorer les ouvrages, projets, recherches, métiers et références MINERS. Je distingue les extraits documentaires de mes réponses de navigation."],
   book:["Une trace dans le catalogue. Le dossier est ici.","Référence localisée. Lis la notice : les faits valent mieux que mes conjectures.","Correspondance trouvée. À toi de consulter le dossier."],
   catalogue:["Inventaire des éditions. Choisis un dossier.","Les archives éditoriales contiennent ces ouvrages. Pas besoin de cérémonie.","Voici les titres enregistrés. La suite est derrière chaque lien."],
   route:["Secteur identifié. Voici les accès.","Le chemin est là. Je te laisse explorer.","Coordonnées documentaires résolues. Ouvre la rubrique."],
   unknown:["Je n’ai pas encore trouvé de passage assez précis. Reformule avec un nom, un projet ou un métier.","Le corpus ne relie pas encore clairement ces termes. Essaie le sujet principal en quelques mots.","Cette question dépasse les passages indexés. Je peux toutefois chercher un ouvrage, un projet, une recherche ou un métier."],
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
   capabilities:["I search the public corpus, retrieve exact passages, cite their records and retain the subject of follow-up questions.","I can explore books, projects, research, crafts and MINERS references. I keep documentary excerpts distinct from navigation replies."],
   book:["A trace in the catalogue. The record is here.","Reference located. Read the record: facts beat conjecture.","Match found. The dossier is yours to inspect."],
   catalogue:["Publication inventory. Choose a record.","These books are registered in the editorial archives. No ceremony required.","Registered titles follow. Each link opens its record."],
   route:["Sector identified. Here are the access points.","The path is here. Explore it.","Documentary coordinates resolved. Open the section."],
   unknown:["I have not found a precise enough passage yet. Rephrase with a name, project or craft.","The corpus does not clearly connect those terms yet. Try the main subject in a few words.","That question falls outside the indexed passages. I can still search for a book, project, research topic or craft."],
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
 function retrieve(index,q,lang,engine){
  if(!index||!engine)return null;
  const fr=lang==='fr',t=norm(q).replace(/[^a-z0-9]+/g,' ').trim();
  const profile=/\b(francois mathieu|createur|creator|parcours(?: professionnel)?|career|metiers maitrise|domaines d expertise|professional background|skills|formation de l auteur)\b/.test(t);
  const doc=(p,excerpt,span=null)=>({id:p.id,span,title:p.title[lang],excerpt,path:p.route+'/'+(p.anchor?'#'+p.anchor:''),status:p.status?.[lang]||'',context:p.context?.[lang]||'',sources:p.sources});
  const result=(text,documents)=>({state:'documentary',clip:null,links:[],text,documents});
  if(profile&&!/\b(livres?|ouvrages?|books?|publications?|recherches?|research)\b/.test(t)){
   let prefix='author-profile',label=fr?'Présentation de François Mathieu, d’après son profil public.':'François Mathieu’s introduction, from his public profile.';
   if(/\b(formation|education|diplome|degree|studies)\b/.test(t)){prefix='author-education';label=fr?'Formation déclarée :':'Reported education:';}
   else if(/\b(metiers|expertise|skills|crafts|competences)\b/.test(t)){prefix='author-skill-';label=fr?'Domaines de compétence documentés dans le profil public :':'Areas of expertise documented in the public profile:';}
   else if(/\b(parcours|career|professionnel|professional|experience)\b/.test(t)){prefix='author-career-';label=fr?'Chronologie professionnelle déclarée par l’auteur :':'Author-reported professional timeline:';}
   const records=index.docs.filter(d=>d.p.id===prefix||d.p.id.startsWith(prefix));
   if(records.length)return result(label,records.map(d=>doc(d.p,d.body)));
  }
  const r=engine.search(index,q,'',3,{focused:true});
  if(!r.results.length)return null;
  return result(r.status==='partial'?(fr?'Correspondances partielles : voici des extraits, pas une réponse complète.':'Partial matches: excerpts, not a complete answer.'):(fr?'Passages du corpus public :':'Passages from the public corpus:'),r.results.map(x=>doc(x.p,x.excerpt,x.span)));
 }
 const api={catalogue,answer,retrieve,createSession,voiceBank:()=>JSON.parse(JSON.stringify(lines))};
 if(typeof module!=='undefined'&&module.exports){module.exports=api;return;}
 root.OculusGuide=api;
function highlightExcerpt(node,excerpt,span){
 const f=span?.focus,begin=f&&f.start-span.start,end=f&&f.end-span.start;
 if(!f||!Number.isInteger(begin)||!Number.isInteger(end)||begin<0||end>excerpt.length||begin>=end){node.textContent=excerpt;return;}
 const mark=document.createElement('mark');mark.textContent=excerpt.slice(begin,end);
 node.append(document.createTextNode(excerpt.slice(0,begin)),mark,document.createTextNode(excerpt.slice(end)));
}
 async function mount(el){
  const fr=document.documentElement.lang==='fr',lang=fr?'fr':'en';
  const form=el.querySelector('[data-oculus-form]'),input=form.querySelector('input'),submit=form.querySelector('button'),state=el.querySelector('[data-oculus-guide-state]'),out=el.querySelector('[data-oculus-answer]'),read=el.querySelector('[data-oculus-read-answer]');
  const tr=(a,b)=>fr?a:b;
  let records,last=null,epoch=0,corpusPromise=null,worker=null,workerEpoch=0,latestQuestion='';const session=createSession(),cognition=root.OculusCognition,context=cognition?.create();
  const staticHelp=el.querySelector('[data-limen-static]');
  const clear=el.querySelector('[data-oculus-clear]'),synthesize=el.querySelector('[data-oculus-synthesis]'),synthesisOut=el.querySelector('[data-oculus-synthesis-result]');
  const denseButton=el.querySelector('[data-oculus-dense]'),denseOut=el.querySelector('[data-oculus-dense-result]');
  let denseWorker=null,denseEpoch=0;
  function stopDense(){denseEpoch++;if(denseWorker){denseWorker.terminate();denseWorker=null;}if(denseOut)denseOut.replaceChildren();if(denseButton){denseButton.hidden=true;denseButton.disabled=false;}}
  function stopSynthesis(){workerEpoch++;if(worker){worker.terminate();worker=null;}if(synthesisOut)synthesisOut.replaceChildren();if(synthesize){synthesize.hidden=true;synthesize.disabled=false;}}
  clear?.addEventListener('click',()=>{epoch++;out.setAttribute('aria-busy','false');state.textContent=tr('Contexte effacé · guide disponible','Context cleared · guide available');stopSynthesis();stopDense();if(context)cognition.reset(context);session.last=null;session.counts=Object.create(null);last=null;latestQuestion='';input.value='';out.replaceChildren();read.hidden=true;delete el.dataset.oculusState;delete el.dataset.oculusCapability;input.focus();});
  synthesize?.addEventListener('click',async()=>{
   if(!last?.documents?.length||!synthesisOut)return;
   if(worker){worker.terminate();worker=null;}
   const id=++workerEpoch;
   const documents=last.documents.slice(0,4).map(x=>({title:x.title,excerpt:x.excerpt.slice(0,1600)}));
   const question=latestQuestion.slice(0,400);
   synthesize.disabled=true;synthesisOut.textContent=tr('Chargement du modèle local… Les questions ne sont pas envoyées à une API de génération.','Loading the local model… Questions are not sent to an inference API.');
   try{
    await import(new URL('../cognitio/intelligentia.js',location.href).href);
    if(id!==workerEpoch)return;
    if(!root.Intelligentia)throw Error('Selection verifier unavailable');
    worker=new Worker(new URL('../cognitio/dialogue-worker.js',location.href));
    worker.onmessage=({data:d})=>{
     if(d.epoch!==id||id!==workerEpoch)return;
     if(d.type==='progress'){synthesisOut.textContent=tr('Chargement du modèle local : ','Loading local model: ')+Math.round(d.value)+' %';return;}
     synthesize.disabled=false;
     synthesisOut.replaceChildren();
     const label=document.createElement('p');label.textContent=tr('Sélection expérimentale de phrases originales par Qwen. La provenance textuelle est vérifiée ; la pertinence et la vérité scientifique ne sont pas garanties.','Experimental Qwen selection of original sentences. Textual provenance is verified; relevance and scientific truth are not guaranteed.');
     synthesisOut.append(label);
     const selected=d.type==='answer'?root.Intelligentia.verifySelection(d.ids,documents,lang):null;
     if(!selected){const p=document.createElement('p');p.textContent=tr('Sélection non produite ou invalide. Les extraits restent disponibles.','No valid selection produced. Original excerpts remain available.');synthesisOut.append(p);}
     else for(const row of selected){const p=document.createElement('blockquote');p.textContent='['+row.doc+'] '+row.quote;synthesisOut.append(p);}
     worker?.terminate();worker=null;
    };
    worker.onerror=()=>{if(id===workerEpoch){synthesize.disabled=false;synthesisOut.textContent=tr('Modèle local indisponible.','Local model unavailable.');}};
    worker.postMessage({type:'summarize',epoch:id,lang,question,documents});
   }catch{ if(id===workerEpoch){synthesize.disabled=false;synthesisOut.textContent=tr('Modèle local indisponible.','Local model unavailable.');} }
  });
  const consoleData=root.OculusConsole?.load().catch(()=>({release:null,cards:[]}))??Promise.resolve({release:null,cards:[]});
  let manifest,semanticPromise;
  async function loadCorpus(){
   if(!root.LFDocumentary||!manifest)throw Error('Corpus engine unavailable');
   const c=await fetch(el.dataset.corpus,{credentials:'same-origin',cache:'no-cache'});
   if(!c.ok)throw Error('HTTP');
   const bytes=await c.arrayBuffer(),record=manifest.files.find(x=>x.path==='assistant-corpus.json');
   if(!record||record.bytes!==bytes.byteLength)throw Error('Corpus integrity');
   const hash=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes)),b=>b.toString(16).padStart(2,'0')).join('');
   if(hash!==record.sha256)throw Error('Corpus integrity');
   return root.LFDocumentary.createIndex(JSON.parse(new TextDecoder('utf-8',{fatal:true}).decode(bytes)),lang);
  }

  function denseRecords(){
   const files=manifest?.files||[];
   return {manifest:files.find(r=>r.path==='dense-index/manifest.json'),vectors:files.find(r=>r.path==='dense-index/vectors.i8'),corpus:files.find(r=>r.path==='assistant-corpus.json')};
  }
  denseButton?.addEventListener('click',async()=>{
   if(!last||!latestQuestion||!denseOut)return;
   const checks=denseRecords();if(!checks.manifest||!checks.vectors||!checks.corpus)return;
   if(denseWorker)denseWorker.terminate();
   const id=++denseEpoch,question=latestQuestion.slice(0,400);
   denseButton.disabled=true;denseOut.textContent=tr('Chargement du modèle de recherche local…','Loading local retrieval model…');
   const fail=()=>{
    if(id!==denseEpoch)return;
    denseButton.disabled=false;denseOut.textContent=tr('Exploration sémantique indisponible. La réponse documentaire est inchangée.','Semantic exploration unavailable. The documentary response is unchanged.');
    denseWorker?.terminate();denseWorker=null;
   };
   try{
    await import(new URL('../cognitio/dense-engine.js',location.href).href);
    const index=await (corpusPromise??(corpusPromise=loadCorpus().catch(()=>null)));
    if(id!==denseEpoch)return;
    if(!index||!root.IntelligentiaDense)throw Error('Index unavailable');
    const payload={schema_version:'1.0',passages:index.docs.map(d=>d.p)};
    const byId=new Map(payload.passages.map(p=>[p.id,p]));
    const lexical=root.LFDocumentary.search(index,question,'',8,{focused:true}).results.map(x=>x.p.id);
    denseWorker=new Worker(new URL('../cognitio/dense-worker.js',location.href));
    denseWorker.onerror=fail;
    denseWorker.onmessage=({data:d})=>{
     if(d.epoch!==id||id!==denseEpoch)return;
     if(d.type==='progress'){denseOut.textContent=tr('Chargement du modèle : ','Loading model: ')+Math.round(d.value)+' %';return;}
     if(d.type!=='results'||!Array.isArray(d.ranked)||d.ranked.length>20||
        new Set(d.ranked.map(r=>r.id)).size!==d.ranked.length||
        d.ranked.some(r=>!byId.has(r.id)||!Number.isFinite(r.score)||Math.abs(r.score)>1.00001)){fail();return;}
     const ids=root.IntelligentiaDense.fuse(lexical,d.ranked.map(r=>r.id),5);
     denseOut.replaceChildren();
     const label=document.createElement('p');label.textContent=tr('Pistes documentaires expérimentales, pas des réponses ni des preuves. La similarité ne valide pas une affirmation.','Experimental documentary leads, not answers or proof. Similarity does not validate an assertion.');denseOut.append(label);
     const list=document.createElement('ul');
     for(const id of ids){const p=byId.get(id),item=document.createElement('li'),a=document.createElement('a');a.textContent=p.title[lang];a.href=p.route+'/'+(p.anchor?'#'+p.anchor:'');item.append(a);list.append(item);}
     denseOut.append(list);denseButton.disabled=false;denseWorker?.terminate();denseWorker=null;
    };
    denseWorker.postMessage({type:'search',epoch:id,question,payload,manifest:checks.manifest,vectors:checks.vectors,corpusSha256:checks.corpus.sha256});
   }catch{fail();}
  });
  try{
   const [c,m]=await Promise.all([fetch(el.dataset.catalogue,{credentials:'same-origin',cache:'no-cache'}),fetch(el.dataset.manifest,{credentials:'same-origin',cache:'no-cache'})]);
   if(!c.ok||!m.ok)throw Error('HTTP');
   const bytes=await c.arrayBuffer();manifest=await m.json();const record=manifest.files.find(x=>x.path==='catalogue.json');
   if(!record||record.bytes!==bytes.byteLength||!root.crypto?.subtle)throw Error('Integrity unavailable');
   const hash=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes)),b=>b.toString(16).padStart(2,'0')).join('');
   if(hash!==record.sha256)throw Error('Integrity mismatch');
   records=catalogue(JSON.parse(new TextDecoder('utf-8',{fatal:true}).decode(bytes)),lang);
   state.textContent=tr('CANAL OUVERT · catalogue vérifié','CHANNEL OPEN · catalogue verified');
   form.hidden=false;submit.disabled=false;if(clear)clear.hidden=false;if(staticHelp)staticHelp.hidden=true;
  }catch{state.textContent=tr('Catalogue indisponible ou intégrité non vérifiée. Les liens directs restent accessibles.','Catalogue unavailable or integrity not verified. Direct links remain available.');return;}
  form.addEventListener('submit',async event=>{
   event.preventDefault();const raw=input.value.trim();if(!raw)return;
   const plan=context?cognition.analyze(context,raw,lang):null,q=plan?.q??raw;
   const request=++epoch;read.hidden=true;stopSynthesis();stopDense();out.setAttribute('aria-busy','true');state.textContent=tr('Recherche en cours…','Searching…');
   const data=await consoleData;if(request!==epoch)return;
   const response=cognition?await cognition.dispatch({
    q,lang,plan,loadSemantic:root.OculusConsole?.loadSemantic?()=>semanticPromise??(semanticPromise=root.OculusConsole.loadSemantic().catch(()=>null)):null,console:x=>root.OculusConsole?.respond(x,lang,data.release,data.cards),
    answer:x=>answer(records,x,lang,session),
    loadIndex:()=>corpusPromise??(corpusPromise=loadCorpus().catch(()=>null)),
    retrieve:(index,x)=>retrieve(index,x,lang,root.LFDocumentary),
    isCurrent:()=>request===epoch
   }):{text:tr('Orchestrateur indisponible. Les liens directs restent accessibles.','Dispatcher unavailable. Direct links remain available.'),state:'unavailable',links:[],clip:null,capability:'unavailable',evidence:[]};
   if(request!==epoch||!response)return;
   last=response;latestQuestion=q;if(context)cognition.remember(context,q,last);out.replaceChildren();
   if(synthesize)synthesize.hidden=!last.documents?.length;
   if(denseButton){const d=denseRecords();denseButton.hidden=!(d.manifest&&d.vectors&&d.corpus)||['greeting','thanks','farewell','repeat'].includes(last.state);}
   el.dataset.oculusState=last.state;el.dataset.oculusCapability=last.capability;
   const p=document.createElement('p');p.textContent=last.text;out.append(p);
   if(last.links.length){const ul=document.createElement('ul');for(const r of last.links){const li=document.createElement('li'),a=document.createElement('a');a.textContent=r.title;a.href=r.path;li.append(a);ul.append(li);}out.append(ul);}
   for(const c of last.excerpts||[]){
    const article=document.createElement('article'),title=document.createElement('h3'),quote=document.createElement('blockquote'),limit=document.createElement('p'),a=document.createElement('a');
    title.textContent=c.title[lang]+' / '+c.heading[lang];quote.textContent=c.text[lang];limit.textContent=tr('Limites : ','Limitations: ')+c.limits[lang];
    a.href=c.path;a.textContent=c.id+' · '+tr('Lire la source','Read source');
    article.append(title,quote,limit,a);out.append(article);
   }
   if(last.groups?.length){
    const summary=document.createElement('p');summary.textContent=tr('Sous-questions documentées : ','Documented subquestions: ')+last.groups.map(g=>g.label).join(' · ');out.append(summary);
   }
   for(const [i,c] of (last.documents||[]).entries()){
    const article=document.createElement('article'),title=document.createElement('h3'),quote=document.createElement('blockquote'),meta=document.createElement('p'),a=document.createElement('a');
    title.textContent='['+(i+1)+'] '+c.title;highlightExcerpt(quote,c.excerpt,c.span);meta.textContent=[c.context,c.status].filter(Boolean).join(' · ');
    a.href=c.path;a.textContent=tr('Lire la source','Read source');article.append(title,meta,quote,a);
    if(c.limits){const limit=document.createElement('p');limit.textContent=tr('Limites documentées : ','Documented limitations: ')+c.limits;article.append(limit);}
    if(c.sources.length){const details=document.createElement('details'),summary=document.createElement('summary');summary.textContent=tr('Sources associées','Associated sources');details.append(summary);for(const s of c.sources){const link=document.createElement('a');link.href=s.url;link.textContent=s.title;const p=document.createElement('p');p.append(link);details.append(p);}article.append(details);}
    out.append(article);
   }
   read.hidden=!last.clip||el.closest('[data-oculus]').dataset.oculusVoiceReady!=='true';
   out.setAttribute('aria-busy','false');state.textContent=tr('Réponse disponible · guide local','Answer available · local guide');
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
