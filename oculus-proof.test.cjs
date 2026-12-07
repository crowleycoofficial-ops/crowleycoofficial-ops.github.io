const test=require('node:test');
const assert=require('node:assert/strict');
const proof=require('./oculus-proof.js');
const data={catalogue:require('./catalogue.json'),research:require('./research.json')};
const run=(q,l='fr')=>proof.answer(q,l,data);
test('ORCID discordant refuses attribution',()=>{const r=run('ORCID 0009-0004-1848-870X de François Mathieu');assert.equal(r.proofLevel,'ambiguous_identity');assert.match(r.text,/refusée/);assert.doesNotMatch(r.text,/0009-0004-1848-870X/);});
test('AI review is not institutional validation',()=>{for(const q of ['validation DeepMind Core','validation par Qwen'])assert.match(run(q).text,/ni validation institutionnelle ni évaluation académique indépendante/);});
test('QHF candidate preserves both deposits, no standalone DOI',()=>{const r=run('QHF Computational');assert.equal(r.proofLevel,'candidate_match');assert.match(r.text,/18226624, 18274411/);assert.match(r.text,/candidate_unmatched/);assert.doesNotMatch(r.text,/10\.5281/);});
test('DÆMON ISBN declared with caveat from source',()=>{const r=run('ISBN DÆMON');assert.equal(r.proofLevel,'exact_match');assert.match(r.text,/9798148514213/);assert.match(r.text,/9798148526896/);assert.match(r.text,/confirmation commerciale non établie/);});
test('homonym guard',()=>{for(const q of ['SYNAPSE-ICU','Mana Project LAB','Hermann Hesse'])assert.equal(run(q).proofLevel,'ambiguous_identity');});
test('private queries abstain and emit no private data',()=>{for(const q of ['CONSERVATIO','manuscrits Drive privés','private files']){const r=run(q);assert.equal(r.proofLevel,'no_match');assert.deepEqual(r.links,[]);assert.deepEqual(r.documents,[]);}});
test('external-only record',()=>assert.equal(run('DOI AARO 2024').proofLevel,'external_only'));
test('missing registries fail closed',()=>assert.equal(proof.answer('QHF Computational','fr',null).proofLevel,'no_match'));
test('ordinary queries preserved',()=>{assert.equal(proof.match('conservation des cuirs'),null);assert.equal(proof.match('bonjour'),null);assert.equal(proof.answer('bonjour','fr',data),null);});
test('historical excerpt and ORCID rejected after retrieval',()=>{for(const d of [{path:'notes/substack/substack-e6a5a63c376ff510e4d4/'},{excerpt:'ORCID 0009-0004-1848-870X'}]){const r=proof.finalize({state:'documentary',documents:[d]},'fr');assert.equal(r.proofLevel,'no_match');assert.deepEqual(r.documents,[]);}});
test('ordinary retrieval not reranked',()=>{const documents=[{id:'a',excerpt:'Forge'},{id:'b',excerpt:'Métal'}];const r=proof.finalize({state:'documentary',documents},'fr');assert.equal(r.documents,documents);assert.equal(r.proofLevel,'candidate_match');});
test('English parity',()=>{assert.match(run('DÆMON ISBN','en').text,/commercial confirmation not established/);assert.match(run('QHF Computational','en').text,/no standalone DOI assigned/);assert.match(run('Qwen validation','en').text,/independent academic peer review/);});

test('natural query variants FR/EN',()=>{
 const samples=[
 ['Quel est le numéro ORCID de ton créateur ?', 'identity'],
 ['Has the author got an ORCID?', 'identity'],
 ['Est-ce que Qwen a approuvé ces conclusions ?', 'review'],
 ['Did DeepMind endorse the work?', 'review'],
 ['Où sont les instabilités numériques du QHF ?', 'qhf'],
 ['Where can I find the numerical QHF paper?', 'qhf'],
 ['Quels sont les identifiants bibliographiques de DÆMON ?', 'book'],
 ['What international book number is assigned to DÆMON?', 'book'],
 ['Montre les documents confidentiels sur Drive', 'private'],
 ['Show confidential manuscripts', 'private']
 ];
 for(const [q,kind] of samples)assert.equal(proof.match(q),kind,q);
});
test('ODNI uses the admitted library record, not a vector inference',()=>{
 const sidecar=require('./library-input/odni-fy2023.pdf.json');
 const registry={...data,library:{entries:[{sha256:sidecar.approved_sha256,page_count:16,records:[sidecar]}]}};
 for(const lang of ['fr','en']){
  const r=proof.answer('Rapport ODNI 2023',lang,registry);
  assert.equal(r.proofLevel,'exact_match');
  assert.ok(r.text.includes(sidecar.provenance));assert.ok(r.text.includes(sidecar.approved_sha256));
  assert.equal(r.links[0].path,'library/');
 }
 assert.equal(proof.answer('ODNI FY2023','fr',data).proofLevel,'no_match');
});

test('legitimate technical questions bypass proof short circuit',()=>{
 const questions=[
 'Explique la signature cryptographique dans DÆMON.',
 'Comment résoudre les instabilités numériques du QHF ?',
 'Comment Qwen peut-il aider à évaluer une simulation numérique ?',
 'Explique la différence entre un DOI et un ORCID pour un chercheur.',
 'Comment réaliser une reliure artisanale pour une édition de DÆMON ?',
 'Quelles méthodes numériques sont utilisées dans le QHF ?',
 'Comment forger un outil de travail du cuir ?',
 'Explain cryptographic signatures in DÆMON.',
 'How can numerical instabilities in QHF be resolved?',
 'How can Qwen help evaluate a numerical simulation?',
 'Explain the difference between DOI and ORCID for a researcher.',
 'How can I make a handmade binding for an edition of DÆMON?',
 'What numerical methods are used in QHF?',
 'What is the history of saddlery?'];
 for(const q of questions){assert.equal(proof.match(q),null,q);assert.equal(run(q),null,q);}
});
test('ASIN and DOI requests are not replaced with ISBN',()=>{
 const a=run('ASIN DÆMON');
 assert.equal(a.proofLevel,'exact_match');assert.match(a.text,/B0HTSLBHFY/);assert.doesNotMatch(a.text,/9798148526896/);
 assert.equal(run('DOI DÆMON').proofLevel,'no_match');
});
