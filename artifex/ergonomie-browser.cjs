// Real generated bilingual pages. Keyboard, reflow and no-JS checks, not WCAG certification.
const assert=require('node:assert/strict');
module.exports=async function ergonomie(browser,base){
 const routes=['','books/','technology/','research/'];
 const widths=[320,360,390,768,1280];
 const evidence=[];
 for(const lang of ['fr','en']){
  const ctx=await browser.newContext({viewport:{width:390,height:844},reducedMotion:'reduce'});
  await ctx.route('**/*',r=>r.request().url().startsWith(base)?r.continue():r.abort());
  try{
   const page=await ctx.newPage();
   for(const route of routes){
    await page.goto(base+lang+'/'+route);
    for(const width of widths){
     await page.setViewportSize({width,height:844});
     const data=await page.evaluate(()=>{
      const doc=document.documentElement;
      const main=document.querySelector('main');
      const offenders=[...main.querySelectorAll('*')].map(e=>({tag:e.tagName,cls:typeof e.className==='string'?e.className:'',right:Math.round(e.getBoundingClientRect().right),width:Math.round(e.getBoundingClientRect().width)})).filter(e=>e.right>doc.clientWidth+1&&e.width>0).slice(0,12);
      return {viewport:doc.clientWidth,scrollWidth:doc.scrollWidth,mainWidth:main?.clientWidth,mainScroll:main?.scrollWidth,offenders};
     });
     assert.ok(data.scrollWidth<=data.viewport+1,lang+'/'+route+' reflow '+width+' '+JSON.stringify(data));
     evidence.push({lang,route,width,...data});
    }
   }
   await page.setViewportSize({width:320,height:800});
   await page.goto(base+lang+'/books/');
   await page.keyboard.press('Tab');
   assert.equal(await page.evaluate(()=>document.activeElement?.classList.contains('skip')),true,'Skip link first');
   await page.keyboard.press('Enter');
   assert.equal(await page.evaluate(()=>document.activeElement?.id),'content','Skip destination focus');
   const scope=page.locator('[data-book-catalogue]');
   const query=scope.locator('[data-book-query]'),reset=scope.locator('[data-book-reset]'),count=scope.locator('[data-book-count]');
   const total=await scope.locator('.book-card').count();
   assert.ok(total>0);
   if(total>=8){
    await query.focus();await page.keyboard.type('daemon');
    assert.ok(await scope.locator('.book-card:visible').count()>0);
    await query.fill('zzzznoresultszzzz');
    assert.equal(await scope.locator('.book-card:visible').count(),0);
    assert.match(await count.textContent(),lang==='fr'?/Aucun ouvrage/:/No matching books/);
    await reset.focus();await page.keyboard.press('Enter');
    assert.equal(await scope.locator('.book-card:visible').count(),total);
    assert.equal(await query.inputValue(),'');
    assert.equal(await query.evaluate(e=>document.activeElement===e),true);
    assert.equal(await count.getAttribute('role'),'status');
    assert.equal(await query.evaluate(e=>getComputedStyle(e).outlineStyle),'solid');
   }else{
    assert.equal(await query.count(),0);
   }
   const card=scope.locator('.book-card').first();
   const titleLink=card.locator('h3 a');
   assert.equal(await card.locator('.button').count(),1);
   const detail=new URL(await titleLink.getAttribute('href'),page.url()).href;
   await titleLink.focus();
   assert.equal(await titleLink.evaluate(e=>getComputedStyle(e).outlineStyle),'solid');
   await Promise.all([page.waitForURL(detail),page.keyboard.press('Enter')]);
   assert.ok(await page.locator('#editions .edition-card').count()>0);
   const toggle=page.locator('.lf-nav-toggle'),nav=page.locator('#lf-primary-navigation');
   await toggle.focus();await page.keyboard.press('Enter');
   assert.equal(await toggle.getAttribute('aria-expanded'),'true');
   const group=nav.locator('details').first(),summary=group.locator(':scope > summary');
   await summary.focus();await page.keyboard.press('Enter');
   await group.locator('a').first().focus();await page.keyboard.press('Escape');
   assert.equal(await group.evaluate(e=>e.open),false);
   assert.equal(await summary.evaluate(e=>document.activeElement===e),true);
   await page.keyboard.press('Escape');
   assert.equal(await toggle.getAttribute('aria-expanded'),'false');
   assert.equal(await toggle.evaluate(e=>document.activeElement===e),true);
   await page.close();
  }finally{await ctx.close();}
  const plain=await browser.newContext({javaScriptEnabled:false,viewport:{width:320,height:800}});
  await plain.route('**/*',r=>r.request().url().startsWith(base)?r.continue():r.abort());
  try{
   const p=await plain.newPage();await p.goto(base+lang+'/books/');
   assert.equal(await p.locator('[data-book-controls]').isVisible(),false);
   assert.equal(await p.locator('.book-card:visible').count(),await p.locator('.book-card').count());
   assert.equal(await p.locator('#lf-primary-navigation').isVisible(),true);
  }finally{await plain.close();}
 }
 console.log('ERGONOMIE_IV_PASS',JSON.stringify({scope:'Chromium keyboard and CSS viewport reflow; no screen-reader or physical device test',reflow:evidence,keyboard_languages:2,no_js_languages:2}));
};
