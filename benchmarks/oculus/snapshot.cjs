'use strict';
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto'),assert=require('node:assert/strict');
const M=require('../../artifex/memoria/engine.js'),S=require('../../artifex/semantica/engine.js'),Y=require('../../artifex/synthesis/engine.js');
function load(dir){
 const read=(part,file,schema)=>{
  const raw=fs.readFileSync(path.join(dir,part,file)),m=JSON.parse(fs.readFileSync(path.join(dir,part,'manifest.json')));
  const digest=crypto.createHash('sha256').update(raw).digest('hex');
  assert.equal(m.schema,schema);assert.equal(m.sha256,digest);assert.equal(m.bytes,raw.length);
  return {payload:JSON.parse(raw),digest};
 };
 const memory=read('memory','cards.json','oculus.memoria.manifest.v2'),graph=read('graph','graph.json','oculus.semantica.manifest.v1');
 assert.equal(graph.payload.memoria_sha256,memory.digest);
 const cards=M.validate(memory.payload),checked=S.validate(graph.payload,cards),prepared=new Map();
 return {cards,graph:checked,digests:{memory:memory.digest,graph:graph.digest},
 find:(q,lang)=>S.find(checked,q,lang),compose:(q,lang)=>{if(!prepared.has(lang))prepared.set(lang,M.prepare(cards,lang));return Y.compose(cards,checked,q,lang,prepared.get(lang));}};
}
module.exports={load};
