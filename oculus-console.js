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
async function verified(file,manifest,schema){
 const [a,b]=await Promise.all([fetch(file,{credentials:'same-origin'}),fetch(manifest,{credentials:'same-origin'})]);
 if(!a.ok||!b.ok)throw Error('HTTP');
 const bytes=await a.arrayBuffer(),m=await b.json();
 const digest=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes)),v=>v.toString(16).padStart(2,'0')).join('');
 if(m.sha256!==digest||m.bytes!==bytes.byteLength||m.schema!==schema)throw Error('Integrity');
 return JSON.parse(new TextDecoder('utf-8',{fatal:true}).decode(bytes));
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
const api={respond,load};
if(typeof module!=='undefined'&&module.exports)module.exports=api;else root.OculusConsole=api;
})(typeof globalThis!=='undefined'?globalThis:this);
