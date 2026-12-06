/* Actual E5 ONNX inference on public corpus; no hosted inference API. */
'use strict';
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto'),{performance}=require('node:perf_hooks');
const D=require('../../artifex/cognitio/dense-engine.js');
const root=path.resolve(__dirname,'../..');
const sha=x=>crypto.createHash('sha256').update(x).digest('hex');
async function loadModel(){
 const {pipeline,env}=await import(path.join(root,'.cognitio-deps/node_modules/@huggingface/transformers/dist/transformers.node.mjs'));
 env.allowLocalModels=false;env.allowRemoteModels=true;
 if(env.backends?.onnx?.wasm)env.backends.onnx.wasm.numThreads=1;
 return pipeline('feature-extraction',D.MODEL,{revision:D.REV,dtype:D.DTYPE,device:'cpu'});
}
async function encode(model,texts){
 const t=await model(texts,{pooling:'mean',normalize:true,truncation:true,max_length:512});
 if(t.dims.length!==2||t.dims[0]!==texts.length||t.dims[1]!==D.DIM)throw Error('Unexpected tensor shape '+JSON.stringify(t.dims));
 return texts.map((_,i)=>t.data.slice(i*D.DIM,(i+1)*D.DIM));
}
async function build(corpusPath,output){
 const raw=fs.readFileSync(corpusPath),payload=JSON.parse(raw),rows=D.passageRows(payload);
 fs.mkdirSync(output,{recursive:true});
 const started=performance.now(),model=await loadModel(),modelMs=performance.now()-started;
 const bytes=new Int8Array(rows.length*D.DIM);
 // Duplicate localized text is encoded only once; original record IDs remain distinct.
 const unique=new Map();
 for(const [i,r] of rows.entries()){if(!unique.has(r.text))unique.set(r.text,[]);unique.get(r.text).push(i);}
 const texts=[...unique.keys()],batch=8;
 const begin=performance.now();
 for(let i=0;i<texts.length;i+=batch){
  const inputs=texts.slice(i,i+batch),vectors=await encode(model,inputs);
  for(let j=0;j<inputs.length;j++)for(const target of unique.get(inputs[j]))bytes.set(D.quantize(vectors[j]),target*D.DIM);
  if(i%128===0)console.log('E5 encoded '+Math.min(i+batch,texts.length)+'/'+texts.length);
 }
 const data=Buffer.from(bytes.buffer,bytes.byteOffset,bytes.byteLength);
 const meta={schema:'oculus.dense.v1',model:D.MODEL,revision:D.REV,dtype:D.DTYPE,dimension:D.DIM,encoding:'signed-int8-unit-l2',input:'passage: title + newline + first 2000 characters; tokenizer max 512',corpusSha256:sha(raw),sha256:sha(data),bytes:data.length,rows:rows.map(({id,lang})=>({id,lang})),uniqueTexts:texts.length,modelLoadMs:modelMs,encodeMs:performance.now()-begin};
 D.prepare(meta,bytes,payload);
 fs.writeFileSync(path.join(output,'vectors.i8'),data);
 fs.writeFileSync(path.join(output,'manifest.json'),JSON.stringify(meta)+'\n');
 console.log(JSON.stringify({model:meta.model,revision:meta.revision,rows:meta.rows.length,uniqueTexts:meta.uniqueTexts,bytes:meta.bytes,encodeMs:meta.encodeMs,modelLoadMs:meta.modelLoadMs,sha256:meta.sha256},null,2));
 await model.dispose?.();
}
if(require.main===module)build(process.argv[2]||'diagnostica-corpus/assistant-corpus.json',process.argv[3]||'dense-index').catch(e=>{console.error(e);process.exitCode=1;});
module.exports={loadModel,encode,sha};
