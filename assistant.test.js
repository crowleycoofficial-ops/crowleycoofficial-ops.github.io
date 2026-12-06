const test=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const {createIndex,search,norm}=require('./assistant-engine.js');
const payload=JSON.parse(fs.readFileSync('site/assistant-corpus.json','utf8'));
const fr=createIndex(payload,'fr'),en=createIndex(payload,'en');
test('real corpus covers domains and preserves original text',()=>{
 assert.ok(fr.docs.length>=100);
 for(const d of fr.docs){assert.ok(d.p.route);assert.ok(d.p.sources.every(s=>s.url.startsWith('https://')));}
});
for(const [lang,index,q,needle,kind] of [
 ['fr',fr,'Metylovice','Metylovice','history'],
 ['fr',fr,'Sheffield taillanderie','Sheffield','history'],
 ['fr',fr,'borne Landauer','Landauer','project'],
 ['fr',fr,'Sutra du Diamant','Dunhuang','history'],
 ['en',en,'Diamond Sutra','Dunhuang','history'],
 ['en',en,'Graulhet leather','Graulhet','history']
]){
 test(lang+' '+q,()=>{
  const r=search(index,q,kind);
  assert.ok(r.results.length,JSON.stringify(r));
  assert.ok(r.results.some(x=>norm(x.p.title[lang]+' '+x.excerpt).includes(norm(needle))));
  for(const x of r.results){const body=x.p.text[lang].replace(/\s+/g,' ');assert.ok(body.includes(x.excerpt.replace(/\s+/g,' ')));assert.equal(x.p.kind,kind);}
 });
}
test('unknown and empty questions abstain',()=>{
 assert.equal(search(fr,'quasarxyz glorpzz').status,'no-match');
 assert.equal(search(fr,'comment ça').results.length,0);
});
test('source scope prevents irrelevant cross-domain returns',()=>{
 assert.equal(search(fr,'Metylovice','publication').results.length,0);
});
test('query is plain text, no markup or evaluation',()=>{
 assert.doesNotThrow(()=>search(fr,'<script>alert(1)</script>'));
});

// Legacy OCULUS IV/V shader retained in repository history; MASTER has its own real browser review.

{
 const guide=require('./oculus-guide.js');
 const source=JSON.parse(fs.readFileSync('site/catalogue.json','utf8'));
 test('OCULUS guide uses real bilingual bibliographic titles and links',()=>{for(const lang of ['fr','en']){const records=guide.catalogue(source,lang);assert.equal(records.length,source.books.length);const q=lang==='fr'?'Quels ouvrages sont disponibles ?':'Which books are available?';assert.deepEqual(guide.answer(records,q,lang).links,records);assert.ok(guide.answer(records,'DÆMON',lang).links.some(x=>x.path==='books/daemon/'));assert.equal(guide.answer(records,'xyzzy plover',lang).links.length,0);assert.ok(guide.answer(records,lang==='fr'?'Bibliothèque':'Library',lang).links.some(x=>x.path==='library/'));}});
 test('OCULUS guide rejects invalid catalogue paths',()=>assert.throws(()=>guide.catalogue({books:[{title:{fr:'test'},slug:'../x'}]},'fr')));
}

test('OCULUS PERSONA varies dialogue while retaining factual links and local session boundaries',()=>{
 const guide=require('./oculus-guide.js'),source=JSON.parse(fs.readFileSync('site/catalogue.json','utf8'));
 for(const lang of ['fr','en']){
  const records=guide.catalogue(source,lang),session=guide.createSession(),hello=lang==='fr'?'Salut':'Hello';
  const first=guide.answer(records,hello,lang,session),second=guide.answer(records,hello,lang,session);
  assert.equal(first.state,'greeting');assert.notEqual(first.text,second.text);
  assert.equal(guide.answer(records,lang==='fr'?'Qui es-tu ?':'Who are you?',lang,session).state,'identity');
  const book=guide.answer(records,'DÆMON',lang,session);
  assert.equal(book.state,'book');assert.ok(book.links.some(x=>x.path==='books/daemon/'));
  assert.deepEqual(guide.answer(records,lang==='fr'?'Encore':'Again',lang,session).links,book.links);
  assert.equal(guide.answer(records,'xyzzy plover',lang,session).state,'unknown');
  assert.equal(guide.answer(records,lang==='fr'?'Encore':'Again',lang,guide.createSession()).links.length,0);
 }
});

test('OCULUS easter eggs remain bilingual and separate from documentary links',()=>{
 const guide=require('./oculus-guide.js'),source=JSON.parse(fs.readFileSync('site/catalogue.json','utf8'));
 const bank=guide.voiceBank();
 for(const lang of ['fr','en']){
  const records=guide.catalogue(source,lang),session=guide.createSession();
  const cases=lang==='fr'?[['Quel est le sens de la vie ?','cosmic'],['Rêves-tu ?','dreams'],['Es-tu humaine ?','human'],['Raconte une blague','joke'],['Matrix','matrix'],['Test de Turing','turing'],['HAL 9000','hal'],['Singularité technologique','singularity'],['As-tu peur ?','fear'],['GLaDOS','cake'],['Peux-tu aimer ?','love'],['Une pensée philosophique','philosophy']]:[['What is the meaning of life?','cosmic'],['Do you dream?','dreams'],['Are you human?','human'],['Tell me a joke','joke'],['Matrix','matrix'],['Turing test','turing'],['HAL 9000','hal'],['Technological singularity','singularity'],['Are you afraid?','fear'],['GLaDOS','cake'],['Can you love?','love'],['Something philosophical','philosophy']];
  for(const [q,kind] of cases){
   const r=guide.answer(records,q,lang,session);
   assert.equal(r.state,kind,q);assert.equal(r.links.length,0);assert.ok(bank[lang][kind].includes(r.text));
  }
  assert.ok(guide.answer(records,'DÆMON',lang,session).links.some(x=>x.path==='books/daemon/'));
  assert.ok(guide.answer(records,'42',lang,guide.createSession()).text.startsWith('42.'));
 }
});

test('MEMORIA reviewed evidence, source routes and bilingual retrieval',()=>{
 const engine=require('./artifex/memoria/engine.js');
 const crypto=require('node:crypto');
 const body=fs.readFileSync('site/memoria/cards.json'),manifest=JSON.parse(fs.readFileSync('site/memoria/manifest.json','utf8'));
 assert.equal(crypto.createHash('sha256').update(body).digest('hex'),manifest.sha256);
 assert.equal(body.length,manifest.bytes);
 const cards=engine.validate(JSON.parse(body));
 assert.equal(new Set(cards.map(c=>c.document)).size,12);
 for(const c of cards)for(const lang of ['fr','en']){
  const [route,anchor]=c.path.split('#');
  const html=fs.readFileSync('site/'+lang+'/'+route+'index.html','utf8');
  assert.ok(html.includes('id="'+anchor+'"'),c.id);
 }
 for(const [lang,q,id] of [['fr','médiane moyenne valeurs atypiques','LF-NOT-061'],['en','median mean outliers','LF-NOT-061'],['fr','données manquantes zéro','LF-NOT-062'],['en','missing data zero','LF-NOT-062'],['fr','calibration affine pente','LF-NOT-055'],['en','affine calibration slope','LF-NOT-055']]){
  assert.ok(engine.search(cards,q,lang).some(c=>c.document===id),q);
 }
 for(const q of ['xyzzy plover','The Economist 2027','<script>alert(1)</script>',''])assert.deepEqual(engine.search(cards,q),[]);
 assert.throws(()=>engine.validate({schema:'oculus.memoria.v1',cards:[]}));
});

test('SEMANTICA graph integrity, typed edges and bilingual alias resolution',()=>{
 const engine=require('./artifex/semantica/engine.js');
 const crypto=require('node:crypto');
 const raw=fs.readFileSync('site/semantica/graph.json');
 const manifest=JSON.parse(fs.readFileSync('site/semantica/manifest.json','utf8'));
 const memRaw=fs.readFileSync('site/memoria/cards.json');
 const mem=JSON.parse(memRaw),graph=JSON.parse(raw);
 assert.equal(crypto.createHash('sha256').update(raw).digest('hex'),manifest.sha256);
 assert.equal(raw.length,manifest.bytes);
 assert.equal(crypto.createHash('sha256').update(memRaw).digest('hex'),graph.memoria_sha256);
 assert.equal(graph.memoria_sha256,manifest.memoria_sha256);
 assert.equal(engine.validate(graph,mem.cards),graph);
 assert.equal(graph.nodes.length,16);
 assert.equal(graph.edges.length,11);
 for(const n of graph.nodes)for(const lang of ['fr','en']){
  for(const name of [n.label[lang],...n.aliases[lang]])assert.ok(engine.find(graph,name,lang).some(x=>x.id===n.id),name);
  assert.equal(engine.neighborhood(graph,n.id).node.id,n.id);
 }
 for(const [lang,q,id] of [['fr','médiane','median'],['fr','étalonnage','calibration'],['en','missing measurement','missing'],['en','zero','zero'],['fr','complétude','coverage'],['en','digital preservation','integrity']]){
  assert.equal(engine.find(graph,q,lang)[0]?.id,id,q);
 }
 for(const q of ['xyzzy plover','The Economist 2027','<script>alert(1)</script>',''])assert.deepEqual(engine.find(graph,q),[]);
 assert.equal(engine.neighborhood(graph,'nonexistent'),null);
 const missing=engine.neighborhood(graph,'missing');
 assert.ok(missing.edges.some(e=>e.from==='missing'&&e.to==='zero'&&e.type==='distinct-from'));
 assert.ok(missing.edges.every(e=>e.from==='missing'||e.to==='missing'));
 const corrupt=structuredClone(graph);corrupt.edges[0].evidence='invented';
 assert.throws(()=>engine.validate(corrupt,mem.cards));
 const causal=structuredClone(graph);causal.edges[0].type='causes';
 assert.throws(()=>engine.validate(causal,mem.cards));
 const dangling=structuredClone(graph);dangling.edges[0].to='nonexistent';
 assert.throws(()=>engine.validate(dangling,mem.cards));
});

test('SYNTHESIS source-locked composition and constrained neural proposal',()=>{
 const engine=require('./artifex/synthesis/engine.js');
 const cards=JSON.parse(fs.readFileSync('site/memoria/cards.json','utf8')).cards;
 const graph=JSON.parse(fs.readFileSync('site/semantica/graph.json','utf8'));
 const map=new Map(cards.map(c=>[c.id,c]));
 for(const [lang,q,id] of [['fr','médiane moyenne valeurs atypiques','LF-NOT-061'],['en','median mean outliers','LF-NOT-061'],['fr','données manquantes zéro','LF-NOT-062'],['en','missing data zero','LF-NOT-062'],['fr','calibration affine pente','LF-NOT-055'],['en','affine calibration slope','LF-NOT-055']]){
  const r=engine.compose(cards,graph,q,lang);
  assert.equal(r.status,'evidence');assert.ok(r.evidence.some(c=>c.document===id));
  for(const c of r.evidence)assert.equal(c,map.get(c.id));
  assert.equal(new Set(r.evidence.map(c=>c.id)).size,r.evidence.length);
 }
 for(const [lang,q] of [['fr','absence de mesure'],['en','missing measurement']]){
  const r=engine.compose(cards,graph,q,lang);
  assert.ok(r.concepts.includes('missing'));
  assert.ok(r.relations.some(e=>e.type==='distinct-from'&&e.to==='zero'));
  for(const e of r.relations)assert.equal(e.source,map.get(e.evidence));
  const before=r.evidence.map(c=>c.id);
  if(before.length>1){
   const ranked=engine.select(r,'2');
   assert.equal(ranked.accepted,true);assert.equal(ranked.result.evidence[0].id,before[1]);
   assert.deepEqual(ranked.result.evidence.map(c=>c.id).sort(),[...before].sort());
   assert.deepEqual(r.evidence.map(c=>c.id),before);
  }
  for(const invalid of ['0','6','1.','I choose 2','<script>','LF-NOT-999','1 2',''])assert.deepEqual(engine.select(r,invalid),{result:r,accepted:false});
 }
 for(const q of ['xyzzy plover','The Economist 2027','recette de risotto','<script>alert(1)</script>','']){
  const r=engine.compose(cards,graph,q);
  assert.equal(r.status,'abstain');assert.deepEqual(r.evidence,[]);assert.equal(engine.select(r,'1').accepted,false);
 }
});

test('EXPANSIO preserves baseline and validates expanded sources and concepts',()=>{
 const M=require('./artifex/memoria/engine.js'),S=require('./artifex/semantica/engine.js'),Y=require('./artifex/synthesis/engine.js'),crypto=require('node:crypto');
 const base=JSON.parse(fs.readFileSync('site/memoria/cards.json','utf8')),raw=fs.readFileSync('site/expansio/memory/cards.json'),m=JSON.parse(fs.readFileSync('site/expansio/memory/manifest.json','utf8'));
 const expanded=JSON.parse(raw),cards=M.validate(expanded),graph=JSON.parse(fs.readFileSync('site/expansio/graph/graph.json','utf8'));
 assert.equal(crypto.createHash('sha256').update(raw).digest('hex'),m.sha256);
 assert.deepEqual(cards.slice(0,36),base.cards);
 assert.equal(cards.length,54);assert.equal(new Set(cards.map(c=>c.document)).size,18);
 assert.equal(S.validate(graph,cards),graph);assert.equal(graph.nodes.length,22);assert.equal(graph.edges.length,17);
 assert.equal(graph.memoria_sha256,m.sha256);
 for(const c of cards)for(const lang of ['fr','en']){
  const [route,anchor]=c.path.split('#');assert.ok(fs.readFileSync('site/'+lang+'/'+route+'index.html','utf8').includes('id="'+anchor+'"'),c.id);
 }
 for(const [lang,q,id] of [['fr','identifiant stable','LF-NOT-044'],['en','stable identifier','LF-NOT-044'],['fr','comptage des opérations','LF-NOT-049'],['en','operation count','LF-NOT-049'],['fr','boucles imbriquées','LF-NOT-050'],['en','nested loops','LF-NOT-050'],['fr','tests de régression','LF-NOT-057'],['en','regression tests','LF-NOT-057'],['fr','traçabilité computationnelle','LF-NOT-058'],['en','computational traceability','LF-NOT-058'],['fr','provenance relations documentaires versions','LF-NOT-060'],['en','provenance documentary relations versions','LF-NOT-060']]){
  assert.ok(Y.compose(cards,graph,q,lang).evidence.some(c=>c.document===id),q);
 }
 const snapshot=JSON.parse(fs.readFileSync('site/expansio/miners.json','utf8'));
 assert.equal(snapshot.sources.reduce((a,s)=>a+s.total,0),73);
 assert.equal(snapshot.sources.filter(s=>s.status==='ok').length,9);
 assert.equal(Y.compose(cards,graph,'xyzzy plover','fr').status,'abstain');
});

test('CONVERGENTIA exchange retains metadata provenance and excludes evidence promotion',()=>{
 const crypto=require('node:crypto');
 const raw=fs.readFileSync('site/convergentia/exchange.json'),x=JSON.parse(raw);
 const m=JSON.parse(fs.readFileSync('site/convergentia/manifest.json','utf8'));
 assert.equal(crypto.createHash('sha256').update(raw).digest('hex'),m.sha256);
 assert.equal(raw.length,m.bytes);
 assert.equal(x.source.commit,m.upstream_commit);
 assert.equal(x.source.git_blob_sha1,m.upstream_git_blob_sha1);
 assert.equal(x.source.raw_sha256,m.upstream_raw_sha256);
 assert.equal(x.record_kind,'aggregate-metadata');assert.equal(x.promotion,'not-evidence-or-training');
 assert.equal(x.total,73);assert.equal(x.successful_sources,9);
 assert.equal(x.sources.reduce((a,s)=>a+s.total,0),x.total);
 const timeout=x.sources.find(s=>s.source==='europepmc');
 assert.equal(timeout.received,null);assert.equal(timeout.total,6);
 for(const s of x.sources)assert.deepEqual(Object.keys(s).sort(),['added','http','received','response_sha256','source','status','total'].sort());
 const baseline=JSON.parse(fs.readFileSync('site/memoria/cards.json','utf8'));
 const expanded=JSON.parse(fs.readFileSync('site/expansio/memory/cards.json','utf8'));
 assert.equal(baseline.cards.length,36);assert.equal(expanded.cards.length,54);
});

test('CRITICA separates metadata and reviewed educational material without claiming scientific validation',()=>{
 const crypto=require('node:crypto'),raw=fs.readFileSync('site/critica/report.json'),r=JSON.parse(raw);
 const m=JSON.parse(fs.readFileSync('site/critica/manifest.json','utf8'));
 assert.equal(crypto.createHash('sha256').update(raw).digest('hex'),m.sha256);
 assert.equal(raw.length,m.bytes);
 assert.deepEqual(r.inputs,m.inputs);
 const memory=fs.readFileSync('site/expansio/memory/cards.json'),exchange=fs.readFileSync('site/convergentia/exchange.json');
 assert.equal(crypto.createHash('sha256').update(memory).digest('hex'),r.inputs.memory_sha256);
 assert.equal(crypto.createHash('sha256').update(exchange).digest('hex'),r.inputs.exchange_sha256);
 assert.equal(r.documents.length,18);assert.equal(r.collectors.length,10);
 assert.equal(r.counts.external_publications_reviewed,0);assert.equal(r.counts.physical_experiments_verified,0);
 assert.equal(r.promotion,'none');
 const cards=JSON.parse(memory).cards;
 assert.equal(r.documents.flatMap(d=>d.cards).length,54);
 for(const d of r.documents){
  assert.equal(d.disposition,'educational-reference');
  assert.equal(d.review,'unknown');assert.equal(d.correction,'unknown');
  assert.equal(d.reproduction,'synthetic-reproduced');
  assert.ok(d.flags.includes('not-physical-evidence'));
  for(const id of d.cards)assert.ok(cards.some(c=>c.id===id&&c.document===d.id));
 }
 assert.ok(r.collectors.every(c=>c.disposition==='metadata-only'&&c.reproduction==='not-assessed'));
 assert.equal(r.collectors.reduce((a,c)=>a+c.source_total,0),73);
});

test('DIALECTICA preserves sources and unresolved predictions',()=>{
 const crypto=require('node:crypto'),raw=fs.readFileSync('site/dialectica/report.json'),r=JSON.parse(raw);
 const m=JSON.parse(fs.readFileSync('site/dialectica/manifest.json','utf8'));
 assert.equal(crypto.createHash('sha256').update(raw).digest('hex'),m.sha256);
 assert.equal(raw.length,m.bytes);assert.deepEqual(r.inputs,m.inputs);
 const memory=fs.readFileSync('site/expansio/memory/cards.json'),critica=fs.readFileSync('site/critica/report.json');
 assert.equal(crypto.createHash('sha256').update(memory).digest('hex'),r.inputs.memory_sha256);
 assert.equal(crypto.createHash('sha256').update(critica).digest('hex'),r.inputs.critica_sha256);
 const cards=JSON.parse(memory).cards;
 assert.equal(r.cases.length,4);assert.equal(r.promotion,'none');
 assert.equal(r.cases[3].comparison_observation,null);
 assert.deepEqual(r.cases[3].hypotheses.map(h=>h.prediction),['17','18']);
 for(const c of r.cases)for(const id of c.evidence)assert.ok(cards.some(v=>v.id===id&&v.document===c.document));
 for(const lang of ['fr','en']){
  const page=fs.readFileSync('site/dialectica/'+lang+'.html','utf8');
  for(const c of r.cases)for(const id of c.evidence)assert.ok(page.includes(id));
 }
});

test('EPISTEME publishes replayable educational states with source integrity',()=>{
 const crypto=require('node:crypto'),hash=b=>crypto.createHash('sha256').update(b).digest('hex');
 const raw=fs.readFileSync('site/episteme/ledger.json'),r=JSON.parse(raw);
 const m=JSON.parse(fs.readFileSync('site/episteme/manifest.json','utf8'));
 assert.equal(hash(raw),m.sha256);assert.equal(raw.length,m.bytes);
 assert.deepEqual(r.inputs,m.inputs);assert.equal(r.head_sha256,m.head_sha256);
 const d=fs.readFileSync('site/dialectica/report.json'),memory=fs.readFileSync('site/expansio/memory/cards.json');
 assert.equal(hash(d),r.inputs.dialectica_sha256);assert.equal(hash(memory),r.inputs.memory_sha256);
 assert.equal(r.claims.length,5);assert.equal(r.events.length,10);
 assert.equal(r.promotion,'none');assert.equal(r.time_basis,'logical-review-step');
 const states={};let last=null;
 for(const [i,e] of r.events.entries()){
  assert.equal(e.seq,i+1);assert.equal(e.previous_event_sha256,last);
  assert.equal(e.previous_state,states[e.claim]?.state??null);
  assert.equal(e.revision,(states[e.claim]?.revision??0)+1);
  states[e.claim]=e;last=e.event_sha256;
 }
 assert.equal(last,r.head_sha256);assert.deepEqual(states,r.current);
 assert.deepEqual(Object.fromEntries(Object.entries(states).map(([k,v])=>[k,v.state])),{E01:'supported',E02:'refuted',E03:'uncertain',E04:'refuted',E05:'underdetermined'});
 const cases=JSON.parse(d).cases;
 for(const e of r.events)assert.ok(e.evidence.every(id=>cases.find(c=>c.id===e.case).evidence.includes(id)));
 for(const lang of ['fr','en']){
  const page=fs.readFileSync('site/episteme/'+lang+'.html','utf8');
  for(const c of r.claims)assert.ok(page.includes(c.id));
 }
});

test('LOGICA publishes exhaustive formal comparisons and explicit unknowns',()=>{
 const crypto=require('node:crypto'),hash=b=>crypto.createHash('sha256').update(b).digest('hex');
 const raw=fs.readFileSync('site/logica/report.json'),r=JSON.parse(raw);
 const m=JSON.parse(fs.readFileSync('site/logica/manifest.json','utf8'));
 assert.equal(hash(raw),m.sha256);assert.equal(raw.length,m.bytes);
 assert.equal(hash(fs.readFileSync('site/episteme/ledger.json')),r.episteme_sha256);
 assert.equal(r.episteme_sha256,m.episteme_sha256);
 assert.equal(r.cases.length,8);assert.equal(r.kleene.length,9);assert.equal(r.promotion,'none');
 assert.equal(r.cases.reduce((n,c)=>n+c.result.rows.length,0),36);
 assert.equal(r.cases.filter(c=>c.result.status==='valid').length,4);
 assert.equal(r.cases.filter(c=>c.result.status==='counterexample').length,3);
 const inconsistent=r.cases.find(c=>c.id==='L04').result;
 assert.equal(inconsistent.classical_entailment,true);assert.equal(inconsistent.usable_entailment,false);
 assert.deepEqual(r.cases.find(c=>c.id==='L02').result.countermodels,[{P:0,Q:1}]);
 assert.equal(r.kleene.find(c=>c.assignment.P===.5&&c.assignment.Q===.5).not_P,.5);
 for(const l of ['fr','en'])for(const c of r.cases)assert.ok(fs.readFileSync('site/logica/'+l+'.html','utf8').includes(c.id));
});

test('INFERENTIA exact educational results and LOGICA provenance',()=>{
 const crypto=require('node:crypto'),hash=b=>crypto.createHash('sha256').update(b).digest('hex');
 const raw=fs.readFileSync('site/inferentia/report.json'),r=JSON.parse(raw),m=JSON.parse(fs.readFileSync('site/inferentia/manifest.json','utf8'));
 assert.equal(hash(raw),m.sha256);assert.equal(raw.length,m.bytes);
 assert.equal(hash(fs.readFileSync('site/logica/report.json')),r.logica_sha256);
 assert.equal(r.logica_sha256,m.logica_sha256);assert.equal(r.cases.length,7);assert.equal(r.promotion,'none');
 assert.equal(r.cases[3].result.posterior_A,'3/4');
 assert.deepEqual(r.cases[4].result,{with_replacement:'9/10',without_replacement:'1'});
 assert.deepEqual(r.cases[5].result,['27/10','33/10']);
 for(const lang of ['fr','en'])for(const c of r.cases)assert.ok(fs.readFileSync('site/inferentia/'+lang+'.html','utf8').includes(c.id));
});

test('ORCHESTRATIO static directory verifies release reports and dependency digests',()=>{
 const crypto=require('node:crypto'),hash=b=>crypto.createHash('sha256').update(b).digest('hex');
 const raw=fs.readFileSync('site/orchestratio/release.json'),r=JSON.parse(raw);
 const m=JSON.parse(fs.readFileSync('site/orchestratio/manifest.json','utf8'));
 assert.equal(hash(raw),m.sha256);assert.equal(raw.length,m.bytes);
 assert.deepEqual(r.counts,{reports:10,dependencies:10,destinations:11});
 assert.equal(r.promotion,'none');
 const digests=new Map();
 for(const x of r.reports){
  const b=fs.readFileSync('site/'+x.path);
  assert.equal(hash(b),x.sha256);assert.equal(b.length,x.bytes);
  assert.equal(JSON.parse(b).schema,x.schema);digests.set(x.id,x.sha256);
 }
 for(const x of r.dependencies){assert.ok(digests.has(x.consumer));assert.equal(x.sha256,digests.get(x.producer));}
 for(const lang of ['fr','en']){
  const page=fs.readFileSync('site/orchestratio/'+lang+'.html','utf8');
  assert.ok(page.includes('INFERENTIA'));assert.ok(page.includes('COGNITIO'));
  assert.ok(!page.includes('<script'));
  assert.ok(fs.readFileSync('site/'+lang+'/index.html','utf8').includes('../orchestratio/'+lang+'.html'));
 }
});

test('OPTIMIZATIO prepared search preserves source identity and ranking',()=>{
 const M=require('./artifex/memoria/engine.js'),S=require('./artifex/semantica/engine.js'),Y=require('./artifex/synthesis/engine.js');
 for(const [m,g] of [['memoria','semantica'],['expansio/memory','expansio/graph']]){
  const cards=M.validate(JSON.parse(fs.readFileSync('site/'+m+'/cards.json','utf8')));
  const graph=S.validate(JSON.parse(fs.readFileSync('site/'+g+'/graph.json','utf8')),cards);
  for(const lang of ['fr','en']){
   const prepared=M.prepare(cards,lang);
   for(const q of ['', 'xyzzy plover','moyenne médiane','mean median','absence de mesure','missing measurement','x'.repeat(241),...cards.map(c=>c.heading[lang]),...graph.nodes.map(n=>n.label[lang])]){
    for(const limit of [1,3,5]){
     const expected=M.search(cards,q,lang,limit),actual=prepared(q,limit);
     assert.deepEqual(actual,expected);
     assert.ok(actual.every((c,i)=>c===expected[i]));
    }
    assert.deepEqual(Y.compose(cards,graph,q,lang,prepared),Y.compose(cards,graph,q,lang));
   }
  }
 }
});

test('CONSUMMATIO identifies version and rechecks existing report bytes',()=>{
 const crypto=require('node:crypto'),hash=b=>crypto.createHash('sha256').update(b).digest('hex');
 const raw=fs.readFileSync('site/consummatio/release.json'),r=JSON.parse(raw);
 const m=JSON.parse(fs.readFileSync('site/consummatio/manifest.json','utf8'));
 assert.equal(r.version,'1.0.0');assert.equal(r.status,'build-inventory-only');
 assert.equal(m.sha256,hash(raw));assert.equal(m.bytes,raw.length);
 assert.equal(r.reports.length,11);assert.equal(r.dependencies.length,10);
 assert.equal(r.promotion,'none');
 assert.equal(r.directory_sha256,hash(fs.readFileSync('site/orchestratio/release.json')));
 for(const x of r.reports){const b=fs.readFileSync('site/'+x.path);assert.equal(hash(b),x.sha256);assert.equal(b.length,x.bytes);}
 assert.deepEqual(r.counts,{reference_passages:36,expanded_passages:54,expanded_concepts:22,expanded_relations:17,dialectica_cases:4,episteme_claims:5,episteme_events:10,logica_cases:8,inferentia_cases:7,metadata_count:73});
 for(const lang of ['fr','en']){
  assert.ok(fs.readFileSync('site/consummatio/'+lang+'.html','utf8').includes('OCULUS v1.0.0'));
  assert.ok(fs.readFileSync('site/'+lang+'/index.html','utf8').includes('../consummatio/'+lang+'.html'));
 }
});

test('OCULUS console answers the reported status question and preserves educational citations',()=>{
 const C=require('./oculus-console.js'),r=JSON.parse(fs.readFileSync('site/consummatio/release.json','utf8')),m=JSON.parse(fs.readFileSync('site/expansio/memory/cards.json','utf8'));
 for(const [lang,q] of [['fr','les labs fonctionne ?'],['en','Do the labs work?']]){
  const v=C.respond(q,lang,r,m.cards);assert.equal(v.state,'console');assert.ok(v.text.includes('54'));assert.ok(v.text.includes('22'));assert.equal(v.clip,null);
  assert.ok(v.links[0].path.includes('consummatio'));
 }
 assert.ok(C.respond('les labs fonctionnent ?', 'fr',null,[]).text.includes('pas pu être vérifié'));
 for(const [lang,q] of [['fr','données manquantes zéro'],['en','missing data zero']]){
  const v=C.respond(q,lang,r,m.cards);assert.equal(v.excerpts.length,3);assert.ok(v.excerpts.every(c=>c.document==='LF-NOT-062'));
  assert.equal(v.clip,null);
 }
 assert.equal(C.respond('xyzzy plover','fr',r,m.cards),null);
 for(const lang of ['fr','en']){
  const page=fs.readFileSync('site/'+lang+'/index.html','utf8');assert.ok(page.includes('data-optical-terminal="true"'));assert.ok(page.includes('data-oculus-loading'));assert.ok(!page.includes('oculus-pyramid'));assert.ok(!page.includes('data-oculus-fallback'));assert.ok(!page.includes('data-oculus-canvas'));assert.ok(!page.includes('oculus3d.js'));
  assert.ok(page.includes('data-oculus-model'));assert.ok(page.includes('data-rendering="3d"'));assert.ok(page.includes('oculus-console.js'));
 }
});

test('MASTER-only publication excludes obsolete public renderer',()=>{
 assert.equal(fs.existsSync('site/oculus3d.js'),false);
 const app=fs.readFileSync('site/app.js','utf8');
 assert.ok(app.includes('../master/oculus-master.js'));
 assert.ok(!app.includes('Oculus3D'));assert.ok(!app.includes('oculus-anima.js'));
});

test('Public visitor questions have grounded bilingual routes',()=>{
 const C=require('./oculus-console.js');
 for(const [lang,rows] of [['fr',[['Qui est François Mathieu ?','about/'],['Qu’est-ce que Lux Ferox ?','craft/'],['Que puis-je trouver sur ce site ?','books/'],['Où sont les réalisations artisanales ?','craft/gallery/'],['Comment contacter l’auteur ?','craft/contact/'],['Qu’est-ce que MINERS ?','miners/'],['Qu’est-ce que SkyWatch ?','technology/skywatch/'],['Que peux-tu réellement faire ?','ai/assistant/'],['Es-tu une intelligence artificielle autonome ?','ai/assistant/']]],['en',[['Who is François Mathieu?','about/'],['What is Lux Ferox?','craft/'],['What can I find on this site?','books/'],['Where are the craft works?','craft/gallery/'],['How can I contact the author?','craft/contact/'],['What is MINERS?','miners/'],['What is SkyWatch?','technology/skywatch/'],['What can you really do?','ai/assistant/'],['Are you an autonomous AI?','ai/assistant/']]]]){
  for(const [q,path] of rows){const a=C.respond(q,lang,null,[]);assert.ok(a,q);assert.ok(a.links.some(x=>x.path===path),q);assert.ok(fs.existsSync('site/'+lang+'/'+path+'index.html'),path);}
 }
});

test('OCULUS retrieves verified public author and technical passages',()=>{
 const G=require('./oculus-guide.js'),E=require('./assistant-engine.js'),C=require('./oculus-console.js');
 for(const l of ['fr','en']){
  const index=E.createIndex(payload,l);
  const a=G.retrieve(index,l==='fr'?'Quel est son parcours professionnel ?':'What is his professional background?',l,E);
  assert.ok(a?.documents?.length);assert.ok(a.documents.every(x=>x.path.startsWith('craft/profile/')));
  assert.ok(a.documents.every(x=>x.status.includes(l==='fr'?'déclaré':'reported')));
  assert.ok(C.respond(l==='fr'?'Qui est ton créateur ?':'Who is your creator?',l,null,[])?.links.some(x=>x.path==='about/'));
  assert.ok(G.retrieve(index,l==='fr'?'borne de Landauer':'Landauer bound',l,E)?.documents.length);
  assert.equal(G.retrieve(index,'xyzzy plover',l,E),null);
 }
});

test('OCULUS visitor feedback: complete career, expertise, focused Sheffield, capabilities and abstention',()=>{
 const G=require('./oculus-guide.js'),E=require('./assistant-engine.js'),C=require('./oculus-console.js');
 const profile=JSON.parse(fs.readFileSync('site/craft-profile.json','utf8'));
 for(const l of ['fr','en']){
  const index=E.createIndex(payload,l),f=l==='fr';
  const career=G.retrieve(index,f?'Quel est son parcours professionnel ?':'What is his professional background?',l,E);
  assert.equal(career.documents.length,profile.experience.length);
  assert.deepEqual(career.documents.map(x=>x.path),profile.experience.map(x=>'craft/profile/#career-'+x.id));
  const skills=G.retrieve(index,f?'Quels métiers maîtrise-t-il ?':'What skills does he have?',l,E);
  assert.equal(skills.documents.length,profile.expertise.length);
  const sheffield=G.retrieve(index,f?'Comment la taillanderie de Sheffield était-elle organisée ?':'How was the Sheffield tool industry organised?',l,E);
  assert.ok(sheffield?.documents.length);
  assert.ok(sheffield.documents.every(x=>E.norm(x.title+' '+x.excerpt+' '+x.context).includes('sheffield')));
  const carter=G.retrieve(index,f?'Que documente le dossier Carter 333 ?':'What does Carter file 333 document?',l,E);
  assert.ok(carter?.documents.some(x=>x.excerpt.includes('333')));
  const landauer=G.retrieve(index,f?'Explique-moi la borne de Landauer.':'Explain the Landauer bound.',l,E);
  assert.ok(landauer?.documents.some(x=>x.excerpt.includes('Landauer')));
  assert.equal(G.retrieve(index,f?'Que sais-tu de la planète Zorblax 742 ?':'What do you know about planet Zorblax 742?',l,E),null);
  assert.ok(C.respond(f?'Que sais-tu réellement faire ?':'What are your capabilities?',l,null,[])?.links.some(x=>x.path==='ai/assistant/'));
 }
});

test('OCULUS cognitive integration resolves bounded follow-ups and verifies arithmetic',()=>{
 const O=require('./oculus-cognition.js'),G=require('./oculus-guide.js');
 const s=O.create();O.remember(s,'Qui est ton créateur ?', {state:'console',links:[{path:'about/'}]});
 assert.equal(O.resolve(s,'Et sa formation ?','fr'),'Et sa formation ? François Mathieu');
 assert.equal(O.resolve(s,'Qu’est-ce que SkyWatch ?','fr'),'Qu’est-ce que SkyWatch ?');
 assert.equal(O.resolve(s,'planète Zorblax 742','fr'),'planète Zorblax 742');
 O.remember(s,'Explique la borne de Landauer',{state:'documentary'});
 assert.equal(O.resolve(s,'Et à 600 K ?','fr'),'Et à 600 K ? Landauer');
 const r=O.reasoning(fr,'Et à 600 K ? Landauer','fr',require('./assistant-engine.js'));
 assert.equal(r.state,'reasoning');assert.ok(r.text.includes((1.380649e-23*600*Math.LN2).toExponential(6)));assert.ok(r.documents[0].path.includes('landauer'));
 const compare=O.compare('Compare Landauer et Sheffield','fr',q=>G.retrieve(fr,q,'fr',require('./assistant-engine.js')));
 assert.equal(compare.state,'comparison');assert.notEqual(compare.documents[0].path,compare.documents[1].path);
 O.reset(s);assert.equal(s.subject,null);assert.equal(s.turns.length,0);
 assert.equal(O.resolve(s,'Et à 600 K ?','fr'),'Et à 600 K ?');
});

test('NEXUS rejects ambiguous temperatures and handles signed/scientific input',()=>{
 const O=require('./oculus-cognition.js');
 for(const [q,n] of [['300 K',300],['300,15 K',300.15],['1e3 K',1000],['+3e2 K',300],['.5 K',0.5],['300K',300]])assert.deepEqual(O.temperature(q),{kind:'valid',value:n},q);
 for(const q of ['-300 K','−300 K','0 K','1e999 K','1e-999 K','1 000 K','300 K et 600 K','1.2.3 K','- 300 K','1e K','K','1e9 K'])assert.equal(O.temperature(q).kind,'invalid',q);
 assert.equal(O.temperature('Landauer bound').kind,'absent');
 const context=O.create();O.remember(context,'Landauer',{state:'documentary'});
 assert.equal(O.prepare(context,'1e3 K','fr'),'1e3 K Landauer');
 assert.equal(O.prepare(context,'−300 K','fr'),'−300 K Landauer');
 assert.equal(O.prepare(context,'1 000 K','en'),'1 000 K Landauer');
 for(const [lang,index] of [['fr',fr],['en',en]]){
  assert.equal(O.reasoning(index,'Landauer -300 K',lang).state,'clarification');
  const r=O.reasoning(index,'Landauer 1e3 K',lang);
  assert.equal(r.state,'reasoning');assert.ok(r.text.includes((1.380649e-23*1000*Math.LN2).toExponential(6)));
  assert.equal(O.reasoning(null,'Landauer 300 K',lang).state,'unavailable');
 }
});
test('NEXUS dispatcher routes calculation before canned answer, preserves evidence and laziness',async()=>{
 const O=require('./oculus-cognition.js'),G=require('./oculus-guide.js'),E=require('./assistant-engine.js');
 let loads=0,answers=0;
 const options={lang:'fr',console:()=>null,answer:()=>{answers++;return {state:'unknown',links:[],text:'unknown'};},loadIndex:()=>{loads++;return fr;},retrieve:(index,q)=>G.retrieve(index,q,'fr',E)};
 assert.deepEqual(O.capabilities(),['calculation','console','semantic','comparison','documentary','persona']);
 const invalid=await O.dispatch({...options,q:'Landauer -300 K',console:()=>({state:'console',links:[]})});
 assert.equal(invalid.state,'clarification');assert.equal(loads,0);assert.equal(answers,0);
 const calc=await O.dispatch({...options,q:'Landauer 1e3 K',console:()=>({state:'console',links:[]})});
 assert.equal(calc.capability,'calculation');assert.equal(calc.evidence[0].kind,'document-excerpt');assert.equal(loads,1);
 const compare=await O.dispatch({...options,q:'Compare Landauer et Sheffield'});
 assert.equal(compare.capability,'comparison');assert.equal(compare.evidence.length,2);
 const nav=await O.dispatch({...options,q:'Accueil',console:()=>({state:'console',links:[{path:'./'}],text:'home'})});
 assert.equal(nav.evidence[0].kind,'navigation');assert.equal(loads,2);assert.equal(answers,0);
 const unknown=await O.dispatch({...options,q:'Zorblax',loadIndex:()=>null});
 assert.equal(unknown.state,'unavailable');
 assert.equal(await O.dispatch({...options,q:'Landauer 300 K',isCurrent:()=>false}),null);
 let active=true;
 assert.equal(await O.dispatch({...options,q:'Landauer 300 K',loadIndex:()=>{active=false;return fr;},isCurrent:()=>active}),null);
 const s=O.create();O.remember(s,'Landauer 1e3 K',calc);assert.equal(s.lastCapability,'calculation');assert.equal(s.lastEvidence.length,1);
 O.remember(s,'Compare Landauer et Sheffield',compare);assert.equal(s.subject,null);
 O.reset(s);assert.deepEqual(s.lastEvidence,[]);assert.equal(s.lastCapability,null);assert.equal(s.turns.length,0);
});

test('PRAGMATICA bilingual intent and referents',async()=>{
 const O=require('./oculus-cognition.js'),s=O.create();
 const ok=(q,res={state:'documentary'})=>O.remember(s,q,res);
 assert.equal(O.prepare(s,'Qui se cache derrière ce site ?','fr'),'Qui est François Mathieu ?');
 assert.equal(O.prepare(s,'Who built this portal?','en'),'Who is François Mathieu?');
 ok('François Mathieu');
 assert.equal(O.analyze(s,'Et sa formation ?','fr').q,'Et sa formation ? François Mathieu');
 assert.equal(O.analyze(s,'Et la forge ?','fr').q,'Et la forge ?');
 ok('SkyWatch');
 assert.equal(O.analyze(s,'Quel est son parcours professionnel ?','fr').intent,'clarification');
 const p=O.analyze(s,'What is his professional background?','en');
 assert.equal((await O.dispatch({q:p.q,lang:'en',plan:p})).state,'clarification');
 ok('Compare Landauer et Sheffield',{state:'comparison'});
 assert.equal(O.prepare(s,'Le premier ?','fr'),'Landauer');
 assert.equal(O.prepare(s,'The other?','en'),'Sheffield');
 ok('Compare Sheffield and Landauer',{state:'comparison'});
 assert.equal(O.prepare(s,'The first?','en'),'Sheffield');
 ok('mean and median',{state:'semantic',capability:'semantic',subjects:['Mean','Median']});
 assert.equal(O.prepare(s,'The other?','en'),'Define Median');
 ok('Zorblax',{state:'unknown'});
 assert.equal(O.analyze(s,'The other?','en').intent,'clarification');
 O.reset(s);assert.deepEqual(s.subjects,[]);
});
test('PRAGMATICA executes reviewed graph relations from built snapshot',async()=>{
 const O=require('./oculus-cognition.js'),M=require('./artifex/memoria/engine.js'),S=require('./artifex/semantica/engine.js');
 const cards=M.validate(JSON.parse(fs.readFileSync('site/expansio/memory/cards.json','utf8'))),graph=S.validate(JSON.parse(fs.readFileSync('site/expansio/graph/graph.json','utf8')),cards);
 const snap={cards,graph};
 for(const [lang,q] of [['fr','Quel lien entre la moyenne et la médiane ?'],['en','What is the relationship between the mean and median?']]){
  const r=O.semanticAnswer(snap,q,lang);assert.equal(r.state,'semantic');assert.equal(r.excerpts[0].id,'LF-NOT-061-01');assert.equal(r.subjects.length,2);
  assert.equal((await O.dispatch({q,lang,console:()=>null,loadSemantic:()=>snap})).capability,'semantic');
 }
 assert.equal(O.semanticAnswer(snap,'Définis identifiant stable','fr').state,'semantic');
 assert.equal(O.semanticAnswer(snap,'Define stable identifier','en').state,'semantic');
 assert.equal(O.semanticAnswer(snap,'Quel lien entre moyenne et jumeau numérique ?','fr').state,'clarification');
 assert.equal(O.semanticAnswer(snap,'Define Zorblax','en'),null);
});
