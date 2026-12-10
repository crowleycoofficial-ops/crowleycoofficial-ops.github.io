/* VALIDATIO: real Chromium navigation of existing educational modules, offline model path.
   No live collection, neural download or external publication examination. */
'use strict';
const {chromium}=require('../.validatio-test/node_modules/playwright-core');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const base='http://127.0.0.1:8768/';
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CHROME_PATH,headless:true,args:['--no-sandbox','--disable-dev-shm-usage']});
 try{
 const ctx=await browser.newContext({viewport:{width:390,height:844},reducedMotion:'reduce'});
 const requests=[],errors=[],failures=[],checks=[],blockedFonts=[];
 fs.mkdirSync('validatio-output',{recursive:true});
 ctx.on('request',r=>requests.push({url:r.url(),method:r.method()}));
 ctx.on('response',r=>{if(r.status()>=400&&!r.url().endsWith('/favicon.ico'))failures.push(r.url()+' '+r.status());});
 await ctx.route('**/*',r=>{
  const url=r.request().url();
  if(url.startsWith(base))return r.continue();
  if(/^https:\/\/fonts\.(?:googleapis|gstatic)\.com\//.test(url))blockedFonts.push(url);
  return r.abort();
 });
 const page=await ctx.newPage();page.on('pageerror',e=>errors.push(String(e)));
 async function visit(route){
  const res=await page.goto(base+route);assert.ok(res?.ok(),route);
 }
 async function ready(){await page.waitForFunction(()=>!document.querySelector('#ask').disabled);}
 async function query(input,q,expected){
  await page.locator(input).fill(q);await page.locator('#ask').click();
  assert.ok((await page.locator('#results').textContent()).includes(expected),q);
 }
 for(const lang of ['fr','en']){
  const fr=lang==='fr';
  await visit('orchestratio/'+lang+'.html');
  assert.equal(await page.locator('html').getAttribute('lang'),lang);
  assert.equal(await page.locator('article').count(),11);
  const links=await page.locator('article a').evaluateAll(ns=>ns.map(n=>n.href));
  for(const url of links){
   assert.ok(url.startsWith(base));
   const res=await ctx.request.get(url.split('#')[0]);assert.ok(res.ok(),url);
  }
  checks.push(lang+':directory-11-routes');
  await visit('memoria/#'+lang);await page.reload();await ready();
  await query('#question',fr?'données manquantes zéro':'missing data zero','LF-NOT-062');
  checks.push(lang+':memoria');
  await visit('semantica/#'+lang);await page.reload();await ready();
  await page.locator('#query').fill(fr?'absence de mesure':'missing measurement');await page.locator('#ask').click();
  assert.equal(await page.locator('#choose').inputValue(),'missing');
  assert.ok(await page.locator('#results a').count()>0);
  checks.push(lang+':semantica');
  await visit('synthesis/#'+lang);await page.reload();await ready();
  await query('#query',fr?'absence de mesure':'missing measurement','LF-NOT-062');
  assert.equal(await page.locator('#rank').isDisabled(),true);
  await query('#query','xyzzy plover',fr?'Impossible de conclure':'No conclusion');
  checks.push(lang+':synthesis-abstention');
  await visit('expansio/#'+lang);await page.reload();await ready();
  await query('#query',fr?'identifiant stable':'stable identifier','LF-NOT-044');
  assert.equal(await page.locator('#load').isDisabled(),true);
  await page.waitForFunction(()=>document.querySelector('#miner-status').textContent.includes('73'));
  checks.push(lang+':expansio-observatory');
  await visit('critica/#'+lang);await page.reload();
  await page.waitForFunction(()=>document.querySelector('#results').querySelectorAll('details').length===18);
  checks.push(lang+':critica');
  for(const [route,n] of [['dialectica',4],['episteme',5],['logica',8],['inferentia',7]]){
   await visit(route+'/'+lang+'.html');
   assert.equal(await page.locator('html').getAttribute('lang'),lang);
   assert.equal(await page.locator('article').count(),n);
   checks.push(lang+':'+route);
  }
 }
 // Home console: the PR build does not contain generated audio, so the
 // voice manifest is intentionally stubbed; no audio behavior is certified.
 // This standalone audit deliberately blocks the MASTER asset. The neutral
 // unavailable state must preserve the dialogue without a legacy renderer.
 await ctx.route(base+'master/oculus-master.js',r=>r.abort());
 await ctx.route(base+'vox/manifest.json',r=>r.fulfill({status:200,contentType:'application/json',body:'{"voice":"ABYSS SIREN","records":[]}'}));
 for(const lang of ['fr','en']){
  await visit(lang+'/');
  const paths=await page.locator('[data-public-path]').evaluateAll(ns=>ns.map(n=>n.getAttribute('data-public-path')));
  assert.deepEqual(paths,['craft','books','research','technology','archives','about']);
  assert.equal(await page.locator('.public-author').textContent(),'François Mathieu');
  assert.ok(await page.locator('.public-intro').evaluate(e=>e.getBoundingClientRect().top<window.innerHeight));
  const nav=page.locator('#lf-primary-navigation'),menu=page.locator('.lf-nav-toggle');
  assert.equal(await menu.isVisible(),true);
  assert.equal(await menu.getAttribute('aria-expanded'),'false');
  assert.equal(await nav.isHidden(),true);
  await menu.click();
  assert.equal(await nav.isVisible(),true);
  assert.equal(await nav.locator(':scope > a, :scope > details').count(),5);
  assert.equal(await nav.locator('a').count(),11);
  const group=nav.locator('details').first();
  await group.locator('summary').click();
  assert.equal(await group.evaluate(e=>e.open),true);
  await group.locator('a').first().focus();
  await page.keyboard.press('Escape');
  assert.equal(await group.evaluate(e=>e.open),false);
  assert.equal(await group.locator('summary').evaluate(e=>e===document.activeElement),true);
  await page.keyboard.press('Escape');
  assert.equal(await nav.isHidden(),true);
  assert.equal(await menu.evaluate(e=>e===document.activeElement),true);
  checks.push(lang+':mobile-navigation');
  const panel=page.locator('[data-oculus]');
  const fold=page.locator('.home-fr-dialogue-fold');
  {
   assert.equal(await fold.count(),1);
   assert.equal(await fold.evaluate(e=>e.open),false);
   assert.equal(await panel.locator('[data-oculus-form]').isVisible(),false);
   await fold.locator(':scope > summary').click();
   assert.equal(await fold.evaluate(e=>e.open),true);
  }
  await panel.locator('[data-oculus-form] button').waitFor();
  await page.waitForFunction(()=>!document.querySelector('[data-oculus-form] button').disabled);
  assert.equal(await panel.getAttribute('data-optical-terminal'),'true');
  assert.equal(await panel.locator('[data-oculus-model]').count(),1);
  assert.equal(await panel.getAttribute('data-rendering'),'3d');
  await page.waitForFunction(()=>document.querySelector('[data-oculus]').dataset.oculusRenderer==='preview');
  const masterURL=base+'master/oculus-master.js';
  const before=requests.filter(r=>r.url===masterURL).length;
  await panel.locator('[data-oculus-activate]').click();
  await page.waitForFunction(()=>document.querySelector('[data-oculus]').dataset.oculusRenderer==='unavailable');
  assert.equal(requests.filter(r=>r.url===masterURL).length,before+1);
  assert.equal(await panel.locator('[data-oculus-activate]').isEnabled(),true);
  assert.equal(await panel.locator('[data-oculus-fallback],[data-oculus-canvas]').count(),0);
  assert.equal(await panel.locator('[data-oculus-loading]').isVisible(),true);
  assert.equal(await panel.locator('[data-oculus-toggle]').isHidden(),true);
  const input=panel.locator('#oculus-question'),answer=panel.locator('[data-oculus-answer]');
  await input.fill(lang==='fr'?'les labs fonctionne ?':'Do the labs work?');
  await panel.locator('[data-oculus-form] button').click();
  await answer.locator('a').waitFor();
  assert.ok((await answer.textContent()).includes('54'));
  assert.ok((await answer.textContent()).includes('22'));
  await input.fill(lang==='fr'?'données manquantes zéro':'missing data zero');
  await panel.locator('[data-oculus-form] button').click();
  await answer.locator('article').first().waitFor();
  assert.equal(await answer.locator('article').count(),3);
  assert.equal(await panel.locator('[data-oculus-read-answer]').isHidden(),true);
  await input.fill(lang==='fr'?"Quel est le prix d’un atelier fouet ?":"What is the price of a whip workshop?");
  await panel.locator('[data-oculus-form] button').click();
  await answer.locator('a[href="craft/contact/"]').waitFor();
  assert.ok((await answer.textContent()).includes(lang==='fr'?'Aucun tarif':'No price list'));
  checks.push(lang+':contact-intent');
  for(const [q,route] of (lang==='fr'?[['Qui est François Mathieu ?','about/'],['Qu’est-ce que Lux Ferox ?','craft/'],['Qu’est-ce que MINERS ?','miners/'],['Qu’est-ce que SkyWatch ?','technology/skywatch/']]:[['Who is François Mathieu?','about/'],['What is Lux Ferox?','craft/'],['What is MINERS?','miners/'],['What is SkyWatch?','technology/skywatch/']])){
   await input.fill(q);await panel.locator('[data-oculus-form] button').click();
   await answer.locator('a[href="'+route+'"]').waitFor();
  }
  await input.fill(lang==='fr'?'Quel est son parcours professionnel ?':'What is his professional background?');
  await panel.locator('[data-oculus-form] button').click();
  await page.waitForFunction(()=>document.querySelector('[data-oculus-dialogue]').dataset.oculusState==='clarification');
  await input.fill(lang==='fr'?'Qui se cache derrière ce site ?':'Who built this portal?');
  await panel.locator('[data-oculus-form] button').click();
  await answer.locator('a[href="about/"]').waitFor();
  await input.fill(lang==='fr'?'Quel est son parcours professionnel ?':'What is his professional background?');
  await panel.locator('[data-oculus-form] button').click();
  await answer.locator('article a[href^="craft/profile/#career-"]').first().waitFor();
  assert.ok(await answer.locator('article a[href^="craft/profile/#career-"]').count()>3);
  await input.fill(lang==='fr'?'Que sais-tu réellement faire ?':'What are your capabilities?');
  await panel.locator('[data-oculus-form] button').click();
  await answer.locator('a[href="ai/assistant/"]').waitFor();
  await input.fill(lang==='fr'?'borne de Landauer':'Landauer bound');
  await panel.locator('[data-oculus-form] button').click();
  await answer.locator('article blockquote').first().waitFor();
  await input.fill(lang==='fr'?'Et à 600 K ?':'And at 600 K?');
  await panel.locator('[data-oculus-form] button').click();
  await page.waitForFunction(()=>document.querySelector('[data-oculus-dialogue]').dataset.oculusState==='reasoning');
  assert.ok((await answer.textContent()).includes('600'));
  assert.equal(await panel.locator('[data-oculus-synthesis]').count(),0);
  assert.equal(await page.locator('[data-oculus-dialogue]').getAttribute('data-oculus-capability'),'calculation');
  await input.fill('Landauer -300 K');
  await panel.locator('[data-oculus-form] button').click();
  await page.waitForFunction(()=>document.querySelector('[data-oculus-dialogue]').dataset.oculusState==='clarification');
  assert.equal(await panel.locator('[data-oculus-synthesis]').count(),0);
  await input.fill('Landauer 1e3 K');
  await panel.locator('[data-oculus-form] button').click();
  await page.waitForFunction(()=>document.querySelector('[data-oculus-dialogue]').dataset.oculusState==='reasoning');
  assert.ok((await answer.textContent()).includes('1000'));
  assert.ok((await answer.textContent()).includes((1.380649e-23*1000*Math.LN2).toExponential(6)));
  await panel.locator('[data-oculus-clear]').click();
  assert.equal(await answer.textContent(),'');
  assert.equal(await panel.locator('[data-oculus-synthesis]').count(),0);
  await input.fill(lang==='fr'?'Quel lien entre la moyenne et la médiane ?':'What is the relationship between the mean and median?');
  await panel.locator('[data-oculus-form] button').click();
  await page.waitForFunction(()=>document.querySelector('[data-oculus-dialogue]').dataset.oculusCapability==='semantic');
  assert.ok((await answer.textContent()).includes('LF-NOT-061-01'));
  await panel.locator('[data-oculus-clear]').click();
  assert.ok(await panel.locator('[data-oculus-dense]').isHidden());
  checks.push(lang+':qwen-disabled-no-vector-artifact');
  checks.push(lang+':pragmatica-semantic-and-context');
  checks.push(lang+':bounded-context-and-reasoning');
  checks.push(lang+':documentary-corpus');
  checks.push(lang+':visitor-orientation');
  checks.push(lang+':home-console');
 }
 assert.ok(!requests.some(r=>/\/runtime\/|\.onnx(?:$|\?)|\/anima\/|\/oculus3d\.js/.test(r.url)));
 // Alter a single byte in a response while keeping the original manifest.
 // The UI must fail closed instead of displaying unverified passages.
 await page.route('**/memoria/cards.json',async route=>{
  const res=await route.fetch();const body=await res.text();
  await route.fulfill({response:res,body:body+' '});
 });
 await visit('memoria/#fr');await page.reload();
 await page.waitForFunction(()=>document.querySelector('#status').textContent.includes('intégrité non vérifiée'));
 assert.equal(await page.locator('#ask').isDisabled(),true);
 checks.push('tampered-memory-rejected');
 assert.deepEqual(errors,[]);assert.deepEqual(failures,[]);
 const unexpected=requests.filter(r=>!r.url.startsWith(base)&&!blockedFonts.includes(r.url)||r.method!=='GET');
 assert.deepEqual(unexpected,[]);
 // LIMEN: native navigation and static access with scripts disabled.
 const staticCtx=await browser.newContext({javaScriptEnabled:false,viewport:{width:320,height:800}});
 await staticCtx.route('**/*',r=>r.request().url().startsWith(base)?r.continue():r.abort());
 try{
  for(const lang of ['fr','en']){
   const p=await staticCtx.newPage();
   await p.goto(base+lang+'/');
   const direct=p.locator('.limen-quick a');
   assert.equal(await direct.count(),5);
   assert.deepEqual(await direct.evaluateAll(links=>links.map(a=>new URL(a.href).pathname)),
    ['craft/','books/','research/','technology/','craft/whipmaking/atelier/'].map(route=>'/'+lang+'/'+route));
   for(const a of await direct.all())assert.ok(await a.isVisible());
   assert.equal(await p.locator('[data-oculus-form]').isHidden(),true);
   assert.equal(await p.locator('[data-oculus-clear]').isHidden(),true);
   {
    const fold=p.locator('.home-fr-dialogue-fold');
    assert.equal(await fold.count(),1);
    assert.equal(await fold.locator(':scope > summary').isVisible(),true);
    await fold.locator(':scope > summary').click();
    assert.equal(await p.locator('[data-oculus-form]').isHidden(),true);
    assert.equal(await p.locator('[data-oculus-clear]').isHidden(),true);
   }
   assert.equal(await p.locator('[data-limen-static]').isVisible(),true);
   const nav=p.locator('#lf-primary-navigation');
   assert.ok(await nav.isVisible());
   await nav.locator('details').first().locator('summary').click();
   assert.ok(await nav.locator('details').first().locator('a').first().isVisible());
   await direct.nth(3).click();
   assert.equal(await p.locator('[data-limen-status]').count(),4);
   checks.push(lang+':limen-no-js-navigation-and-status');
   await p.close();
  }
 }finally{await staticCtx.close();}
 const desktop=await ctx.newPage();desktop.on('pageerror',e=>errors.push(String(e)));
 await desktop.setViewportSize({width:1440,height:1000});
 await desktop.goto(base+'fr/');
 await desktop.locator('[data-oculus]').screenshot({path:'validatio-output/oculus-desktop.png',animations:'disabled'});
 const desktopFold=desktop.locator('.home-fr-dialogue-fold');
 assert.equal(await desktopFold.evaluate(e=>e.open),false);
 await desktopFold.locator(':scope > summary').click();
 assert.equal(await desktopFold.evaluate(e=>e.open),true);
 await desktop.waitForFunction(()=>!document.querySelector('[data-oculus-form] button').disabled);
 await desktop.locator('#oculus-question').fill('les labs fonctionne ?');
 await desktop.locator('[data-oculus-form] button').click();
 await desktop.locator('[data-oculus-answer] a').waitFor();
 assert.equal(await desktop.locator('[data-oculus-answer]').getAttribute('aria-busy'),'false');
 assert.equal(await desktop.locator('[data-limen-static]').isHidden(),true);
 await desktop.locator('[data-oculus]').screenshot({path:'validatio-output/oculus-dialogue.png',animations:'disabled'});
 await desktop.close();
 assert.deepEqual(errors,[]);
 assert.deepEqual(failures,[]);
 assert.deepEqual(requests.filter(r=>!r.url.startsWith(base)&&!blockedFonts.includes(r.url)||r.method!=='GET'),[]);
 const result={schema:'oculus.validatio.browser.v1',browser:browser.version(),viewport:[390,844],checks,request_count:requests.length,external_requests:requests.filter(r=>!r.url.startsWith(base)).length,blocked_font_requests:blockedFonts.length,external_requests_allowed:0,page_errors:0,http_errors:0,scope:'Local educational interfaces and neutral MASTER-unavailable state; real GLB is tested separately by Pages prepare-master. No neural inference, audio or visual-quality certification.'};
 fs.mkdirSync('validatio-output',{recursive:true});fs.writeFileSync('validatio-output/browser.json',JSON.stringify(result,null,2)+'\n');
 console.log('VALIDATIO_BROWSER_PASS',JSON.stringify(result));
 }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exit(1)});
