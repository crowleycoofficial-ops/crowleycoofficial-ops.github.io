/* Public pinned collection counters, not evidence for scientific claims. */
(async()=>{
 const n=document.getElementById('miner-status'),fr=document.documentElement.lang!=='en';
 try{
  const r=await fetch('miners.json');if(!r.ok)throw Error('HTTP');
  const x=await r.json();
  if(x.schema!=='oculus.miners.observatory.v1'||!Array.isArray(x.sources)||x.sources.some(s=>!Number.isInteger(s.total)||s.total<0)||x.sources.reduce((a,s)=>a+s.total,0)!==x.total)throw Error('schema');
  const date=new Date(x.collected_at).toLocaleString(fr?'fr-FR':'en-GB',{timeZone:'Europe/Paris'});
  n.textContent=fr?date+' (Paris) : '+x.total+' notices cumulées par source ; '+x.sources.filter(s=>s.status==='ok').length+'/'+x.sources.length+' sources sans erreur lors de ce cycle. Instantané daté, non dédupliqué entre sources ; ne constitue pas un corpus de résultats scientifiques validés.':date+' (Paris): '+x.total+' cumulative source-local records; '+x.sources.filter(s=>s.status==='ok').length+'/'+x.sources.length+' sources without error during this run. Dated snapshot, not deduplicated across sources or validated scientific results.';
  const ul=document.createElement('ul');
  for(const s of x.sources){const li=document.createElement('li');li.textContent=s.source+' : '+s.total+' · '+s.status;ul.append(li);}
  n.after(ul);
 }catch{n.textContent=fr?'Instantané indisponible.':'Snapshot unavailable.';}
})();