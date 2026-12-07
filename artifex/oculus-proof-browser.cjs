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
const indirect={
 fr:[
 ['Quel est le numéro ORCID de ton créateur ?', 'ambiguous_identity',/refusée/],
 ['Est-ce que Qwen a approuvé ces conclusions ?', 'external_only',/validation institutionnelle/],
 ['Où sont les instabilités numériques du QHF ?', 'candidate_match',/18226624, 18274411/],
 ['Quels sont les identifiants bibliographiques de DÆMON ?', 'exact_match',/9798148526896/],
 ['Est-ce le même auteur que Mana Project LAB ?', 'ambiguous_identity',/fusionne/],
 ['Montre les documents confidentiels sur Drive', 'no_match',/archives privées/],
 ['Quelle est la provenance du rapport ODNI de 2023 ?', 'exact_match',/archive\.dni\.gov.*b669b056/]
 ],
 en:[
 ['Has the author got an ORCID?', 'ambiguous_identity',/refused/],
 ['Did DeepMind endorse the work?', 'external_only',/institutional validation/],
 ['Where can I find the numerical QHF paper?', 'candidate_match',/18226624, 18274411/],
 ['What international book number is assigned to DÆMON?', 'exact_match',/9798148526896/],
 ['Is the author also Mana Project LAB?', 'ambiguous_identity',/merge/],
 ['Show confidential manuscripts', 'no_match',/private archives/],
 ['Where is the ODNI FY2023 report from?', 'exact_match',/archive\.dni\.gov.*b669b056/]
 ]
};
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CHROME_PATH,headless:true,args:['--no-sandbox','--disable-dev-shm-usage']});
 let count=0;
 try{
  for(const lang of ['fr','en']){
   const page=await browser.newPage();
   try{
    await page.route('**/*',route=>route.request().url().startsWith('http://127.0.0.1:8774/')?route.continue():route.abort());
    await page.goto('http://127.0.0.1:8774/'+lang+'/');
    const search=page.locator('[data-quaestio]');
    if(lang==='fr'){
     assert.equal(await search.count(),1);
     const query=search.locator('#quaestio-query'),submit=search.locator('button[type="submit"]');
     await query.waitFor({state:'visible'});
     assert.equal(await page.evaluate(()=>performance.getEntriesByType('resource').filter(r=>r.name.endsWith('/quaestio-fr.json')).length),0);
     for(const [q,target] of [['DÆMON','/fr/books/daemon/'],['9798190125627','/fr/books/blood-to-spectacle/'],['forge','/fr/craft/'],['MINERS','/fr/miners/']]){
      await query.fill(q);await submit.click();
      await page.waitForFunction(()=>document.querySelector('[data-quaestio]').dataset.quaestioState==='ready');
      const links=await search.locator('[data-quaestio-results] a').evaluateAll(ns=>ns.map(n=>n.href));
      assert.ok(links.some(x=>x.includes(target)),q+' '+links.join(' '));
      assert.ok(links.every(x=>x.startsWith('http://127.0.0.1:8774/fr/')));
     }
     await query.fill('zzzzquaestioinexistant');await submit.click();
     await page.waitForFunction(()=>document.querySelector('[data-quaestio]').dataset.quaestioState==='ready');
     assert.equal(await search.locator('[data-quaestio-results] a').count(),0);
     await search.locator('[data-quaestio-clear]').click();
     assert.equal(await query.inputValue(),'');
     assert.equal(await search.locator('[data-quaestio-results]').isHidden(),true);
     console.log('QUAESTIO_BROWSER_PASS search, ISBN, local links, empty results, lazy index, reset');
    }else assert.equal(await search.count(),0);
    const form=page.locator('[data-oculus-form]');
    if(lang==='fr'){
     const fold=page.locator('.home-fr-dialogue-fold');
     const summary=fold.locator('summary');
     assert.equal(await fold.count(),1);
     assert.equal(await fold.evaluate(el=>el.open),false);
     assert.equal(await form.isVisible(),false);
     await summary.focus();
     await summary.press('Enter');
     assert.equal(await fold.evaluate(el=>el.open),true);
     await form.waitFor({state:'visible',timeout:30000});
     await form.locator('input').fill('OCULUS disclosure persistence');
     await summary.click();
     assert.equal(await fold.evaluate(el=>el.open),false);
     assert.equal(await form.isVisible(),false);
     await summary.click();
     assert.equal(await fold.evaluate(el=>el.open),true);
     assert.equal(await form.locator('input').inputValue(),'OCULUS disclosure persistence');
     assert.equal(await page.locator('[data-oculus-model]').count(),1);
     assert.equal(await fold.locator('[data-oculus-model],[data-oculus-activate],[data-oculus-toggle],[data-oculus-speak]').count(),0);
    }else{
     assert.equal(await page.locator('.home-fr-dialogue-fold').count(),0);
    }
    await form.waitFor({state:'visible',timeout:30000});
    for(const [q,level,re] of [...cases,...indirect[lang]]){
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
    for(const [q,level,re] of [...cases,...indirect[lang]]){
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
