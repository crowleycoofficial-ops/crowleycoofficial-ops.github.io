/* Real headless Chromium E5 worker on the built site, using evaluated candidate vectors in CI only.
   No device-performance or independent human relevance certification. */
'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),{chromium}=require('../.validatio-test/node_modules/playwright-core');
const base='http://127.0.0.1:8768/';
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CHROME_PATH,headless:true,args:['--no-sandbox','--disable-dev-shm-usage']});
 const ctx=await browser.newContext({viewport:{width:1366,height:768},reducedMotion:'reduce'}),requests=[],errors=[],checks=[];
 const p=await ctx.newPage();p.on('pageerror',e=>errors.push(String(e)));
 ctx.on('request',r=>requests.push({url:r.url(),method:r.method()}));
 await ctx.route('**/*',r=>{
  const u=new URL(r.request().url());
  if(u.origin===new URL(base).origin)return r.continue();
  if(/^(?:huggingface\.co|hf\.co|.*\.huggingface\.co|.*\.hf\.co)$/.test(u.hostname)&&r.request().method()==='GET')return r.continue();
  return r.abort();
 });
 await ctx.route(base+'master/oculus-master.js',r=>r.abort());
 async function ask(lang,q){
  await p.goto(base+lang+'/');
  const fold=p.locator('.home-fr-dialogue-fold');
  assert.equal(await fold.count(),1);
  assert.equal(await fold.evaluate(e=>e.open),false);
  await fold.locator(':scope > summary').click();
  assert.equal(await fold.evaluate(e=>e.open),true);
  await p.waitForFunction(()=>!document.querySelector('[data-oculus-form] button').disabled);
  assert.equal(await p.locator('[data-oculus-synthesis]').count(),0);
  assert.equal(await p.locator('[data-oculus-dense]').isHidden(),true);
  await p.locator('#oculus-question').fill(q);
  await p.locator('[data-oculus-form] button').click();
  await p.waitForFunction(()=>!!document.querySelector('[data-oculus-dialogue]').dataset.oculusState);
  assert.equal(await p.locator('[data-oculus-dense]').isVisible(),true);
 }
 try{
  for(const [lang,q] of [['fr','Quelle est la limite de diffraction ?'],['en','What is the diffraction limit?']]){
   const before=requests.length;
   await ask(lang,q);
   assert.ok(!requests.slice(before).some(r=>/\/runtime\/|\.onnx(?:$|\?)|\/dense-index\//.test(r.url)), 'Neural assets before explicit opt-in');
   const original=await p.locator('[data-oculus-answer]').textContent();
   const t=Date.now();
   await p.locator('[data-oculus-dense]').click();
   await p.waitForFunction(()=>!document.querySelector('[data-oculus-dense]').disabled,{}, {timeout:300000});
   const links=await p.locator('[data-oculus-dense-result] li a').evaluateAll(a=>a.map(x=>x.getAttribute('href')));
   assert.equal(links.length,5,await p.locator('[data-oculus-dense-result]').textContent());
   assert.equal(await p.locator('[data-oculus-answer]').textContent(),original);
   const elapsedMs=Date.now()-t;
   for(const link of links){assert.match(link,/^[a-z0-9/-]+\/(?:#[a-z0-9-]+)?$/);const res=await ctx.request.get(base+lang+'/'+link.split('#')[0]);assert.ok(res.ok(),link);}
   checks.push({lang,check:'real E5 optional worker, original answer unchanged',elapsedMs,links});
   await p.locator('[data-oculus-clear]').click();
   assert.equal(await p.locator('[data-oculus-dense-result]').textContent(),'');
  }
  // Reject corrupted bytes before loading a model. Keep the ordinary answer.
  await ctx.route(base+'dense-index/vectors.i8',async r=>{
   const res=await r.fetch(),b=await res.body();b[0]^=1;await r.fulfill({response:res,body:b});
  });
  await ask('fr','Quelle est la limite de diffraction ?');
  const original=await p.locator('[data-oculus-answer]').textContent(),before=requests.length;
  await p.locator('[data-oculus-dense]').click();
  await p.waitForFunction(()=>!document.querySelector('[data-oculus-dense]').disabled,{}, {timeout:30000});
  assert.ok((await p.locator('[data-oculus-dense-result]').textContent()).includes('indisponible'));
  assert.equal(await p.locator('[data-oculus-answer]').textContent(),original);
  assert.ok(!requests.slice(before).some(r=>/\/runtime\/|\.onnx(?:$|\?)/.test(r.url)));
  checks.push({check:'tampered vector rejected before model load'});
  assert.ok(requests.every(r=>r.method==='GET'), 'Unexpected POST');
  assert.deepEqual(errors,[]);
  fs.writeFileSync('realis-browser.json',JSON.stringify({schema:'oculus.realis.browser.v1',browser:browser.version(),viewport:[1366,768],checks,requestCount:requests.length,scope:'CI Chromium; real model worker, not a physical Chromebook'},null,2)+'\n');
  console.log('REALIS_BROWSER_PASS',JSON.stringify(checks));
 }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exit(1);});
