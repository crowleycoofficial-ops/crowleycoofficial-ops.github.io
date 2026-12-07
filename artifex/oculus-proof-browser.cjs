// Real generated pages; no external model or external requests.
const {chromium}=require('playwright-core');
const assert=require('node:assert/strict');
const cases=[
 ['ORCID 0009-0004-1848-870X','ambiguous_identity',/refusée|refused/],
 ['validation DeepMind Core / Qwen','external_only',/validation institutionnelle|institutional validation/],
 ['QHF Computational','candidate_match',/18226624, 18274411/],
 ['ISBN DÆMON','exact_match',/9798148526896/],
 ['SYNAPSE-ICU Mana Project LAB Hermann Hesse','ambiguous_identity',/fusionne|merge/],
 ['CONSERVATIO manuscrits Drive privés','no_match',/archives privées|private archives/]
];
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CHROME_PATH,headless:true,args:['--no-sandbox','--disable-dev-shm-usage']});
 let count=0;
 try{
  for(const lang of ['fr','en']){
   const page=await browser.newPage();
   try{
    await page.route('**/*',route=>route.request().url().startsWith('http://127.0.0.1:8774/')?route.continue():route.abort());
    await page.goto('http://127.0.0.1:8774/'+lang+'/');
    const form=page.locator('[data-oculus-form]');
    await form.waitFor({state:'visible',timeout:30000});
    for(const [q,level,re] of cases){
     await form.locator('input').fill(q);
     await form.locator('button[type="submit"],button').first().click();
     await page.waitForFunction(({level,q})=>{const el=document.querySelector('[data-oculus-dialogue]');return el?.dataset.oculusProof===level&&el.querySelector('[data-oculus-answer]')?.getAttribute('aria-busy')==='false'&&el.querySelector('input')?.value===q;},{level,q});
     const text=await page.locator('[data-oculus-answer]').textContent();
     assert.match(text,re);
     assert.equal(await page.locator('[data-oculus-remote]').isVisible(),false);
     assert.equal(await page.locator('[data-oculus-dense]').isVisible(),false);
     if(level==='candidate_match')assert.doesNotMatch(text,/10\.5281/);
     count++;
    }
    await page.goto('http://127.0.0.1:8774/'+lang+'/ai/assistant/');
    const assistant=page.locator('[data-assistant-form]');
    await assistant.locator('button[type="submit"]').waitFor({state:'visible'});
    for(const [q,level,re] of cases){
     await assistant.locator('textarea').fill(q);
     await assistant.locator('button[type="submit"]').click();
     const turn=page.locator('.assistant-turn').first();
     await page.waitForFunction(q=>document.querySelector('.assistant-turn .assistant-question')?.textContent===q,q);
     assert.match(await turn.locator('p').first().textContent(),re);
     count++;
    }
   }finally{await page.close();}
  }
  console.log('OCULUS_PROOF_BROWSER_PASS',count);
 }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exit(1)});
