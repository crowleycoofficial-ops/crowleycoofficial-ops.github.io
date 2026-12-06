/* Home console: verified release summary, fixed educational questions and local excerpts.
   Does not load a model, collect data, or invoke autonomous tools. */
(function(root){
'use strict';
const norm=s=>String(s||'').normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().replace(/[^a-z0-9]+/g,' ').trim();
const topics=[
 ['LF-NOT-062',/^(?:(?:qu est ce que|c est quoi|explique|what is|explain) )?(?:les |des |the )?(?:donnees manquantes(?: zero)?|missing data(?: zero)?|absence de mesure|missing measurement)$/],
 ['LF-NOT-061',/^(?:(?:explique|difference entre|difference between|explain) )?(?:la )?(?:moyenne (?:et (?:la )?)?mediane|mean (?:and )?median|valeurs atypiques|outliers)$/],
 ['LF-NOT-046',/^(?:(?:explique|explain|what is) )?(?:erreur quadratique moyenne|mean squared error|residus|residuals)$/],
 ['LF-NOT-055',/^(?:(?:explique|explain|what is) )?(?:calibration affine|affine calibration|linear calibration)$/]
];
function respond(q,lang,release,cards){
 const t=norm(q),fr=lang==='fr',tr=(a,b)=>fr?a:b;
 const result=(text,links=[],excerpts=[])=>({text,links,excerpts,state:'console',clip:null});
 if(!t||t.length>180)return null;
 const link=(a,b,path)=>({title:tr(a,b),path});
 const about=link('À propos de François Mathieu','About François Mathieu','about/');
 const home=link('Découvrir Lux Ferox','Discover Lux Ferox','./');
 const tech=link('Projets et technologies','Projects and technology','technology/');
 if(/^(?:qui est (?:francois mathieu|l auteur(?: de ce site)?|ton createur)|who is (?:francois mathieu|the author|your creator)|francois mathieu|qui a cree (?:ce site|lux ferox|oculus)|(?:peux tu me )?present(?:e|er)(?: moi)? (?:ton createur|francois mathieu|l auteur)|tell me about (?:your creator|francois mathieu))$/.test(t))return result(tr('François Mathieu est artisan de formation et de pratique, auteur et chercheur indépendant. Son parcours associe forge, sellerie, polissage joaillier et patrimoine vivant. Lux Ferox présente ses réalisations, ouvrages et recherches.','François Mathieu is a craft practitioner, author and independent researcher. His background brings together blacksmithing, saddlery, jewellery polishing and living heritage. Lux Ferox presents his works, books and research.'),[about,link('Parcours professionnel','Professional background','craft/profile/')]);
 if(/^(?:lux ferox|qu est ce que lux ferox|c est quoi lux ferox|what is lux ferox|que (?:puis je|peut on) trouver (?:ici|sur ce site)|que trouve t on ici|what can i find (?:here|on this site)|what is this site|a quoi sert ce site)$/.test(t))return result(tr('Lux Ferox est le portail de François Mathieu : réalisations artisanales, livres, recherche indépendante et projets techniques. Commencez par le domaine qui vous intéresse.','Lux Ferox is François Mathieu’s portal: craft works, books, independent research and technical projects. Start with the area that interests you.'),[link('Atelier et galerie','Workshop and portfolio','craft/'),link('Livres','Books','books/'),link('Recherche','Research','research/'),tech]);
 if(/^(?:miners|qu est ce que miners|c est quoi miners|what is miners|a quoi sert miners|what does miners do)$/.test(t))return result(tr('MINERS rassemble et conserve des références documentaires à partir de sources publiques. Ses tests logiciels vérifient des fonctions définies, pas une validation scientifique indépendante.','MINERS collects and preserves documentary references from public sources. Its software tests verify defined functions, not independent scientific validation.'),[link('MINERS : sources et preuves','MINERS: sources and evidence','miners/')]);
 if(/^(?:skywatch(?: ai)?|qu est ce que skywatch(?: ai)?|c est quoi skywatch(?: ai)?|what is skywatch(?: ai)?)$/.test(t))return result(tr('SkyWatch est un projet expérimental qui compare des observations à des références sur des plateformes aériennes, de surface et sous-marines. Les références MINERS ne constituent pas une identification automatique ni une preuve opérationnelle.','SkyWatch is an experimental project comparing observations with references on airborne, surface and underwater platforms. MINERS references do not establish automatic identification or operational proof.'),[link('SkyWatch : projet et limites','SkyWatch: project and limitations','technology/skywatch/')]);
 if(/^(?:oculus|qu est ce que oculus|c est quoi oculus|what is oculus|que peux tu (?:reellement )?faire|que sais tu (?:reellement |vraiment )?faire|quel est ton role|quelles sont tes (?:capacites|fonctions)|a quoi sers tu|what can you (?:really )?do|what are your capabilities|what is your role|es tu une (?:intelligence artificielle|ia)(?: autonome)?|are you an? (?:autonomous )?(?:ai|artificial intelligence))$/.test(t))return result(tr('Je suis OCULUS, le guide documentaire local de Lux Ferox. Je peux chercher des passages dans le corpus public, présenter leurs références et leur statut, orienter vers les rubriques et expliquer certaines notions à partir des textes indexés. Je ne suis pas un modèle génératif autonome et je n’exécute pas de recherche externe.','I am OCULUS, Lux Ferox’s local documentary guide. I can search the indexed public corpus, present excerpts with references and status, guide you to sections and explain selected topics using indexed texts. I am not an autonomous generative model and do not perform external research.'),[home,link('Assistant documentaire','Documentary assistant','ai/assistant/')]);
 if(/^(?:ou (?:sont|voir|trouver) (?:les |tes )?(?:realisations(?: artisanales)?|photos|oeuvres|galeries?)|where (?:are|can i see|can i find) (?:the |your )?(?:craft works|portfolio|photos|gallery)|galerie|portfolio)$/.test(t))return result(tr('La galerie rassemble les photographies des réalisations documentées. Les fiches patrimoniales indiquent leur provenance.','The portfolio contains photographs of documented works. Heritage records indicate their provenance.'),[link('Galerie des réalisations','Portfolio','craft/gallery/'),link('Fiches patrimoniales','Heritage records','craft/works/')]);
 if(/^(?:comment contacter (?:l auteur|francois mathieu|lux ferox)|how (?:can i |to )?contact (?:the author|francois mathieu|lux ferox))$/.test(t))return result(tr('Vous pouvez contacter l’auteur par Instagram ou courriel, à partir de la page dédiée.','You can contact the author via Instagram or email from the contact page.'),[link('Contact','Contact','craft/contact/')]);
 const craft=/\b(atelier|ateliers|fouet|fouets|artisanat|workshop|workshops|whip|whips|craft|stage|stages|formation|training)\b/.test(t);
 const enquiry=/\b(prix|tarif|tarifs|cout|combien|price|prices|cost|booking|book|reservation|reserver|inscription|devis|quote|stage|stages|training|contact)\b/.test(t);
 if((craft&&enquiry)||/^(?:contact|contacter l auteur|contacter lux ferox|how to contact|contact the author|contact lux ferox)$/.test(t))return result(tr('Le portail présente le patrimoine et les réalisations antérieures. Aucun tarif ni calendrier de stage n’est publié ; la production commerciale pour clients est actuellement inactive. Vous pouvez écrire à l’auteur via la page de contact.','The portal documents craft heritage and past works. No price list or workshop schedule is published; commercial production for clients is currently inactive. You can reach the author via the contact page.'),[{title:tr('Contact et échanges documentaires','Contact and documentary enquiries'),path:'craft/contact/'}]);
 if(/^(?:(?:est ce que )?(?:les |des |the |all )?(?:labs?|laboratoires?|laboratories|modules?)(?: (?:fonctionne(?:nt)?|marchent?|sont operationnels|sont actifs|work|working|status))?|(?:do|are) (?:the |all )?(?:labs?|modules?) (?:work|working|operational)|(?:etat|statut|status)(?: des| of)? (?:labs?|modules?|laboratoires?|oculus)|(?:oculus )?v1 0(?: 0)?|version)$/.test(t)){
  if(!release)return result(tr("L'inventaire de cette version n'a pas pu être vérifié. Je ne peux pas confirmer son état.","This release inventory could not be verified. I cannot confirm its status."));
  const c=release.counts;
  return result(tr("OCULUS "+release.version+" : "+release.reports.length+" rapports d'édition référencés, "+c.expanded_passages+" passages et "+c.expanded_concepts+" concepts. L'inventaire local a été vérifié ; ce n'est pas un test de disponibilité en direct. Aucun modèle n'est requis pour les consultations pédagogiques.","OCULUS "+release.version+": "+release.reports.length+" listed release reports, "+c.expanded_passages+" excerpts and "+c.expanded_concepts+" concepts. Local inventory verified; this is not a live availability test. Educational consultation requires no model."),
  [{title:tr("Inventaire de version","Release inventory"),path:"../consummatio/"+lang+".html"}]);
 }
 if(/^(?:les |the )?(?:labs?|laboratoires?|modules?) (?:c est quoi|a quoi ca sert|que font ils|what do they do)$/.test(t))
  return result(tr("Les laboratoires sont des outils documentaires et des démonstrations de calcul. Essaie « moyenne médiane » ou « données manquantes zéro » ici même.","The labs provide documentary tools and calculation demonstrations. Try 'mean median' or 'missing data zero' here."),[{title:tr("Centre des laboratoires","Laboratory directory"),path:"../orchestratio/"+lang+".html"}]);
 for(const [doc,pattern] of topics)if(pattern.test(t)){
  const matches=(cards||[]).filter(c=>c.document===doc);
  if(matches.length!==3)return result(tr("Les passages nécessaires ne sont pas disponibles ou vérifiés.","The required excerpts are unavailable or unverified."));
  return result(tr("Voici les passages de référence. Les calculs sont pédagogiques et leurs limites sont conservées.","Here are the reference excerpts. Calculations are educational and their limitations are retained."),[],matches);
 }
 return null;
}
async function verified(file,manifest,schema,withDigest=false){
 const [a,b]=await Promise.all([fetch(file,{credentials:'same-origin',cache:'no-cache'}),fetch(manifest,{credentials:'same-origin',cache:'no-cache'})]);
 if(!a.ok||!b.ok)throw Error('HTTP');
 const bytes=await a.arrayBuffer(),m=await b.json();
 const digest=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes)),v=>v.toString(16).padStart(2,'0')).join('');
 if(m.sha256!==digest||m.bytes!==bytes.byteLength||m.schema!==schema)throw Error('Integrity');
 const payload=JSON.parse(new TextDecoder('utf-8',{fatal:true}).decode(bytes));
 return withDigest?{payload,digest}:payload;
}
async function load(){
 const [release,memory]=await Promise.allSettled([
  verified('../consummatio/release.json','../consummatio/manifest.json','oculus.consummatio.manifest.v1'),
  verified('../expansio/memory/cards.json','../expansio/memory/manifest.json','oculus.memoria.manifest.v2')
 ]);
 const r=release.status==='fulfilled'?release.value:null,m=memory.status==='fulfilled'?memory.value:null;
 return {release:r?.schema==='oculus.consummatio.v1'&&r.promotion==='none'&&Array.isArray(r.reports)&&r.counts?r:null,
 cards:m?.schema==='oculus.memoria.v2'&&Array.isArray(m.cards)&&m.cards.length===54?m.cards.filter(c=>topics.some(([id])=>id===c.document)&&c.status==='editorial-synthesis'&&c.calculation_status==='reproduced-synthetic'&&/^notes\/[a-z0-9-]+\/#part-[123]$/.test(c.path)):[]};
}
async function loadSemantic(){
 const [memory,graph]=await Promise.all([
  verified('../expansio/memory/cards.json','../expansio/memory/manifest.json','oculus.memoria.manifest.v2',true),
  verified('../expansio/graph/graph.json','../expansio/graph/manifest.json','oculus.semantica.manifest.v1',true),
  import(new URL('../memoria/engine.js',location.href).href),
  import(new URL('../semantica/engine.js',location.href).href)
 ]);
 if(graph.payload.memoria_sha256!==memory.digest)throw Error('Graph/memory digest mismatch');
 const cards=root.Memoria.validate(memory.payload),checked=root.Semantica.validate(graph.payload,cards);
 // The synthesis module captures Memoria/Semantica at evaluation time. Import only after both are ready.
 await import(new URL('../synthesis/engine.js',location.href).href);
 const prepared=new Map();
 return {cards,graph:checked,find:(q,lang)=>root.Semantica.find(checked,q,lang),compose:(q,lang)=>{
  if(!prepared.has(lang))prepared.set(lang,root.Memoria.prepare(cards,lang));
  return root.Synthesis.compose(cards,checked,q,lang,prepared.get(lang));
 }};
}
const api={respond,load,loadSemantic};
if(typeof module!=='undefined'&&module.exports)module.exports=api;else root.OculusConsole=api;
})(typeof globalThis!=='undefined'?globalThis:this);
