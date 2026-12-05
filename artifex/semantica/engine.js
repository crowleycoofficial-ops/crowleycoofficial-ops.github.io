/* SEMANTICA: local curated graph, exact alias lookup, one-hop evidence. */
(function(root){
'use strict';
const normalize=s=>String(s||'').normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().replace(/œ/g,'oe').replace(/[^a-z0-9]+/g,' ').trim();
const TYPES=new Set(['influences','contrasted-with','summarizes','qualifies','requires-context','distinct-from']);
function validate(graph,cards){
 if(graph?.schema!=='oculus.semantica.v1'||!Array.isArray(graph.nodes)||!Array.isArray(graph.edges))throw Error('Graph schema');
 const ids=new Set(),evidence=new Set(cards.map(c=>c.id)),keys=new Set();
 for(const n of graph.nodes){
  if(!/^[a-z-]+$/.test(n.id)||ids.has(n.id)||!Array.isArray(n.cards)||!n.cards.length||n.cards.some(id=>!evidence.has(id)))throw Error('Concept');
  for(const l of ['fr','en'])if(typeof n.label?.[l]!=='string'||!n.label[l].trim()||!Array.isArray(n.aliases?.[l])||n.aliases[l].some(a=>typeof a!=='string'||!normalize(a)))throw Error('Label');
  ids.add(n.id);
 }
 for(const e of graph.edges){
  const k=[e.from,e.type,e.to].join('/');
  if(!ids.has(e.from)||!ids.has(e.to)||e.from===e.to||!TYPES.has(e.type)||!evidence.has(e.evidence)||keys.has(k)||e.status!=='curated-interpretation')throw Error('Relation');
  for(const l of ['fr','en'])if(typeof e.statement?.[l]!=='string'||!e.statement[l].trim())throw Error('Statement');
  keys.add(k);
 }
 return graph;
}
function find(graph,q,lang='fr'){
 if(typeof q!=='string'||q.length>240||!['fr','en'].includes(lang))return [];
 const s=normalize(q);if(!s)return [];
 // Exact reviewed names or aliases; no speculative fuzzy extrapolation.
 return graph.nodes.filter(n=>[n.label[lang],...n.aliases[lang]].some(a=>normalize(a)===s));
}
function neighborhood(graph,id){
 const node=graph.nodes.find(n=>n.id===id);
 if(!node)return null;
 return {node,edges:graph.edges.filter(e=>e.from===id||e.to===id)};
}
const api={validate,find,neighborhood};
if(typeof module!=='undefined'&&module.exports)module.exports=api;else root.Semantica=api;
})(typeof globalThis!=='undefined'?globalThis:this);