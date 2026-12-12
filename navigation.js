'use strict';

/* NAVIGATIO progressive enhancement: without JS all five entries remain visible. */
(() => {
 const nav=document.querySelector('#lf-primary-navigation');
 const toggle=document.querySelector('.lf-nav-toggle');
 if(!nav||!toggle)return;
 const media=window.matchMedia('(max-width:760px)');
 const groups=[...nav.querySelectorAll('.lf-nav-group')];
 function closeGroups(){for(const g of groups)g.open=false;}
 function setMenu(open){nav.hidden=!open;toggle.setAttribute('aria-expanded',String(open));if(!open)closeGroups();}
 function sync(){const focused=nav.contains(document.activeElement);const onToggle=document.activeElement===toggle;toggle.hidden=!media.matches;setMenu(!media.matches);if(media.matches&&focused)toggle.focus();else if(!media.matches&&onToggle)nav.querySelector('a')?.focus();}
 toggle.addEventListener('click',()=>setMenu(nav.hidden));
 for(const g of groups)g.addEventListener('toggle',()=>{if(g.open)for(const other of groups)if(other!==g)other.open=false;});
 document.addEventListener('keydown',e=>{
  if(e.key!=='Escape')return;
  const g=groups.find(x=>x.open&&x.contains(document.activeElement));
  if(g){e.preventDefault();g.open=false;g.querySelector('summary').focus();return;}
  if(media.matches&&!nav.hidden&&(nav.contains(document.activeElement)||document.activeElement===toggle)){e.preventDefault();setMenu(false);toggle.focus();}
 });
 document.addEventListener('pointerdown',e=>{if(!nav.contains(e.target)&&!toggle.contains(e.target))closeGroups();});
 if(media.addEventListener)media.addEventListener('change',sync);else media.addListener(sync);
 sync();
})();
