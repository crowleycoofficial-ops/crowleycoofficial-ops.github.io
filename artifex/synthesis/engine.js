/* SYNTHESIS I: source-first composition, deterministic citations, bounded optional ranking. */
(function(root){
'use strict';
const M=typeof module!=='undefined'&&module.exports?require('../memoria/engine.js'):root.Memoria;
const S=typeof module!=='undefined'&&module.exports?require('../semantica/engine.js'):root.Semantica;
function compose(cards,graph,query,lang='fr',prepared=null){
 if(typeof query!=='string'||query.length>240||!['fr','en'].includes(lang))return {status:'abstain',evidence:[],relations:[],concepts:[]};
 const direct=prepared?prepared(query,3):M.search(cards,query,lang,3), concepts=S.find(graph,query,lang);
 const byId=new Map(cards.map(c=>[c.id,c]));
 const ids=new Set(direct.map(c=>c.id));
 // Exact concept resolution is the only expansion path. Neighbors are not
 // treated as inferred answers, and every displayed relation retains evidence.
 for(const n of concepts)for(const id of n.cards)if(ids.size<5)ids.add(id);
 if(!ids.size)return {status:'abstain',evidence:[],relations:[],concepts:[]};
 const relations=graph.edges.filter(e=>concepts.some(n=>n.id===e.from||n.id===e.to)).map(e=>({...e,source:byId.get(e.evidence)}));
 if(relations.some(e=>!e.source))throw Error('Missing relation evidence');
 return {status:'evidence',evidence:[...ids].map(id=>byId.get(id)),relations,concepts:concepts.map(n=>n.id),language:lang};
}
function select(result,raw){
 // A neural proposal may only reorder already retrieved, immutable excerpts.
 // No generated prose or generated source identifier is ever published.
 if(result.status!=='evidence'||typeof raw!=='string'||!/^[1-5]$/.test(raw.trim()))return {result,accepted:false};
 const i=Number(raw.trim())-1;if(i>=result.evidence.length)return {result,accepted:false};
 const list=result.evidence.slice();const [chosen]=list.splice(i,1);
 return {result:{...result,evidence:[chosen,...list]},accepted:true};
}
const api={compose,select};
if(typeof module!=='undefined'&&module.exports)module.exports=api;else root.Synthesis=api;
})(typeof globalThis!=='undefined'?globalThis:this);