const lang=location.hash==='#en'?'en':'fr',fr=lang==='fr',tr=(a,b)=>fr?a:b;
document.documentElement.lang=lang;
const $=id=>document.getElementById(id);
function el(tag,text){const n=document.createElement(tag);n.textContent=text;return n;}
function put(id,text){$(id).textContent=text;}
put('intro',tr('Explore les concepts et leurs relations documentées. Les liens ne sont pas des preuves causales.','Explore concepts and documented relations. Links are not causal evidence.'));
put('label',tr('Concept','Concept'));put('ask',tr('Explorer','Explore'));put('choose-label',tr('Ou choisir dans le graphe','Or choose from the graph'));
put('back',tr('Retour à MEMORIA','Back to MEMORIA'));$('back').href='../memoria/#'+lang;
let graph,cards;
const types={'influences':['influence','influences'],'contrasted-with':['se distingue de','contrasted with'],'summarizes':['résume','summarizes'],'qualifies':['nuance','qualifies'],'requires-context':['requiert un contexte lié à','requires context related to'],'distinct-from':['distinct de','distinct from']};
async function verified(file,manifest){
 const [a,b]=await Promise.all([fetch(file),fetch(manifest)]);
 if(!a.ok||!b.ok)throw Error('HTTP');
 const bytes=await a.arrayBuffer(),m=await b.json();
 const sha=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes)),v=>v.toString(16).padStart(2,'0')).join('');
 if(m.sha256!==sha||m.bytes!==bytes.byteLength)throw Error('Integrity');
 return {data:JSON.parse(new TextDecoder('utf-8',{fatal:true}).decode(bytes)),sha,m};
}
function evidence(id){
 const c=cards.get(id),block=el('details','');
 block.append(el('summary',tr('Passage source : ','Source excerpt: ')+c.heading[lang]),el('blockquote',c.text[lang]),el('p',tr('Limites : ','Limitations: ')+c.limits[lang]));
 const a=el('a',tr('Lire la note','Read note'));a.href='../'+lang+'/'+c.path;block.append(a);return block;
}
function render(id){
 const out=$('results');out.replaceChildren();const near=Semantica.neighborhood(graph,id);if(!near)return;
 $('choose').value=id;
 out.append(el('h2',near.node.label[lang]));
 const aliases=near.node.aliases[lang];if(aliases.length)out.append(el('p',tr('Alias : ','Aliases: ')+aliases.join(', ')));
 out.append(el('h3',tr('Passages associés','Associated excerpts')));
 for(const c of near.node.cards)out.append(evidence(c));
 out.append(el('h3',tr('Relations documentées','Documented relations')));
 if(!near.edges.length)out.append(el('p',tr('Aucune relation éditoriale enregistrée pour ce concept.','No curated relation recorded for this concept.')));
 for(const e of near.edges){
  const a=graph.nodes.find(n=>n.id===e.from),b=graph.nodes.find(n=>n.id===e.to),other=e.from===id?b:a;
  const section=el('article','');
  section.append(el('h4',a.label[lang]+' · '+types[e.type][fr?0:1]+' · '+b.label[lang]),el('p',e.statement[lang]),el('p',tr('Relation éditoriale, pas une loi générale.','Curated relation, not a general law.')),evidence(e.evidence));
  const btn=el('button',tr('Explorer : ','Explore: ')+other.label[lang]);btn.type='button';btn.addEventListener('click',()=>render(other.id));section.append(btn);out.append(section);
 }
}
(async()=>{
 try{
  const [g,m]=await Promise.all([verified('graph.json','manifest.json'),verified('../memoria/cards.json','../memoria/manifest.json')]);
  if(g.m.schema!=='oculus.semantica.manifest.v1'||m.m.schema!=='oculus.memoria.manifest.v1'||g.data.memoria_sha256!==m.sha||g.m.memoria_sha256!==m.sha)throw Error('Graph version mismatch');
  const pool=Memoria.validate(m.data);cards=new Map(pool.map(c=>[c.id,c]));
  graph=Semantica.validate(g.data,pool);
  if(g.m.concepts!==graph.nodes.length||g.m.relations!==graph.edges.length)throw Error('Graph counts');
  for(const n of [...graph.nodes].sort((a,b)=>a.label[lang].localeCompare(b.label[lang],lang))){const opt=el('option',n.label[lang]);opt.value=n.id;$('choose').append(opt);}
  $('ask').disabled=false;$('choose').disabled=false;
  put('status',graph.nodes.length+' '+tr('concepts · ','concepts · ')+graph.edges.length+' '+tr('relations · intégrité vérifiée','relations · integrity verified'));
 }catch{put('status',tr('Graphe indisponible ou intégrité non vérifiée.','Graph unavailable or integrity not verified.'));}
})();
$('choose').addEventListener('change',()=>{if(graph)render($('choose').value);});
$('search').addEventListener('submit',e=>{
 e.preventDefault();if(!graph)return;const matches=Semantica.find(graph,$('query').value,lang);
 if(matches.length===1){render(matches[0].id);return;}
 const out=$('results');out.replaceChildren();
 if(!matches.length){out.append(el('p',tr('Concept absent du graphe. Aucune relation ne peut être déduite.','Concept absent from the graph. No relation can be inferred.')));return;}
 for(const n of matches){const btn=el('button',n.label[lang]);btn.type='button';btn.addEventListener('click',()=>render(n.id));out.append(btn);}
});