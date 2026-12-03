'use strict';
const filter=document.querySelector('[data-filter]');
if(filter){const cards=[...document.querySelectorAll('.section .card')];filter.addEventListener('input',()=>{const q=filter.value.toLocaleLowerCase().trim();for(const card of cards){card.hidden=!card.textContent.toLocaleLowerCase().includes(q);}});}
