/* Lazy, client-side search of the public editorial archive. */
(()=>{"use strict";for(const el of document.querySelectorAll("[data-editorial-search]")){
 const q=el.querySelector("[data-editorial-query]"), t=el.querySelector("[data-editorial-topic]"), status=el.querySelector("[data-editorial-status]"), cards=[...el.querySelectorAll("[data-editorial-id]")];
 const fr=document.documentElement.lang==="fr", norm=s=>String(s||"").normalize("NFD").replace(/[\u0300-\u036f]/g,"").toLowerCase();
 let index=null, pending=null, failed=false;
 function update(){const terms=norm(q.value).trim().split(/\s+/).filter(Boolean);let n=0;
 for(const card of cards){const text=index?.get(card.dataset.editorialId)||norm(card.textContent);card.hidden=!(terms.every(w=>text.includes(w))&&(!t.value||card.dataset.topics.split(" ").includes(t.value)));if(!card.hidden)n++;}
 status.textContent=n+(fr?" articles":" articles")+(failed?(fr?" · recherche limitée aux notices":" · metadata-only search"):"");
 }
 function search(){update();if(!q.value.trim()||index||pending||failed)return;status.textContent=fr?"Chargement de l’index plein texte…":"Loading full-text index…";
 pending=fetch(el.dataset.index).then(r=>{if(!r.ok)throw Error(r.status);return r.json();}).then(p=>{if(p.schema!=="lf.substack.corpus.v1"||!Array.isArray(p.articles))throw Error("Invalid index");index=new Map(p.articles.map(a=>[a.id,norm(a.title+" "+a.description+" "+a.text)]));}).catch(()=>{failed=true;}).finally(()=>{pending=null;update();});}
 q.addEventListener("input",search);t.addEventListener("change",update);update();
}})();
