/* INTELLIGENTIA: quantized vector index and independent ranking. No network. */
(function(root){
'use strict';
const MODEL='Xenova/multilingual-e5-small',REV='761b726dd34fb83930e26aab4e9ac3899aa1fa78',DIM=384,DTYPE='q8';
function passageRows(payload){
 if(payload?.schema_version!=='1.0'||!Array.isArray(payload.passages))throw Error('Invalid corpus');
 const rows=[],ids=new Set();
 for(const p of payload.passages){
  if(typeof p.id!=='string'||ids.has(p.id))throw Error('Invalid identity');ids.add(p.id);
  for(const lang of ['fr','en']){
   if(typeof p.title?.[lang]!=='string'||typeof p.text?.[lang]!=='string')throw Error('Invalid passage');
   if(lang==='en'&&p.title.en===p.title.fr&&p.text.en===p.text.fr)continue;
   rows.push({id:p.id,lang,text:'passage: '+p.title[lang]+'\n'+p.text[lang].slice(0,2000)});
  }
 }
 return rows;
}
function quantize(values){
 if(values.length!==DIM)throw Error('Embedding dimension');
 const result=new Int8Array(DIM);let norm=0;
 for(const v of values){if(!Number.isFinite(v))throw Error('Nonfinite vector');norm+=v*v;}
 if(norm<1e-12)throw Error('Zero vector');norm=Math.sqrt(norm);
 // Unit-normalized signed int8, then renormalize on comparison.
 for(let i=0;i<DIM;i++)result[i]=Math.max(-127,Math.min(127,Math.round(values[i]*127/norm)));
 return result;
}
function prepare(meta,bytes,payload){
 if(meta?.schema!=='oculus.dense.v1'||meta.model!==MODEL||meta.revision!==REV||meta.dtype!==DTYPE||meta.dimension!==DIM||meta.encoding!=='signed-int8-unit-l2'||!Array.isArray(meta.rows))throw Error('Index contract');
 const expected=passageRows(payload);
 if(expected.length!==meta.rows.length||!(bytes instanceof Int8Array)||bytes.length!==expected.length*DIM||meta.bytes!==bytes.length)throw Error('Index size');
 for(let i=0;i<expected.length;i++)if(meta.rows[i].id!==expected[i].id||meta.rows[i].lang!==expected[i].lang)throw Error('Index/corpus mapping');
 const norms=new Float32Array(expected.length);
 for(let i=0;i<norms.length;i++){
  let n=0;for(let j=0;j<DIM;j++)n+=bytes[i*DIM+j]**2;
  if(!n)throw Error('Empty row');norms[i]=Math.sqrt(n);
 }
 return {rows:meta.rows,bytes,norms};
}
function rank(index,vector,limit=20){
 if(!Number.isInteger(limit)||limit<1||limit>100)throw Error('Rank limit');
 if(vector.length!==DIM)throw Error('Query dimension');
 let n=0;for(const x of vector){if(!Number.isFinite(x))throw Error('Query vector');n+=x*x;}
 if(!n)throw Error('Zero query');n=Math.sqrt(n);
 const best=new Map();
 for(let i=0;i<index.rows.length;i++){
  let dot=0;for(let j=0;j<DIM;j++)dot+=vector[j]*index.bytes[i*DIM+j];
  const r={...index.rows[i],score:dot/(n*index.norms[i])};
  if(!best.has(r.id)||r.score>best.get(r.id).score)best.set(r.id,r);
 }
 return [...best.values()].sort((a,b)=>b.score-a.score||a.id.localeCompare(b.id)).slice(0,limit);
}
function fuse(lexical,dense,limit=5){
 // Candidate ranking only; similarity is not answerability or factual evidence.
 const scores=new Map();
 for(const [list,weight] of [[lexical,1],[dense,.8]]){
  const seen=new Set();let i=0;
  for(const id of list){if(typeof id!=='string'||seen.has(id))continue;seen.add(id);i++;
   scores.set(id,(scores.get(id)||0)+weight/(30+i));
  }
 }
 return [...scores].sort((a,b)=>b[1]-a[1]||a[0].localeCompare(b[0])).slice(0,limit).map(x=>x[0]);
}
const api={MODEL,REV,DIM,DTYPE,passageRows,quantize,prepare,rank,fuse};
if(typeof module!=='undefined'&&module.exports)module.exports=api;else root.IntelligentiaDense=api;
})(typeof globalThis!=='undefined'?globalThis:this);
