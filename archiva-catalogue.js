'use strict';
(function(){
 function normalize(s){return String(s||'').normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().trim();}
 function matches(text,facets,query,selected){
   return normalize(query).split(/\s+/).filter(Boolean).every(w=>normalize(text).includes(w))
     && Object.keys(selected).every(k=>!selected[k]||facets[k]===selected[k]);
 }
 if(typeof module!=='undefined'&&module.exports)module.exports={matches};
 if(typeof document==='undefined')return;
 for(const scope of document.querySelectorAll('[data-archive-catalogue]')){
   const query=scope.querySelector('[data-archive-query]'),count=scope.querySelector('[data-archive-count]');
   const keys=['institution','edition','release','status'];
   const selectors=keys.map(k=>scope.querySelector('[data-archive-'+k+']'));
   const rows=[...scope.querySelectorAll('[data-archive-record]')];
   function update(){
     const selected=Object.fromEntries(keys.map((k,i)=>[k,selectors[i].value]));
     let n=0;
     for(const row of rows){
       const facets=Object.fromEntries(keys.map(k=>[k,row.getAttribute('data-archive-'+k)]));
       row.hidden=!matches(row.textContent,facets,query.value,selected);
       if(!row.hidden)n++;
     }
     count.textContent=n+(document.documentElement.lang==='fr'?' résultats':' results');
   }
   query.addEventListener('input',update);
   selectors.forEach(s=>s.addEventListener('change',update));
   scope.querySelector('[data-archive-reset]').addEventListener('click',()=>{query.value='';selectors.forEach(s=>s.value='');update();});
   update();
 }
})();
