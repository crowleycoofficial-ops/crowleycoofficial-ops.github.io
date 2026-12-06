/* Optional Qwen selector. Only verified original sentences can reach the public UI. */
importScripts('./intelligentia.js');
let generator=null,busy=false;
const MODEL='onnx-community/Qwen2.5-0.5B-Instruct',REV='cc5cc01a65cc3ff17bdb73a7de33d879f62599b0';
self.onmessage=async({data:d})=>{
 if(d?.type!=='summarize'||busy||!Number.isSafeInteger(d.epoch)||!['fr','en'].includes(d.lang))return;
 if(typeof d.question!=='string'||d.question.length>400)return;
 const rows=self.Intelligentia.candidates(d.documents,d.lang);
 if(!rows.length){self.postMessage({type:'answer',epoch:d.epoch,ids:null});return;}
 busy=true;
 try{
  if(!generator){
   const {pipeline,env}=await import('./runtime/transformers.min.js');
   env.allowLocalModels=false;env.allowRemoteModels=true;env.useBrowserCache=true;
   env.backends.onnx.wasm.numThreads=1;env.backends.onnx.wasm.wasmPaths=new URL('./runtime/',self.location.href).href;
   generator=await pipeline('text-generation',MODEL,{revision:REV,dtype:'q8',device:'wasm',progress_callback:p=>{if(p.status==='progress'&&Number.isFinite(p.progress))self.postMessage({type:'progress',epoch:d.epoch,value:p.progress});}});
  }
  const r=await generator(self.Intelligentia.messages(d.question,rows,d.lang),{max_new_tokens:32,do_sample:false,return_full_text:false});
  let raw=r?.[0]?.generated_text;if(Array.isArray(raw))raw=raw.at(-1)?.content;
  const selected=self.Intelligentia.validate(raw,rows);
  self.postMessage({type:'answer',epoch:d.epoch,ids:selected?selected.map(x=>x.id):null});
 }catch(e){self.postMessage({type:'error',epoch:d.epoch,message:String(e.message||e).slice(0,180)});}
 finally{busy=false;}
};
