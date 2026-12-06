/* Optional local E5 candidate discovery; no generated answers. */
importScripts('./dense-engine.js');
const D=self.IntelligentiaDense;
let busy=false;
async function verified(url,record){
 if(!record||!Number.isSafeInteger(record.bytes)||record.bytes<1||record.bytes>10_000_000||!/^[a-f0-9]{64}$/.test(record.sha256))throw Error('Missing integrity record');
 const response=await fetch(url,{credentials:'same-origin',cache:'no-cache'});
 if(!response.ok)throw Error('Index HTTP');
 const bytes=await response.arrayBuffer();
 const digest=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes)),v=>v.toString(16).padStart(2,'0')).join('');
 if(bytes.byteLength!==record.bytes||digest!==record.sha256)throw Error('Index integrity');
 return bytes;
}
self.onmessage=async({data:d})=>{
 if(d?.type!=='search'||busy||!Number.isSafeInteger(d.epoch)||typeof d.question!=='string'||!d.question.trim()||d.question.length>400)return;
 busy=true;let model;
 try{
  const [m,b]=await Promise.all([verified('../dense-index/manifest.json',d.manifest),verified('../dense-index/vectors.i8',d.vectors)]);
  const meta=JSON.parse(new TextDecoder('utf-8',{fatal:true}).decode(m));
  if(meta.corpusSha256!==d.corpusSha256||meta.sha256!==d.vectors.sha256)throw Error('Corpus/index mismatch');
  const index=D.prepare(meta,new Int8Array(b),d.payload);
  const {pipeline,env}=await import('./runtime/transformers.min.js');
  env.allowLocalModels=false;env.allowRemoteModels=true;env.useBrowserCache=true;
  env.backends.onnx.wasm.numThreads=1;env.backends.onnx.wasm.wasmPaths=new URL('./runtime/',self.location.href).href;
  model=await pipeline('feature-extraction',D.MODEL,{revision:D.REV,dtype:D.DTYPE,device:'wasm',progress_callback:p=>{if(p.status==='progress'&&Number.isFinite(p.progress))self.postMessage({type:'progress',epoch:d.epoch,value:p.progress});}});
  const t=await model('query: '+d.question,{pooling:'mean',normalize:true,truncation:true,max_length:512});
  if(t.data.length!==D.DIM)throw Error('Query dimension');
  self.postMessage({type:'results',epoch:d.epoch,ranked:D.rank(index,t.data,20)});
 }catch(e){self.postMessage({type:'error',epoch:d.epoch,message:String(e.message||e).slice(0,180)});}
 finally{busy=false;await model?.dispose?.();}
};
