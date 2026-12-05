const {chromium}=require('../.cognitio-test/node_modules/playwright-core');
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CHROME_PATH,headless:true,args:['--no-sandbox','--disable-dev-shm-usage']});
 try{
  const page=await browser.newPage();
  let requests=[],errors=[];
  page.on('request',r=>requests.push({url:r.url(),method:r.method()}));
  page.on('pageerror',err=>errors.push(String(err)));
  await page.goto('http://127.0.0.1:8767/cognitio/');
  await page.waitForTimeout(500);
  if(requests.some(r=>r.url.includes('huggingface.co')))throw Error('Weights requested before opt-in');
  await page.locator('#load').click();
  await page.waitForFunction(()=>!document.querySelector('#generate').disabled||document.querySelector('#status').textContent.startsWith('Échec'),{},{timeout:320000});
  if(await page.locator('#generate').isDisabled())throw Error(await page.locator('#status').textContent());
  await page.locator('#topic').selectOption('cosmos');
  await page.locator('#generate').click();
  await page.waitForFunction(()=>document.querySelector('#answer').textContent.length>0||document.querySelector('#status').textContent.startsWith('Échec'),{},{timeout:190000});
  const result=await page.locator('#answer').textContent();
  if(!result.trim())throw Error(await page.locator('#status').textContent());
  if(requests.some(r=>r.method==='POST'))throw Error('Unexpected POST request');
  await page.locator('#stop').click();
  if(!(await page.locator('#generate').isDisabled()))throw Error('Worker not stopped');
  console.log('COGNITIO_PASS',JSON.stringify({result,errors,requests:requests.length}));
 }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exit(1)});
