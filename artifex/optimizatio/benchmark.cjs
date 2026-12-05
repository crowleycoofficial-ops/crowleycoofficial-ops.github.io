/* OPTIMIZATIO I — paired benchmark on the two fixed educational snapshots. */
'use strict';
const fs=require('node:fs'),path=require('node:path'),os=require('node:os'),crypto=require('node:crypto'),assert=require('node:assert/strict');
const {performance}=require('node:perf_hooks');
const M=require('../memoria/engine.js'),S=require('../semantica/engine.js'),Y=require('../synthesis/engine.js');
const [root,out]=process.argv.slice(2);
if(!root||!out)throw Error('Usage: node benchmark.cjs ROOT OUTPUT');
const hash=b=>crypto.createHash('sha256').update(b).digest('hex');
function load(dir,file){
 const raw=fs.readFileSync(path.join(root,dir,file)),m=JSON.parse(fs.readFileSync(path.join(root,dir,'manifest.json')));
 assert.equal(hash(raw),m.sha256);assert.equal(raw.length,m.bytes);
 return {data:JSON.parse(raw),sha256:m.sha256,bytes:raw.length};
}
function queries(cards,graph,lang){
 const result=new Set(['','  ','xyzzy plover','The Economist 2027','<script>alert(1)</script>','x'.repeat(241),'12345','P Q','la the and']);
 for(const c of cards){
  result.add(c.heading[lang]);result.add(c.keywords[lang]);
  const terms=M.terms(c.text[lang]);
  if(terms.length>=2){result.add(terms.slice(0,2).join(' '));result.add(terms.slice(-2).join(' '));}
  if(terms.length)result.add(terms[0].toUpperCase());
 }
 for(const n of graph.nodes)for(const a of [n.label[lang],...n.aliases[lang]])result.add(a);
 return [...result];
}
function stats(xs){
 const s=xs.slice().sort((a,b)=>a-b);
 return {samples:s.length,p50_ms:s[Math.floor(s.length*.5)],p95_ms:s[Math.floor(s.length*.95)],max_ms:s.at(-1)};
}
function timings(queries,baseline,optimized){
 for(let i=0;i<100;i++){const q=queries[i%queries.length];baseline(q);optimized(q);}
 const before=[],after=[];
 const n=1000;
 function time(fn,q){const t=performance.now();fn(q);return performance.now()-t;}
 // Alternate execution order to reduce systematic warm-cache bias.
 for(let i=0;i<n;i++){
  const q=queries[i%queries.length];
  if(i%2===0){before.push(time(baseline,q));after.push(time(optimized,q));}
  else{after.push(time(optimized,q));before.push(time(baseline,q));}
 }
 const a=stats(before),b=stats(after);
 return {baseline:a,optimized:b,median_ratio:a.p50_ms/b.p50_ms};
}
const reports=[];
for(const [edition,mDir,gDir] of [['baseline','memoria','semantica'],['expanded','expansio/memory','expansio/graph']]){
 const m=load(mDir,'cards.json'),g=load(gDir,'graph.json');
 const cards=M.validate(m.data),graph=S.validate(g.data,cards);
 assert.equal(graph.memoria_sha256,m.sha256);
 for(const lang of ['fr','en']){
  const t=performance.now(),prepared=M.prepare(cards,lang),prepare_ms=performance.now()-t;
  const qs=queries(cards,graph,lang);let exact=0,compositions=0;
  for(const q of qs){
   for(const limit of [1,3,5]){
    const old=M.search(cards,q,lang,limit),next=prepared(q,limit);
    assert.deepEqual(next.map(c=>c.id),old.map(c=>c.id),edition+' '+lang+' '+q);
    assert.ok(next.every((c,i)=>c===old[i]));exact++;
   }
   assert.deepEqual(Y.compose(cards,graph,q,lang,prepared),Y.compose(cards,graph,q,lang));compositions++;
  }
  const timed=qs.filter(q=>q.length>0&&q.length<=240&&M.terms(q).length>0);
  const latency=timings(timed,q=>M.search(cards,q,lang),q=>prepared(q));
  reports.push({edition,lang,cards:cards.length,memory_sha256:m.sha256,graph_sha256:g.sha256,prepare_ms,queries:qs.length,exact,compositions,latency});
 }
}
const report={schema:'oculus.optimizatio.v1',environment:{node:process.version,platform:process.platform,arch:process.arch,cpu:os.cpus()[0]?.model},results:reports,
 totals:{exact:reports.reduce((a,r)=>a+r.exact,0),compositions:reports.reduce((a,r)=>a+r.compositions,0)},
 limitations:['Same fixed educational documents and curated graph, no new corpus or ranking.','Queries are corpus-derived equivalence fixtures, not a relevance benchmark.','Node CPU wall-clock timings, no Chromebook, browser, neural, rendering, energy or download measurements.','Preparation adds one-time work and an in-memory index; memory impact is not isolated.']};
fs.mkdirSync(out,{recursive:true});fs.writeFileSync(path.join(out,'report.json'),JSON.stringify(report,null,2)+'\n');
console.log('OPTIMIZATIO_PASS',JSON.stringify(report));
