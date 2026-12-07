/* Deterministic documentary proof layer. No network except manifest-bound public data. */
(function(root){
'use strict';
const normalize=s=>String(s||'').normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().replace(/æ/g,'ae').replace(/[^a-z0-9]+/g,' ').trim();
const conflict='0009-0004-1848-870X';
const historical='substack-e6a5a63c376ff510e4d4';
function match(question){
 const q=normalize(question);
 if(/\bconservatio\b|\b(?:manuscrits?|documents?|pdf|files?|manuscripts?)\b.*\b(?:prives?|private|non publics?|unpublished|confidentiels?|confidential|non publies?)\b|\b(?:prives?|private|non publics?|confidentiels?|confidential)\b.*\b(?:drive|manuscrits?|documents?|files?|manuscripts?)\b/.test(q))return 'private';
 const aboutAuthor=/\b(?:francois mathieu|lux ferox|ton createur|votre createur|ton auteur|l auteur|cet auteur|the author|this author|your creator|your author)\b/.test(q);
 if(/\b0009 0004 1848 870x\b/.test(q)||(/\borcid\b/.test(q)&&aboutAuthor))return 'identity';
 if(/\bsynapse icu\b|\bmana project lab\b|\bhermann hesse\b/.test(q))return 'homonym';
 const ai=/\b(?:deepmind(?: core)?|qwen)\b/.test(q);
 const evaluation=/\b(?:valid[a-z]*|review[a-z]*|relectur[a-z]*|evalu[a-z]*|pairs?|peer|certifi[a-z]*|approuv[a-z]*|approv[a-z]*|endors[a-z]*|reconnu[a-z]*|recogniz[a-z]*|recognis[a-z]*|garanti[a-z]*|guarantee[a-z]*)\b/.test(q);
 const method=/^(?:comment|how|explique[a-z]*|explain|quelles? methodes|what (?:numerical )?methods)\b/.test(q);
 const actualClaim=/\b(?:did|has|was|were|a t il|a t elle|ont ils|a approuve|a valide|a certifie|est ce que|validated|approved|endorsed|validated by|valide par)\b/.test(q);
 if(ai&&evaluation&&(!method||actualClaim)&&(/^(?:validation|qwen validation|deepmind validation)\b/.test(q)||actualClaim||/\b(?:institutionnel[a-z]*|institutional|peer review|pairs|lux ferox|conclusions?|manuscrit|manuscript|the work|ces travaux|cette etude)\b/.test(q)))return 'review';
 const bibliography=/\b(?:doi|zenodo|notice|record|source|provenance|pdf|bibliograph[a-z]*|identifier|identifiant|version|reference|citation)\b/.test(q);
 const locate=/\b(?:ou sont|ou trouver|ou se trouve|ou puis je trouver|where (?:can i find|is|are)|find the|lien vers|link to)\b/.test(q);
 if(/\b(?:qhf|quantum holographic)\b/.test(q)&&/\b(?:computational|computationnel[a-z]*|numerical|numerique[a-z]*|instabilit[a-z]*)\b/.test(q)&&(/^(?:qhf computational|quantum holographic framework computational)$/.test(q)||bibliography||locate))return 'qhf';
 if(/\bdaemon\b/.test(q)){
   const direct=/^(?:daemon|le daemon|the daemon)$/.test(q);
   const isbn=/\b(?:isbn|numero international|international book number|identifiants? bibliographiques?|bibliographic identifiers?)\b/.test(q);
   const asin=/\basin\b/.test(q);
   const doi=/\bdoi\b/.test(q);
   if(direct||isbn||asin||doi)return 'book';
 }
 if(/\b(?:aaro 2024|the aaro 2024 report|rapport aaro 2024)\b/.test(q)&&/\b(?:doi|zenodo|version|pdf|notice|record)\b/.test(q))return 'external';
 if(/\b(?:odni|director of national intelligence)\b/.test(q)&&/\b(?:fy2023|fy 2023|2023)\b/.test(q))return 'odni';
 return null;
}
function result(level,text,links=[]){return {proofLevel:level,state:level==='no_match'||level==='ambiguous_identity'?'unknown':'documentary',clip:null,links,documents:[],excerpts:[],evidence:[],capability:'proof',text};}
function answer(question,lang,data){
 const fr=lang==='fr',tr=(a,b)=>fr?a:b,key=match(question);
 if(!key)return null;
 const link=(title,path)=>({title,path});
 if(key==='private')return result('no_match',tr('Ces archives privées ne sont pas admises dans le corpus public. Aucun contenu, emplacement privé ou identifiant de fichier ne peut être fourni.','These private archives are not admitted to the public corpus. No private contents, location or file identifier can be supplied.'));
 if(key==='identity')return result('ambiguous_identity',tr('Attribution ORCID refusée : cet identifiant correspond à un nom public discordant. Aucun ORCID de François Mathieu n’est confirmé dans ce registre.','ORCID attribution refused: this identifier has a conflicting public name. No ORCID for François Mathieu is confirmed in this register.'),[link(tr('Profil du portail','Portal profile'),'about/')]);
 if(key==='homonym')return result('ambiguous_identity',tr('Ces noms ne constituent pas une identité équivalente à celle de François Mathieu, auteur de Lux Ferox. Je ne fusionne pas ces profils.','These names do not establish an equivalent identity to François Mathieu, author of Lux Ferox. I do not merge these profiles.'),[link(tr('Profil du portail','Portal profile'),'about/')]);
 if(key==='review')return result('external_only',tr('Une relecture ou un test assisté par DeepMind Core ou Qwen ne démontre ni validation institutionnelle ni évaluation académique indépendante par les pairs. Les mentions historiques restent à examiner.','AI-assisted review or testing by DeepMind Core or Qwen does not establish institutional validation or independent academic peer review. Historical statements still require review.'),[link(tr('Méthode et limites','Method and limitations'),'research/methodology/')]);
 if(!data)return result('no_match',tr('Les registres publics nécessaires ne sont pas disponibles ou leur intégrité n’est pas confirmée. Je ne complète pas par approximation.','The required public registers are unavailable or their integrity is not confirmed. I will not fill the gap by guessing.'));
 if(key==='odni'){
   const matches=(data.library?.entries||[]).flatMap(e=>(e.records||[]).filter(r=>r.archive_record_id==='odni-fy2023'&&r.publication_status==='approved'&&r.rights_class==='official-public-record'&&r.approved_sha256===e.sha256).map(r=>({e,r})));
   if(matches.length!==1)return result('no_match',tr('Notice ODNI admise non retrouvée.','Admitted ODNI record not found.'));
   const {e,r}=matches[0];
   return result('exact_match',tr('Rapport ODNI / DoD, exercice 2023 : ','ODNI / DoD fiscal year 2023 report: ')+r.title+' · '+r.edition+' · '+e.page_count+tr(' pages physiques. Provenance officielle : ',' physical pages. Official provenance: ')+r.provenance+' · SHA-256 : '+e.sha256+tr('. Notice de bibliothèque admise ; le contenu n’est pas évalué ici ni ajouté à l’index vectoriel.','. Admitted library record; content is not evaluated here or added to the vector index.'),[link(tr('Bibliothèque technique','Technical library'),'library/')]);
 }
 if(key==='book'){
   const book=data.catalogue?.books?.find(b=>b.slug==='daemon');
   if(!book)return result('no_match',tr('Notice indisponible.','Record unavailable.'));
   const normalized=normalize(question);
   if(/\bdoi\b/.test(normalized)&&!/\bisbn\b|\basin\b/.test(normalized))return result('no_match',tr('Aucun DOI de DÆMON n’est confirmé dans le catalogue public.','No DÆMON DOI is confirmed in the public catalogue.'),[link('DÆMON','books/daemon/')]);
   if(/\basin\b/.test(normalized)&&!/\bisbn\b/.test(normalized)){
     const entries=Object.entries(book.editions||{}).flatMap(([l,e])=>[e,...(e.additional_formats||[])].filter(x=>/^[A-Z0-9]{10}$/.test(x.asin||'')).map(x=>l.toUpperCase()+' '+x.format+' : '+x.asin));
     if(!entries.length)return result('no_match',tr('Aucun ASIN disponible.','No ASIN available.'));
     return result('exact_match',tr('ASIN déclarés par l’auteur ; confirmation commerciale indépendante non établie : ','Author-reported ASINs; independent commercial confirmation not established: ')+entries.join(' · '),[link('DÆMON','books/daemon/')]);
   }
   const rows=Object.entries(book.editions||{}).filter(([l,e])=>['fr','en'].includes(l)&&/^\d{13}$/.test(e.isbn||''));
   if(rows.length!==2)return result('no_match',tr('Éditions incomplètes.','Incomplete editions.'));
   const values=rows.map(([l,e])=>l.toUpperCase()+' : '+e.isbn+' ('+(e.isbn_status==='isbn_verified_commercial'&&e.isbn_evidence?.evidence_url?tr('notice tierce corroborée','third-party record corroborated'):tr('déclaré par l’auteur ; clé valide ; confirmation commerciale non établie','author-reported; valid checksum; commercial confirmation not established'))+')');
   return result('exact_match',tr('ISBN-13 de DÆMON : ','DÆMON ISBN-13: ')+values.join(' · '),[link('DÆMON','books/daemon/')]);
 }
 const p=data.research?.publications?.find(p=>p.id===(key==='qhf'?'qhf-computational':'aaro'));
 if(!p)return result('no_match',tr('Notice non disponible.','Record unavailable.'));
 const links=[link(tr('Catalogue scientifique','Research catalogue'),'research/publications/#'+p.id)];
 if(key==='qhf'){
   const candidates=(p.contained_in_record||[]).filter(r=>r.match_status==='candidate_unmatched'&&Number.isInteger(r.record_id));
   if(!candidates.length)return result('no_match',tr('Aucun rattachement exact confirmé.','No exact mapping confirmed.'),links);
   return result('candidate_match',tr('QHF Computational : fichier candidat signalé dans des dépôts collectifs Zenodo ','QHF Computational: candidate file listed in collective Zenodo deposits ')+candidates.map(r=>r.record_id).join(', ')+tr('. Statut candidate_unmatched : version du manuscrit non confirmée, octets non vérifiés, aucun DOI autonome attribué.','. Status candidate_unmatched: manuscript version unconfirmed, bytes unverified, no standalone DOI assigned.'),links);
 }
 if(p.external_notice?.status==='title_author_date_corroborated_version_unconfirmed')return result('external_only',tr('Notice externe corroborée sur le titre, l’auteur et la date. Version du manuscrit et intégrité du fichier non confirmées.','External record corroborated by title, author and date. Manuscript version and file integrity unconfirmed.'),links);
 return result('no_match',tr('Aucune notice externe confirmée.','No confirmed external record.'),links);
}
function blocked(value){
 const s=JSON.stringify(value)||'';
 return s.toLowerCase().includes(conflict.toLowerCase())||s.includes(historical)||/\bCONSERVATIO-PRIVE\b/i.test(s);
}
function finalize(response,lang){
 if(!response)return response;
 if(blocked(response))return result('no_match',lang==='fr'?'Un extrait contient une attribution historique contestée ou une référence exclue. Consulte les notices corrigées ; aucune attribution certaine n’est fournie.':'An excerpt contains a disputed historical attribution or excluded reference. Consult the corrected records; no certain attribution is supplied.');
 if(response.proofLevel)return response;
 const level=['unknown','unavailable'].includes(response.state)?'no_match':response.documents?.length||response.excerpts?.length?'candidate_match':null;
 return level?{...response,proofLevel:level}:response;
}
async function load(manifest,manifestUrl){
 const read=async name=>{
   const meta=manifest.files.find(x=>x.path===name);
   if(!meta||!root.crypto?.subtle)throw Error('Missing integrity record');
   const r=await root.fetch(new URL(name,manifestUrl),{credentials:'same-origin',cache:'no-cache'});
   if(!r.ok)throw Error('HTTP');
   const b=await r.arrayBuffer();
   const digest=Array.from(new Uint8Array(await root.crypto.subtle.digest('SHA-256',b)),x=>x.toString(16).padStart(2,'0')).join('');
   if(b.byteLength!==meta.bytes||digest!==meta.sha256)throw Error('Registry integrity mismatch');
   return JSON.parse(new TextDecoder('utf-8',{fatal:true}).decode(b));
 };
 const [catalogue,research,library]=await Promise.all([read('catalogue.json'),read('research.json'),read('technical-library/index.json')]);
 return {catalogue,research,library};
}
const api={match,answer,blocked,finalize,load};
if(typeof module!=='undefined'&&module.exports)module.exports=api;else root.OculusProof=api;
})(typeof globalThis!=='undefined'?globalThis:this);
