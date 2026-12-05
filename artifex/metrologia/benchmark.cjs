/* METROLOGIA I: repeatable measurements of bounded documentary retrieval.
   Node CPU timings are not browser or Chromebook timings. */
'use strict';
const fs=require('node:fs'),path=require('node:path'),os=require('node:os'),crypto=require('node:crypto'),assert=require('node:assert/strict');
const {performance}=require('node:perf_hooks');
const Memoria=require('../memoria/engine.js'),Semantica=require('../semantica/engine.js');
const [memoryDir,graphDir,outDir]=process.argv.slice(2);
if(!outDir)throw Error('Usage: node benchmark.cjs MEMORY GRAPH OUT');
const hash=b=>crypto.createHash('sha256').update(b).digest('hex');
function load(dir,file){
 const raw=fs.readFileSync(path.join(dir,file)),m=JSON.parse(fs.readFileSync(path.join(dir,'manifest.json')));
 assert.equal(hash(raw),m.sha256);assert.equal(raw.length,m.bytes);
 return {data:JSON.parse(raw),bytes:raw.length,sha256:m.sha256};
}
const m=load(memoryDir,'cards.json'),g=load(graphDir,'graph.json');
const cards=Memoria.validate(m.data),graph=Semantica.validate(g.data,cards);
assert.equal(graph.memoria_sha256,m.sha256);
// Frozen fixtures cover distinct documents and both languages. These are
// retrieval targets, not independent evidence of factual or semantic accuracy.
const docs=[
 ['fr','distribution citations bibliométrie','LF-NOT-043'],
 ['en','bibliometrics citation distribution','LF-NOT-043'],
 ['fr','erreur quadratique résidus','LF-NOT-046'],
 ['en','mean squared error predictions','LF-NOT-046'],
 ['fr','mire pixels échelle','LF-NOT-047'],
 ['en','reference chart pixel scale','LF-NOT-047'],
 ['fr','jumeaux numériques conservation','LF-NOT-048'],
 ['en','digital twins conservation','LF-NOT-048'],
 ['fr','séries temporelles publications','LF-NOT-051'],
 ['en','publication time series','LF-NOT-051'],
 ['fr','calibration affine pente','LF-NOT-055'],
 ['en','affine calibration slope','LF-NOT-055'],
 ['fr','humidité relative climat','LF-NOT-056'],
 ['en','relative humidity climate','LF-NOT-056'],
 ['fr','couverture documentaire complétude','LF-NOT-059'],
 ['en','bibliometric coverage completeness','LF-NOT-059'],
 ['fr','valeurs atypiques médiane','LF-NOT-061'],
 ['en','outliers median robustness','LF-NOT-061'],
 ['fr','données manquantes zéro','LF-NOT-062'],
 ['en','missing data zero','LF-NOT-062'],
 ['fr','intégrité octets utf-8','LF-NOT-063'],
 ['en','digital preservation bytes','LF-NOT-063'],
 ['fr','archivage scientifique versions','LF-NOT-064'],
 ['en','scientific archiving versions','LF-NOT-064']
];
const aliases=[
 ['fr','moyenne arithmétique','mean'],['en','arithmetic mean','mean'],
 ['fr','valeur extrême','outlier'],['en','extreme value','outlier'],
 ['fr','étalonnage','calibration'],['en','linear calibration','calibration'],
 ['fr','absence de mesure','missing'],['en','missing measurement','missing'],
 ['fr','complétude','coverage'],['en','completeness','coverage'],
 ['fr','intégrité des octets','integrity'],['en','byte integrity','integrity']
];
const unknown=[
 ['fr','xyzzy plover'],['en','quasar pulsar'],
 ['fr','recette de risotto'],['en','volcano tectonic'],
 ['fr','The Economist 2027'],['en','chess opening']
];
const retrieved=docs.map(([lang,q,target])=>{
 const hits=Memoria.search(cards,q,lang,3).map(c=>c.document);
 return {lang,q,target,hits,top1:hits[0]===target,top3:hits.includes(target)};
});
const resolved=aliases.map(([lang,q,target])=>{
 const hits=Semantica.find(graph,q,lang).map(n=>n.id);
 return {lang,q,target,hits,pass:hits.length===1&&hits[0]===target};
});
const abstention=unknown.map(([lang,q])=>({lang,q,memory:Memoria.search(cards,q,lang).length===0,graph:Semantica.find(graph,q,lang).length===0}));
function quantify(fn){
 for(let i=0;i<100;i++)fn(i);
 const ms=[],count=1000;
 for(let i=0;i<count;i++){const t=performance.now();fn(i);ms.push(performance.now()-t);}
 ms.sort((a,b)=>a-b);
 return {samples:count,p50_ms:ms[Math.floor(count*.5)],p95_ms:ms[Math.floor(count*.95)],max_ms:ms[count-1]};
}
const timings={
 memoria:quantify(i=>{const [l,q]=docs[i%docs.length];return Memoria.search(cards,q,l,3);}),
 semantica:quantify(i=>{const [l,q]=aliases[i%aliases.length];return Semantica.find(graph,q,l);})
};
const report={schema:'oculus.metrologia.retrieval.v1',environment:{node:process.version,platform:process.platform,arch:process.arch,cpu:os.cpus()[0]?.model,logical_cpus:os.cpus().length,process_rss_bytes:process.memoryUsage().rss},
 data:{memoria_bytes:m.bytes,semantica_bytes:g.bytes,memoria_sha256:m.sha256,semantica_sha256:g.sha256,cards:cards.length,concepts:graph.nodes.length,edges:graph.edges.length},
 metrics:{retrieval_cases:docs.length,top1:retrieved.filter(r=>r.top1).length,top3:retrieved.filter(r=>r.top3).length,alias_cases:aliases.length,alias_exact:resolved.filter(r=>r.pass).length,ood_cases:unknown.length,memoria_abstentions:abstention.filter(r=>r.memory).length,graph_abstentions:abstention.filter(r=>r.graph).length},
 timings,retrieved,resolved,abstention,
 limitations:['Queries are curated for the current corpus; not a blind semantic benchmark.','Top-k counts passage results, not distinct documents.','Node CPU timing excludes download, rendering, UI and model inference. RSS includes the Node process.','No energy measurements or visitor device timings.']};
fs.mkdirSync(outDir,{recursive:true});fs.writeFileSync(path.join(outDir,'retrieval.json'),JSON.stringify(report,null,2)+'\n');
console.log('METROLOGIA_RETRIEVAL',JSON.stringify({metrics:report.metrics,data:report.data,timings}));
