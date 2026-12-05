/* Optional Qwen reader. Only verified educational card IDs enter the model. */
let generator=null,cards=null,loading=false,busy=false;
const MODEL='onnx-community/Qwen2.5-0.5B-Instruct',REV='cc5cc01a65cc3ff17bdb73a7de33d879f62599b0';
async function memory(){
 const [a,b]=await Promise.all([fetch('../memoria/cards.json'),fetch('../memoria/manifest.json')]);
 if(!a.ok||!b.ok)throw Error('Memory HTTP');
 const bytes=await a.arrayBuffer(),m=await b.json();
 const sha=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes)),v=>v.toString(16).padStart(2,'0')).join('');
 if(m.schema!=='oculus.memoria.manifest.v1'||sha!==m.sha256||bytes.byteLength!==m.bytes)throw Error('Memory integrity');
 const data=JSON.parse(new TextDecoder('utf-8',{fatal:true}).decode(bytes));
 if(data.schema!=='oculus.memoria.v1'||data.cards.length!==36)throw Error('Memory schema');
 return new Map(data.cards.map(c=>[c.id,c]));
}
self.onmessage=async({data:d})=>{
 if(d?.type==='load'&&!loading&&!generator){
  loading=true;
  try{
   cards=await memory();
   const {pipeline,env}=await import('./runtime/transformers.min.js');
   env.allowLocalModels=false;env.allowRemoteModels=true;env.useBrowserCache=true;
   env.backends.onnx.wasm.numThreads=1;
   env.backends.onnx.wasm.wasmPaths=new URL('./runtime/',self.location.href).href;
   generator=await pipeline('text-generation',MODEL,{revision:REV,dtype:'q8',device:'wasm',progress_callback:p=>{if(p.status==='progress'&&Number.isFinite(p.progress))self.postMessage({type:'progress',value:p.progress});}});
   self.postMessage({type:'ready'});
  }catch(e){self.postMessage({type:'error',message:String(e.message||e).slice(0,200)});}
  finally{loading=false;}return;
 }
 if(d?.type!=='rank'||!generator||busy)return;
 if(!Array.isArray(d.ids)||d.ids.length<2||d.ids.length>5||new Set(d.ids).size!==d.ids.length||d.ids.some(id=>!cards.has(id))||!Number.isSafeInteger(d.epoch))return;
 busy=true;
 try{
  const fr=d.lang!=='en',lang=fr?'fr':'en';
  const excerpts=d.ids.map((id,i)=>{const c=cards.get(id);return (i+1)+'. '+c.heading[lang]+': '+c.text[lang];}).join('\n');
  // A fixed task: choose a useful introductory passage, not answer a user prompt.
  const messages=[{role:'system',content:fr?'Choisis le passage introductif le plus clair pour un lecteur. Réponds uniquement par son numéro.':'Choose the clearest introductory excerpt for a reader. Reply only with its number.'},{role:'user',content:excerpts}];
  const r=await generator(messages,{max_new_tokens:8,do_sample:false,return_full_text:false});
  let raw=r?.[0]?.generated_text;
  if(Array.isArray(raw))raw=raw.at(-1)?.content;
  self.postMessage({type:'rank',epoch:d.epoch,raw:typeof raw==='string'?raw.slice(0,32):''});
 }catch(e){self.postMessage({type:'error',message:String(e.message||e).slice(0,200)});}
 finally{busy=false;}
};