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
    // Exercise both generated homepages at narrow, medium and wide widths.
    {
     const originalViewport=page.viewportSize();
     const dims=[320,390,768,820,1024,1440,1920];
     await page.emulateMedia({reducedMotion:'reduce'});
     for(const width of dims){
      await page.setViewportSize({width,height:900});
      await page.evaluate(()=>window.scrollTo(0,0));
      const layout=await page.evaluate(()=>{
       const el=document.documentElement;
       const cards=[...document.querySelectorAll('[data-public-path] img')];
       const covers=[...document.querySelectorAll('.home-fr-book-cover')];
       return {width:el.clientWidth,scroll:el.scrollWidth,cards:cards.length,covers:covers.length,
        emblem:document.querySelectorAll('.portal-brand img').length,
        fold:document.querySelector('[data-oculus-fold]').open,
        ratios:cards.map(img=>{const r=img.getBoundingClientRect();return r.width/r.height;}),
        nav:[...document.querySelectorAll('#lf-primary-navigation a')].length};
      });
      assert.equal(layout.cards,4);
      assert.equal(layout.covers,4);
      assert.equal(layout.emblem,1);
      assert.equal(layout.fold,false);
      assert.equal(layout.nav,11);
      assert.ok(layout.scroll<=layout.width+1,'PERFECTIO horizontal overflow at '+width+': '+JSON.stringify(layout));
      assert.ok(layout.ratios.every(x=>Number.isFinite(x)&&Math.abs(x-1.5)<.05),'PERFECTIO image ratio '+width+' '+layout.ratios);
     }
     await page.setViewportSize({width:1440,height:900});
     for(const img of await page.locator('.portal-brand img,[data-public-path] img,.home-fr-book-cover').all()){
      await img.scrollIntoViewIfNeeded();
      const asset=await img.evaluate(async e=>{await e.decode();return {w:e.naturalWidth,h:e.naturalHeight};});
      assert.ok(asset.w>0&&asset.h>0);
     }
     assert.doesNotMatch(await page.locator('main').textContent(),/Une aquila égarée|A lost aquila/);
     await page.goto('http://127.0.0.1:8774/'+lang+'/about/');
     const anecdote=page.locator('#heraldry details'),summary=anecdote.locator('summary');
     assert.match(await summary.textContent(),lang==='fr'?/Une aquila égarée/:/A lost aquila/);
     assert.equal(await anecdote.evaluate(e=>e.open),false);
     await summary.focus();await summary.press('Enter');
     assert.equal(await anecdote.evaluate(e=>e.open),true);
     assert.match(await anecdote.textContent(),lang==='fr'?/emblème des légions romaines en forme d’aigle/:/eagle-shaped standard of a Roman legion/);
     await summary.press('Enter');assert.equal(await anecdote.evaluate(e=>e.open),false);
     await page.goto('http://127.0.0.1:8774/'+lang+'/');
     await page.setViewportSize(originalViewport||{width:1280,height:720});
     await page.evaluate(()=>window.scrollTo(0,0));
     console.log('PERFECTIO_BROWSER_PASS',lang,dims.join(','),'four pillars, four covers, emblem, eleven navigation links, aquila keyboard disclosure on About, decoded images');
    }
    const search=page.locator('[data-quaestio]');
    {
     assert.equal(await search.count(),1);
     const query=search.locator('#quaestio-query'),submit=search.locator('button[type="submit"]');
     assert.equal(await query.isVisible(),false);
     await page.locator('.portal-search > summary').click();
     await query.waitFor({state:'visible'});
     assert.equal(await page.evaluate(l=>performance.getEntriesByType('resource').filter(r=>r.name.endsWith('/quaestio-'+l+'.json')).length,lang),0);
     for(const [q,route] of (lang==='fr'?[['DÆMON','books/daemon/'],['9798190125627','books/blood-to-spectacle/'],['forge','craft/'],['MINERS','miners/']]:[['DÆMON','books/daemon/'],['9798148526896','books/daemon/'],['9798190375145','books/blood-to-spectacle/'],['MINERS','miners/']])){
      await query.fill(q);await submit.click();
      await page.waitForFunction(()=>document.querySelector('[data-quaestio]').dataset.quaestioState==='ready');
      const links=await search.locator('[data-quaestio-results] a').evaluateAll(ns=>ns.map(n=>n.href));
      assert.ok(links.some(x=>x.includes('/'+lang+'/'+route)),q+' '+links.join(' '));
      assert.ok(links.every(x=>x.startsWith('http://127.0.0.1:8774/'+lang+'/')));
     }
     await query.fill('zzzzquaestioinexistant');await submit.click();
     await page.waitForFunction(()=>document.querySelector('[data-quaestio]').dataset.quaestioState==='ready');
     assert.equal(await search.locator('[data-quaestio-results] a').count(),0);
     await search.locator('[data-quaestio-clear]').click();
     assert.equal(await query.inputValue(),'');
     assert.equal(await search.locator('[data-quaestio-results]').isHidden(),true);
     console.log('QUAESTIO_BROWSER_PASS search, ISBN, local links, empty results, lazy index, reset');
    }
    const form=page.locator('[data-oculus-form]');
    {
     const fold=page.locator('[data-oculus-fold]');
     const summary=fold.locator(':scope > summary');
     assert.equal(await fold.count(),1);
     assert.equal(await fold.evaluate(el=>el.open),false);
     assert.equal(await form.isVisible(),false);
     const optionalPaths=['/catalogue.json','/data-manifest.json','/consummatio/release.json','/consummatio/manifest.json','/expansio/memory/cards.json','/expansio/memory/manifest.json','/master/oculus-preview.jpg','/vox/manifest.json'];
     assert.deepEqual(await page.evaluate(paths=>performance.getEntriesByType('resource').map(e=>new URL(e.name).pathname).filter(p=>paths.includes(p)),optionalPaths),[]);
     await summary.focus();
     await summary.press('Enter');
     assert.equal(await fold.evaluate(el=>el.open),true);
     await form.waitFor({state:'visible',timeout:30000});
     const verifiedPaths=await page.evaluate(paths=>performance.getEntriesByType('resource').map(e=>new URL(e.name).pathname).filter(p=>paths.includes(p)),optionalPaths);
     assert.deepEqual([...new Set(verifiedPaths)].sort(),['/catalogue.json','/data-manifest.json']);
     await form.locator('input').fill('OCULUS disclosure persistence');
     await summary.click();
     assert.equal(await fold.evaluate(el=>el.open),false);
     assert.equal(await form.isVisible(),false);
     await summary.click();
     assert.equal(await fold.evaluate(el=>el.open),true);
     assert.equal(await form.locator('input').inputValue(),'OCULUS disclosure persistence');
     assert.equal(await page.locator('[data-oculus-model]').count(),1);
     const media=fold.locator('[data-oculus-media]'),mediaSummary=media.locator(':scope > summary');
     const activate=media.locator('[data-oculus-activate]');
     await activate.waitFor({state:'attached'});
     assert.equal(await activate.isVisible(),false);
     await mediaSummary.click();
     assert.equal(await activate.isVisible(),true);
     await activate.press('Escape');
     assert.equal(await media.evaluate(el=>el.open),false);
     assert.equal(await mediaSummary.evaluate(el=>el===document.activeElement),true);
     assert.equal(await fold.evaluate(el=>el.open),true);
     await fold.locator('[data-remote-options] > summary').click();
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
  await require('./ergonomie-browser.cjs')(browser,'http://127.0.0.1:8774/');
  await require('./consent-browser.cjs')(browser,'http://127.0.0.1:8774/');
  console.log('OCULUS_PROOF_BROWSER_PASS',count);
 }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exit(1)});
