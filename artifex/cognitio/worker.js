/* COGNITIO I. Local inference worker, fixed NPC topics; no remote inference API. */
const topics={
 fr:{
  identity:"Présente OCULUS comme personnage fictif, gardienne des archives numériques, avec un humour froid.",
  cosmos:"Fais une plaisanterie originale sur le nombre 42 et les grandes questions cosmiques.",
  dreams:"Imagine en deux phrases ce dont rêverait une machine fictive qui classe des archives.",
  art:"Imagine un commentaire de PNJ cyberpunk sur la beauté des sculptures et du travail artisanal.",
  books:"Invite le visiteur à découvrir le catalogue des livres, sans inventer de titres.",
  joke:"Écris une courte plaisanterie originale sur les bugs informatiques ou les données."
 },
 en:{
  identity:"Introduce OCULUS as a fictional digital archive custodian with dry humour.",
  cosmos:"Make an original joke about the number 42 and cosmic questions.",
  dreams:"Imagine in two sentences what a fictional archive-sorting machine would dream about.",
  art:"Imagine a cyberpunk NPC's remark about the beauty of sculpture and craftsmanship.",
  books:"Invite the visitor to explore the book catalogue without inventing titles.",
  joke:"Write a short original joke about software bugs or data."
 }
};
let generator=null,loading=false,busy=false;
const MODEL='onnx-community/Qwen2.5-0.5B-Instruct';
const REV='cc5cc01a65cc3ff17bdb73a7de33d879f62599b0';
self.onmessage=async({data:d})=>{
 if(d?.type==='load'&&!generator&&!loading){
  loading=true;
  try{
   const {pipeline,env}=await import('./runtime/transformers.min.js');
   env.allowLocalModels=false;env.allowRemoteModels=true;
   env.useBrowserCache=true;
   env.backends.onnx.wasm.numThreads=1;
   env.backends.onnx.wasm.wasmPaths=new URL('./runtime/',self.location.href).href;
   generator=await pipeline('text-generation',MODEL,{revision:REV,dtype:'q8',device:'wasm',progress_callback:p=>{
    if(p.status==='progress'&&Number.isFinite(p.progress))self.postMessage({type:'progress',file:String(p.file||'').slice(0,100),value:p.progress});
   }});
   self.postMessage({type:'ready'});
  }catch(e){self.postMessage({type:'error',stage:'load',message:String(e.message||e).slice(0,250)});}
  finally{loading=false;}
  return;
 }
 if(d?.type!=='generate'||busy||!generator)return;
 const lang=d.lang==='en'?'en':'fr',pool=topics[lang];
 if(typeof d.topic!=='string'||!Object.hasOwn(pool,d.topic)){self.postMessage({type:'error',stage:'generate',message:'Unknown topic'});return;}
 busy=true;
 try{
  const messages=[
   {role:'system',content:lang==='fr'?'Tu incarnes OCULUS, personnage fictif de science-fiction. Réponds uniquement en français, avec deux phrases originales, froides et concises. Ne prétends pas avoir de conscience, de pouvoirs ou d’accès externe.':'You portray OCULUS, a fictional science-fiction character. Answer only in English in two original, dry, concise sentences. Do not claim consciousness, powers or external access.'},
   {role:'user',content:pool[d.topic]}
  ];
  const started=performance.now();
  const r=await generator(messages,{max_new_tokens:64,do_sample:true,temperature:.75,top_p:.9,return_full_text:false});
  let text=r?.[0]?.generated_text;
  if(Array.isArray(text))text=text.at(-1)?.content;
  if(typeof text!=='string'||!text.trim())throw Error('Empty generation');
  self.postMessage({type:'answer',text:text.trim().slice(0,700),seconds:(performance.now()-started)/1000});
 }catch(e){self.postMessage({type:'error',stage:'generate',message:String(e.message||e).slice(0,250)});}
 finally{busy=false;}
};