/* CONVERGENTIA aggregate exchange, strictly separate from evidence. */
(async()=>{
 const n=document.getElementById('miner-status'),fr=document.documentElement.lang!=='en';
 const tr=(a,b)=>fr?a:b;
 try{
  const [a,b]=await Promise.all([fetch('../convergentia/exchange.json'),fetch('../convergentia/manifest.json')]);
  if(!a.ok||!b.ok)throw Error('HTTP');
  const bytes=await a.arrayBuffer(),m=await b.json();
  const sha=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes)),v=>v.toString(16).padStart(2,'0')).join('');
  if(m.schema!=='oculus.convergentia.manifest.v1'||m.sha256!==sha||m.bytes!==bytes.byteLength||m.record_kind!=='aggregate-metadata')throw Error('integrity');
  const x=JSON.parse(new TextDecoder('utf-8',{fatal:true}).decode(bytes));
  if(x.schema!=='oculus.convergentia.v1'||x.record_kind!=='aggregate-metadata'||x.epistemic_status!=='metadata-only'||x.promotion!=='not-evidence-or-training'||x.source.commit!==m.upstream_commit||x.source.git_blob_sha1!==m.upstream_git_blob_sha1||x.source.raw_sha256!==m.upstream_raw_sha256)throw Error('contract');
  const allowed=new Set('crossref openalex zenodo arxiv hal europepmc github internetarchive softwareheritage nasa'.split(' '));
  if(!Array.isArray(x.sources)||x.sources.length!==10||new Set(x.sources.map(s=>s.source)).size!==10||x.sources.some(s=>!allowed.has(s.source)||!Number.isSafeInteger(s.total)||s.total<0)||x.sources.reduce((a,s)=>a+s.total,0)!==x.total||x.sources.filter(s=>s.status==='ok').length!==x.successful_sources)throw Error('counts');
  const date=new Date(x.collected_at).toLocaleString(fr?'fr-FR':'en-GB',{timeZone:'Europe/Paris'});
  n.textContent=date+' (Paris) : '+x.total+' '+tr('notices cumulées par source ; ','cumulative source-local records; ')+x.successful_sources+'/'+x.sources.length+' '+tr('sources sans erreur. Échange v1 vérifié ; instantané daté, non dédupliqué entre sources, non assimilable à des résultats scientifiques.','sources without error. Verified v1 exchange; dated snapshot, not deduplicated across sources or equivalent to scientific results.');
  const ul=document.createElement('ul');
  for(const s of x.sources){const li=document.createElement('li');li.textContent=s.source+' : '+s.total+' · '+s.status+' · '+tr('ajoutées : ','added: ')+s.added+' · '+tr('reçues : ','received: ')+(s.received??tr('inconnu','unknown'));ul.append(li);}
  const p=document.createElement('p'),link=document.createElement('a');link.href='../convergentia/exchange.json';link.textContent=tr('Échange JSON vérifié','Verified JSON exchange');p.append(link);
  n.after(ul,p);
 }catch{n.textContent=tr('Échange indisponible ou intégrité non vérifiée.','Exchange unavailable or integrity not verified.');}
})();