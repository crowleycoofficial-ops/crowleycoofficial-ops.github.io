'use strict';
const filter=document.querySelector('[data-filter]');
if(filter){const cards=[...document.querySelectorAll('.section .card')];filter.addEventListener('input',()=>{const q=filter.value.toLocaleLowerCase().trim();for(const card of cards){card.hidden=!card.textContent.toLocaleLowerCase().includes(q);}});}

const normalize=s=>s.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLocaleLowerCase().trim();
for(const scope of document.querySelectorAll('[data-discovery]')){
 const q=scope.querySelector('[data-query]'),t=scope.querySelector('[data-trade-filter]'),r=scope.querySelector('[data-region-filter]'),count=scope.querySelector('[data-count]');
 const rows=[...scope.querySelectorAll('.discovery-record')], indexed=rows.map(el=>[el,normalize(el.textContent)]);
 const update=()=>{const terms=normalize(q.value).split(/\s+/).filter(Boolean);let n=0;for(const [el,body] of indexed){el.hidden=!(terms.every(term=>body.includes(term))&&(!t.value||el.dataset.trade===t.value)&&(!r||!r.value||el.dataset.region===r.value));if(!el.hidden)n++;}count.textContent=n+(document.documentElement.lang==='fr'?' résultats':' results'); for(const marker of document.querySelectorAll('.atlas-points [data-place]')){const target=document.getElementById(marker.dataset.place);marker.hidden=Boolean(target&&target.hidden);}};
 scope.addEventListener('input',update);scope.addEventListener('change',update);
 const reset=scope.querySelector('[data-reset]');if(reset)reset.addEventListener('click',()=>{q.value='';t.value='';if(r)r.value='';update();q.focus();});
 for(const a of document.querySelectorAll('.atlas-points a'))a.addEventListener('click',()=>{q.value='';t.value='';if(r)r.value='';update();});
 update();
}

for(const scope of document.querySelectorAll('[data-resource-search]')){
 const q=scope.querySelector('[data-resource-query]'),k=scope.querySelector('[data-resource-kind]'),count=scope.querySelector('[data-resource-count]');
 const rows=[...scope.querySelectorAll('.discovery-record')].map(e=>[e,normalize(e.textContent)]);
 const update=()=>{let n=0;const words=normalize(q.value).split(/\s+/).filter(Boolean);for(const [e,t] of rows){e.hidden=!((!k.value||e.dataset.kind===k.value)&&words.every(w=>t.includes(w)));if(!e.hidden)n++;}count.textContent=n+(document.documentElement.lang==='fr'?' résultats':' results');};
 q.addEventListener('input',update);k.addEventListener('change',update);
 scope.querySelector('[data-resource-reset]').addEventListener('click',()=>{q.value='';k.value='';update();q.focus();});update();
}

for(const scope of document.querySelectorAll('[data-artisan-directory]')){
 const q=scope.querySelector('[data-artisan-query]'),country=scope.querySelector('[data-artisan-country]'),status=scope.querySelector('[data-artisan-status]'),count=scope.querySelector('[data-artisan-count]');
 if(!q||!country||!status||!count)continue;
 const rows=[...scope.querySelectorAll('[data-artisan-record]')].map(e=>[e,normalize(e.textContent)]);
 const update=()=>{let n=0;const words=normalize(q.value).split(/\s+/).filter(Boolean);
 for(const [e,body] of rows){e.hidden=!((!country.value||e.dataset.country===country.value)&&(!status.value||e.dataset.status===status.value)&&words.every(w=>body.includes(w)));if(!e.hidden)n++;}
 count.textContent=n+(document.documentElement.lang==='fr'?' fiches':' records');};
 scope.addEventListener('input',update);scope.addEventListener('change',update);update();
}

for(const scope of document.querySelectorAll('[data-portfolio]')){
 const input=scope.querySelector('[data-portfolio-query]'),count=scope.querySelector('[data-portfolio-count]');
 const records=[...scope.querySelectorAll('[data-portfolio-record]')].map(e=>[e,normalize(e.textContent)]);
 const update=()=>{let n=0;const words=normalize(input.value).split(/\s+/).filter(Boolean);for(const [e,t] of records){e.hidden=!words.every(w=>t.includes(w));if(!e.hidden)n++;}count.textContent=n+(document.documentElement.lang==='fr'?' photographies':' photographs');};
 input.addEventListener('input',update);update();
}
