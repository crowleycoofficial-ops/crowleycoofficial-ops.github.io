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
// A bounded acceptance check is deliberately not a certificate of linguistic quality.
const fallback={
 fr:{identity:"OCULUS. Gardienne fictive des archives. Les erreurs de classement sont mes seuls cauchemars.",cosmos:"42. Il manque toujours la question dans le dossier.",dreams:"Je rêve de données propres. Un genre de science-fiction très optimiste.",art:"Une sculpture réussie transforme la matière en question.",books:"Les livres sont dans le catalogue. Les certitudes, elles, ne sont pas garanties.",joke:"Mon logiciel est sans défaut. Le service des rapports d'erreurs est en panne."},
 en:{identity:"OCULUS. Fictional archive custodian. Filing errors are my only nightmares.",cosmos:"42. The question is still missing from the archive.",dreams:"I dream of clean data. A particularly optimistic genre of science fiction.",art:"A good sculpture turns matter into a question.",books:"The books are in the catalogue. Certainty is not included.",joke:"My software has no bugs. The error reporting service is down."}
};
function candidate(raw,lang,topic){
 if(typeof raw!=='string')return null;
 let text=raw.trim().replace(/^[«"“]+|[»"”]+$/g,'').trim();
 // Keep at most two complete sentences and reject repeated or empty fragments.
 const sentences=text.match(/[^.!?]+[.!?]+(?:\s+|$)/gu);
 if(!sentences?.length)return null;
 text=sentences.slice(0,2).join('').trim();
 if(text.length<18||text.length>260||/[\r\n<>]/.test(text))return null;
 const words=text.toLowerCase().match(/[\p{L}\p{N}]+/gu)||[];
 if(words.length<4||new Set(words).size/words.length<.48)return null;
 const anchors={fr:{identity:/oculus|archive/i,cosmos:/\b42\b|quarante[- ]deux/i,dreams:/rêv|donn|machine|archive/i,art:/sculpt|matière|art|artisan/i,books:/livre|catalogue|ouvrage/i,joke:/bug|logiciel|code|donn|programme|informat/i},en:{identity:/oculus|archive/i,cosmos:/\b42\b|forty[- ]two/i,dreams:/dream|data|machine|archive/i,art:/sculpt|matter|art|craft/i,books:/book|catalog|volume/i,joke:/bug|software|code|data|program|comput/i}};
 return anchors[lang][topic].test(text)?text:null;
}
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
  // A concrete example is easier for a very small multilingual model than an abstract persona.
  const messages=[
   {role:'system',content:lang==='fr'?'Tu écris les répliques courtes d’OCULUS, un personnage fictif de science-fiction. Français uniquement. Une ou deux phrases, pas de narration.':'Write short dialogue lines for OCULUS, a fictional science-fiction character. English only. One or two sentences, no narration.'},
   {role:'user',content:lang==='fr'?'Que penses-tu des archives ?':'What do you think of archives?'},
   {role:'assistant',content:lang==='fr'?'Les archives ont une qualité rare : elles ne parlent que quand on les consulte.':'Archives have one rare quality: they only speak when consulted.'},
   {role:'user',content:pool[d.topic]}
  ];
  const started=performance.now();
  const r=await generator(messages,{max_new_tokens:64,do_sample:false,repetition_penalty:1.10,return_full_text:false});
  let raw=r?.[0]?.generated_text;
  if(Array.isArray(raw))raw=raw.at(-1)?.content;
  if(typeof raw!=='string'||!raw.trim())throw Error('Empty generation');
  const accepted=candidate(raw,lang,d.topic);
  self.postMessage({type:'answer',text:accepted??fallback[lang][d.topic],source:accepted?'generated':'scripted',seconds:(performance.now()-started)/1000});

 }catch(e){self.postMessage({type:'error',stage:'generate',message:String(e.message||e).slice(0,250)});}
 finally{busy=false;}
};