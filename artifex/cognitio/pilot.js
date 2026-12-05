const lang=location.hash==='#en'?'en':'fr',fr=lang==='fr';
document.documentElement.lang=lang;
const $=id=>document.getElementById(id),tr=(a,b)=>fr?a:b;
const set=(id,value)=>$(id).textContent=value;
set('intro',tr('Prototype de dialogue neuronal local.','Local neural dialogue prototype.'));
set('notice',tr('Activation volontaire : environ 520 Mo de poids depuis Hugging Face, plus le moteur local. Aucun appel API de génération. Le cache dépend du navigateur. Répliques fictives, parfois erronées.','Opt-in: approximately 520 MB of weights from Hugging Face, plus the local runtime. No generation API calls. Cache availability depends on the browser. Fictional replies may be incorrect.'));
set('load',tr('Activer le modèle local','Activate local model'));set('stop',tr('Libérer la mémoire','Release memory'));set('topic-label',tr('Sujet du dialogue','Dialogue topic'));set('generate',tr('Générer une réplique','Generate a line'));set('back',tr('Retour au portail','Return to portal'));set('books',tr('Catalogue','Catalogue'));
$('back').href='../'+lang+'/';$('books').href='../'+lang+'/books/';
const names={identity:'OCULUS identity',cosmos:'42 / Universe',dreams:'Electric dreams',art:'Art and sculpture',books:'Catalogue',joke:'Computer humour'};
if(!fr)for(const option of $('topic').options)option.textContent=names[option.value];
let worker=null,timer=null;
function status(a,b){set('status',tr(a,b));}
function state(mode){
 $('load').disabled=mode!=='idle';
 $('stop').disabled=mode==='idle';
 $('topic').disabled=mode!=='ready';
 $('generate').disabled=mode!=='ready';
 $('progress').hidden=mode!=='loading';
}
function clearTimer(){if(timer)clearTimeout(timer);timer=null;}
function release(){
 clearTimer();worker?.terminate();worker=null;state('idle');
 status('Modèle arrêté. Le cache peut conserver les fichiers.','Model stopped. The cache may retain files.');
}
function fail(message){
 release();status('Échec du modèle local : '+message,'Local model error: '+message);
}
$('load').addEventListener('click',()=>{
 if(worker)return;state('loading');$('progress').value=0;
 status('Chargement du moteur et du modèle…','Loading runtime and model…');
 try{
  worker=new Worker(new URL('./worker.js',import.meta.url),{type:'module'});
  const current=worker;
  worker.onerror=e=>{if(worker===current)fail(e.message||'Worker error');};
  worker.onmessage=({data:d})=>{
   if(worker!==current)return;
   if(d.type==='progress'){$('progress').value=Math.min(100,Math.max(0,d.value));set('status',d.file+' · '+Math.round(d.value)+' %');}
   else if(d.type==='ready'){clearTimer();state('ready');status('COGNITIO opérationnel / CPU local','COGNITIO online / local CPU');}
   else if(d.type==='answer'){clearTimer();set('answer',d.text);$('answer').dataset.source=d.source;set('metrics',d.seconds.toFixed(1)+' s · 0 '+tr('token facturé','billed tokens')+' · '+(d.source==='generated'?tr('Réplique générée localement','Locally generated line'):tr('Réplique scénarisée de secours','Scripted fallback')));state('ready');status('Canal ouvert','Channel open');}
   else if(d.type==='error')fail(d.message);
  };
  worker.postMessage({type:'load'});
  timer=setTimeout(()=>fail(tr('Délai de chargement dépassé','Loading timed out')),300000);
 }catch(e){fail(e.message);}
});
$('stop').addEventListener('click',release);
$('dialogue').addEventListener('submit',e=>{
 e.preventDefault();if(!worker||$('generate').disabled)return;
 state('generating');status('Calcul local…','Local inference…');set('answer','');set('metrics','');
 worker.postMessage({type:'generate',lang,topic:$('topic').value});
 timer=setTimeout(()=>fail(tr('Calcul trop lent pour cet appareil','Inference too slow for this device')),180000);
});
window.addEventListener('pagehide',release);state('idle');status('Mode inactif. Aucun poids téléchargé.','Inactive. No weights downloaded.');