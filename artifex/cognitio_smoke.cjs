const {chromium}=require('../.cognitio-test/node_modules/playwright-core');
const topics=['identity','cosmos','dreams','art','books','joke'];
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CHROME_PATH,headless:true,args:['--no-sandbox','--disable-dev-shm-usage']});
 const context=await browser.newContext();
 try{
  const requests=[],errors=[],results=[];
  context.on('request',r=>requests.push({url:r.url(),method:r.method()}));
  const page=await context.newPage();
  page.on('pageerror',err=>errors.push(String(err)));
  for(const lang of ['fr','en']){
   const start=requests.length;
   await page.goto('http://127.0.0.1:8767/cognitio/#'+lang);
   await page.reload();
   await page.waitForTimeout(500);
   if(requests.slice(start).some(r=>!r.url.startsWith('http://127.0.0.1:8767/')))throw Error('Network request before opt-in');
   if(!(await page.locator('#generate').isDisabled()))throw Error('Generation enabled before opt-in');
   const started=Date.now();
   await page.locator('#load').click();
   await page.waitForFunction(()=>!document.querySelector('#generate').disabled||/^(Échec|Local model error)/.test(document.querySelector('#status').textContent),{},{timeout:320000});
   if(await page.locator('#generate').isDisabled())throw Error(await page.locator('#status').textContent());
   const loadSeconds=(Date.now()-started)/1000;
   for(const topic of topics){
    await page.locator('#topic').selectOption(topic);
    const before=requests.length;
    await page.locator('#generate').click();
    await page.waitForFunction(()=>document.querySelector('#answer').textContent.length>0||/^(Échec|Local model error)/.test(document.querySelector('#status').textContent),{},{timeout:190000});
    const result=await page.locator('#answer').textContent(),source=await page.locator('#answer').getAttribute('data-source'),metrics=await page.locator('#metrics').textContent();
    if(!result.trim()||!['generated','scripted'].includes(source))throw Error('Invalid response: '+topic);
    if(topic==='cosmos'&&!/\b42\b|quarante[- ]deux|forty[- ]two/i.test(result))throw Error('Missing cosmic reference');
    if(requests.slice(before).some(r=>!r.url.startsWith('http://127.0.0.1:8767/')))throw Error('External network request during inference');
    results.push({lang,topic,source,metrics,result});
   }
   await page.locator('#stop').click();
   if(!(await page.locator('#generate').isDisabled()))throw Error('Worker not stopped');
   console.log('COGNITIO_LOAD',JSON.stringify({lang,loadSeconds}));
  }
  if(requests.some(r=>r.method==='POST'))throw Error('Unexpected POST request');
  if(errors.length)throw Error(errors.join('\n'));
  console.log('COGNITIO_PASS',JSON.stringify({cases:results.length,generated:results.filter(x=>x.source==='generated').length,scripted:results.filter(x=>x.source==='scripted').length,results,errors,requests:requests.length}));
 }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exit(1)});
