// Synthetic gateway and Turnstile fixtures; no question is sent to a real provider.
const assert=require('node:assert/strict');
module.exports=async function consent(browser,base){
 const worker='https://lux-ferox-oculus-core.crowleycoofficial.workers.dev';
 const health={service:'oculus-nexus',version:'0.7.0',contract:1,remoteConfigured:true,gatewayReady:true,availability:'configuration-only',modes:['documentary','general'],features:['ask-v1','history-v1'],candidates:[{id:'groq-gpt-oss',model:'openai/gpt-oss-120b',state:'configured-unverified'}]};
 const response={mode:'general',status:'model-generated',displayAsVerified:false,candidate:'groq-gpt-oss',answer:'Synthetic fixture.',truncated:false};
 for(const lang of ['fr','en']){
  const ctx=await browser.newContext({viewport:{width:1280,height:900},reducedMotion:'reduce'}),calls=[],posts=[];
  await ctx.route('**/*',async r=>{
   const req=r.request(),url=req.url();
   if(url.startsWith(base))return r.continue();
   if(url.startsWith(worker+'/')){
    calls.push({url,method:req.method()});
    const headers={'access-control-allow-origin':'*','access-control-allow-methods':'GET,POST,OPTIONS','access-control-allow-headers':'content-type'};
    if(req.method()==='OPTIONS')return r.fulfill({status:204,headers});
    if(url.endsWith('/health'))return r.fulfill({status:200,headers,json:health});
    assert.equal(req.method(),'POST');
    posts.push({path:new URL(url).pathname,body:req.postDataJSON()});
    return r.fulfill({status:200,headers,json:response});
   }
   if(url.startsWith('https://challenges.cloudflare.com/turnstile/v0/api.js?')){
    calls.push({url,method:req.method()});
    return r.fulfill({status:200,contentType:'application/javascript',body:"window.turnstile={render:(host,opts)=>{queueMicrotask(()=>opts.callback('test-fixture'));return 'mock';},remove:()=>{}};window.oculusTurnstileOnload();"});
   }
   return r.abort();
  });
  try{
   const page=await ctx.newPage();
   await page.goto(base+lang+'/');
   await page.locator('.home-fr-dialogue-fold > summary').click();
   await page.locator('[data-oculus-form]').waitFor({state:'visible',timeout:30000});
   assert.equal(await page.locator('[data-local-disclosure]').isVisible(),true);
   const input=page.locator('#oculus-question'),memory=page.locator('[data-remote-memory]'),preview=page.locator('[data-remote-history-preview]'),clear=page.locator('[data-remote-memory-clear]');
   const qs=lang==='fr'?['Qu’est-ce qu’un triangle ?','Qu’est-ce qu’un carré ?','Qu’est-ce qu’un cercle ?','Qu’est-ce qu’un rectangle ?','Qu’est-ce qu’un losange ?']:['What is a triangle?','What is a square?','What is a circle?','What is a rectangle?','What is a rhombus?'];
   await input.fill(qs[0]);
   assert.equal(await memory.isVisible(),false);
   assert.equal(calls.length,0);
   await page.locator('[data-remote-options] > summary').click();
   assert.equal(await memory.isChecked(),false);
   assert.equal(await page.locator('#oculus-remote-disclosure').isVisible(),true);
   assert.equal(calls.length,0);
   assert.equal(await page.locator('#oculus-memory-disclosure').isVisible(),true);
   assert.equal(await clear.isVisible(),false);
   // Typing, local search and selecting memory must not contact the gateway.
   await page.locator('[data-oculus-form] button').click();
   await page.waitForFunction(()=>document.querySelector('[data-oculus-answer]').getAttribute('aria-busy')==='false');
   assert.equal(calls.length,0);
   async function send(selector,question){
    const before=posts.length;
    await page.locator(selector).click();
    await page.waitForFunction(()=>document.querySelector('[data-remote-status]').textContent.match(/Réponse disponible|Answer available/));
    assert.equal(posts.length,before+1);
    assert.match(await page.locator('[data-remote-result] p').first().textContent(),/générée par IA|AI-generated/);
    const sent=posts.at(-1);assert.equal(sent.body.question,question);assert.equal(sent.body.consent,true);
    return sent;
   }
   assert.equal(Object.hasOwn((await send('[data-remote-auto]',qs[0])).body,'history'),false);
   await input.fill(qs[1]);await memory.check();assert.equal(posts.length,1);
   assert.equal(Object.hasOwn((await send('[data-remote-auto]',qs[1])).body,'history'),false);
   await input.fill(qs[2]);assert.equal(await preview.isVisible(),true);
   const withMemory=await send('[data-remote-auto]',qs[2]);assert.equal(withMemory.body.history.length,1);assert.equal(withMemory.body.history[0].question,qs[1]);
   await input.fill(qs[3]);const general=await send('[data-remote-general]',qs[3]);assert.equal(general.path,'/v1/general');assert.equal(Object.hasOwn(general.body,'history'),false);
   await clear.click();assert.equal(await memory.isChecked(),false);assert.equal(await preview.isVisible(),false);
   await input.fill(qs[4]);assert.equal(Object.hasOwn((await send('[data-remote-auto]',qs[4])).body,'history'),false);
   console.log('CONSENT_BROWSER_PASS',lang,'no pre-consent traffic; default no history; explicit preview and clearing; general excludes history');
  }finally{await ctx.close();}
 }
};
