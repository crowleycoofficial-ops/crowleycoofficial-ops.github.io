// Real Chromium DOM and fetch; all remote services intercepted, no live inference.
const {chromium}=require('playwright-core');
const assert=require('node:assert/strict');
const path=require('node:path');
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CHROME_PATH,headless:true,args:['--no-sandbox','--disable-dev-shm-usage']});
 try{
  const page=await browser.newPage();
  const origin='https://crowleycoofficial-ops.github.io',worker='https://lux-ferox-oculus-core.crowleycoofficial.workers.dev',id='lf-not-013-3';
  const markup='<main><section data-oculus-remote hidden><span data-remote-question></span><button data-remote-general>General</button><button data-remote-run>Ask</button><div data-remote-challenge></div><p data-remote-status></p><details data-remote-debug hidden><summary>Diagnostic</summary><code></code></details><div data-remote-result></div><button data-remote-read hidden>Read</button><p data-remote-voice-status></p></section></main>';
  let scenario='success',posts=0,healths=0,scripts=0;
  const question='Pourquoi six décimales ne garantissent-elles pas une mesure fiable ?';
  const health={service:'oculus-nexus',version:'0.7.0',modes:['documentary','general'],remoteConfigured:true,gatewayReady:true,availability:'configuration-only',candidates:[{id:'groq-gpt-oss',model:'openai/gpt-oss-120b',state:'configured-unverified'}]};
  const draft={mode:'draft',status:'unverified-draft',displayAsVerified:false,candidate:'groq-gpt-oss',claims:[{text:'Réception vérifiée en navigateur (fixture).',citations:[id]}],sources:[{id,title:'Traçabilité des résultats',url:origin+'/fr/notes/metrologie-incertitudes/#part-3',status:'editorial-synthesis',version:'1.0',limits:'Fixture de test, aucune inférence réelle.'}],audit:{semanticVerification:false}};
  await page.route('**/*',async route=>{
   const req=route.request(),url=req.url(),method=req.method();
   if(url===origin+'/fr/')return route.fulfill({contentType:'text/html',body:markup});
   if(url==='https://challenges.cloudflare.com/turnstile/v0/api.js?render=explicit&onload=oculusTurnstileOnload'){
    scripts++;
    return route.fulfill({contentType:'application/javascript',body:`window.turnstile={
      ready:()=>{throw Object.assign(Error('Remove async/defer before using turnstile.ready()'),{code:3857})},
      render:(host,opts)=>{window.mockOptions=opts;queueMicrotask(()=>window.mockChallengeError?opts['error-callback']('110200'):opts.callback('fixture'));return 'mock';},
      remove:()=>{}
     };setTimeout(()=>window.oculusTurnstileOnload(),0);`});
   }
   const headers={'Access-Control-Allow-Origin':origin,'Access-Control-Allow-Methods':'GET, POST, OPTIONS','Access-Control-Allow-Headers':'Content-Type'};
   if(url===worker+'/health'){healths++;return route.fulfill({json:health,headers});}
   if([worker+'/v1/draft',worker+'/v1/general'].includes(url)&&method==='OPTIONS')return route.fulfill({status:204,headers});
   if(url===worker+'/v1/general'&&method==='POST'){
    posts++;assert.deepEqual(req.postDataJSON(),{question,lang:'fr',consent:true,candidate:'groq-gpt-oss',turnstile:'fixture'});
    if(scenario==='general-fail')return route.fulfill({status:503,headers,json:{mode:'local',reason:'unavailable',diagnostic:'server-quota'}});
    return route.fulfill({headers,json:{mode:'general',status:'model-generated',displayAsVerified:false,candidate:'groq-gpt-oss',answer:'Réponse générale sans corpus. <b>Texte</b>',truncated:false}});
   }
   if(url===worker+'/v1/draft'&&method==='POST'){
    posts++;assert.deepEqual(req.postDataJSON(),{question,lang:'fr',consent:true,candidate:'groq-gpt-oss',turnstile:'fixture'});
    if(scenario==='challenge')return route.fulfill({status:403,headers,json:{mode:'local',reason:'challenge'}});
    if(scenario==='invalid')return route.fulfill({headers,json:{...draft,claims:[{text:'rejected',citations:['fake']}] }});
    return route.fulfill({headers,json:draft});
   }
   return route.abort();
  });
  await page.goto(origin+'/fr/');
  await page.addScriptTag({path:path.resolve('oculus-remote.js')});
  await page.evaluate(()=>{window.bridge=window.OculusRemote.mount(document.querySelector('main'),'fr');});
  const run=async()=>{await page.evaluate(q=>{window.bridge.reset();window.bridge.offer(q);},question);await page.locator('[data-remote-run]').click();};
  await page.evaluate(q=>window.bridge.offer(q),question);
  assert.equal(healths,0);assert.equal(posts,0);assert.equal(scripts,0);
  await page.locator('[data-remote-run]').click();
  await page.locator('[data-remote-result] ol li').waitFor();
  assert.match(await page.locator('[data-remote-result]').textContent(),/Réception vérifiée en navigateur/);
  assert.equal(await page.locator('[data-remote-result] a').getAttribute('href'),draft.sources[0].url);
  scenario='challenge';await run();
  await page.waitForFunction(()=>document.querySelector('[data-remote-debug]').textContent.includes('HTTP 403'));
  assert.match(await page.locator('[data-remote-debug]').textContent(),/draft \/ challenge \/ HTTP 403/);
  assert.equal(await page.locator('[data-remote-result] ol').count(),0);
  scenario='invalid';await run();
  await page.waitForFunction(()=>document.querySelector('[data-remote-debug]').textContent.includes('draft-rejected'));
  assert.equal(await page.locator('[data-remote-result] ol').count(),0);
  assert.equal(posts,3);assert.equal(healths,3);
  assert.equal(await page.evaluate(()=>window.mockOptions.appearance),'interaction-only');
  await page.evaluate(()=>{window.mockChallengeError=true;});
  await run();
  await page.waitForFunction(()=>document.querySelector('[data-remote-debug]').textContent.includes('110200'));
  assert.match(await page.locator('[data-remote-debug]').textContent(),/challenge \/ turnstile-error \/ 110200/);
  assert.equal(posts,3);assert.equal(healths,4);assert.equal(scripts,1);
  await page.evaluate(()=>{window.mockChallengeError=false;});
  await page.locator('[data-remote-general]').click();
  await page.locator('.oculus-general-answer').waitFor();
  assert.equal(await page.locator('.oculus-general-answer').textContent(),'Réponse générale sans corpus. <b>Texte</b>');
  assert.equal(await page.locator('.oculus-general-answer b').count(),0);
  assert.equal(posts,4);assert.equal(healths,5);assert.equal(scripts,1);
  scenario='general-fail';await page.evaluate(q=>{window.bridge.reset();window.bridge.offer(q);},question);
  await page.locator('[data-remote-general]').click();await page.waitForFunction(()=>document.querySelector('[data-remote-debug]').textContent.includes('server-quota'));
  assert.match(await page.locator('[data-remote-debug]').textContent(),/general \/ unavailable \/ HTTP 503 \/ server-quota/);
  assert.equal(posts,5);assert.equal(healths,6);
  await page.evaluate(()=>{const box=document.createElement('div');box.id='markdown-fixture';document.body.append(box);window.OculusRemote.renderMarkdown(box,'## Titre\n\n**Gras** et `code`\n- Un\n- Deux\n\n<img src=x onerror=alert(1)> [click](javascript:alert(1))');});
  assert.equal(await page.locator('#markdown-fixture h4').textContent(),'Titre');
  assert.equal(await page.locator('#markdown-fixture strong').textContent(),'Gras');
  assert.equal(await page.locator('#markdown-fixture li').count(),2);
  assert.equal(await page.locator('#markdown-fixture img,#markdown-fixture a,#markdown-fixture script').count(),0);
  assert.match(await page.locator('#markdown-fixture').textContent(),/javascript:alert/);
  await page.evaluate(text=>{const box=document.createElement('div');box.id='markdown-table-fixture';box.className='oculus-general-answer';document.body.append(box);window.OculusRemote.renderMarkdown(box,text);},"| Aspect | IA extractive | IA générative |\n\\| --- | :---: | ---: |\n\\| **Objet** | Extraire<br>Classer | Générer \\| reformuler |\n| Limite | <b>Texte</b> | Sans HTML |\n\nAprès le tableau.\n\n```\n| A | B |\n| --- | --- |\n```");
  assert.equal(await page.locator('#markdown-table-fixture table').count(),1);
  assert.equal(await page.locator('#markdown-table-fixture th[scope="col"]').count(),3);
  assert.equal(await page.locator('#markdown-table-fixture tbody tr').count(),2);
  assert.equal(await page.locator('#markdown-table-fixture td strong').textContent(),'Objet');
  assert.equal(await page.locator('#markdown-table-fixture td br').count(),1);
  assert.equal(await page.locator('#markdown-table-fixture tbody tr').first().locator('td').last().textContent(),'Générer | reformuler');
  assert.equal(await page.locator('#markdown-table-fixture td b').count(),0);
  assert.equal(await page.locator('#markdown-table-fixture tbody tr').last().locator('td').nth(1).textContent(),'<b>Texte</b>');
  assert.equal(await page.locator('#markdown-table-fixture p').textContent(),'Après le tableau.');
  assert.match(await page.locator('#markdown-table-fixture pre').textContent(),/\| A \| B \|/);
  console.log('OCULUS_REMOTE_BROWSER_PASS '+JSON.stringify({rendered:2,general:true,rejected:4,posts,asyncScriptLoads:scripts,ready3857Regression:true,liveProviderCalls:0}));
 }finally{await browser.close();}
})().catch(e=>{console.error(e.message);process.exitCode=1;});
