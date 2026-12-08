// Controlled localhost A/B, same built artifact, only guide JS differs.
// External network blocked deliberately: not a field test or a Lighthouse score.
const {chromium}=require('playwright-core');
const fs=require('node:fs');
const path=require('node:path');
const http=require('node:http');
const assert=require('node:assert/strict');
const root=path.resolve(process.env.PERF_SITE||'site');
const baseline=process.env.PERF_BASE_GUIDE;
const output=process.env.PERF_OUTPUT||'performance-ab.json';
const types={'.html':'text/html; charset=utf-8','.js':'application/javascript','.css':'text/css','.json':'application/json','.svg':'image/svg+xml','.webp':'image/webp','.jpg':'image/jpeg','.png':'image/png','.woff2':'font/woff2'};
const deferred=['/catalogue.json','/data-manifest.json','/consummatio/release.json','/consummatio/manifest.json','/expansio/memory/cards.json','/expansio/memory/manifest.json'];
const median=xs=>{const a=xs.filter(Number.isFinite).sort((a,b)=>a-b);return a.length?a[Math.floor(a.length/2)]:null;};
function server(variant){
 return new Promise(resolve=>{
  const s=http.createServer((req,res)=>{
   try{
    const pathname=decodeURIComponent(new URL(req.url,'http://127.0.0.1').pathname);
    let file=path.resolve(root,'.'+pathname);
    if(!file.startsWith(root+path.sep)&&file!==root){res.writeHead(403).end();return;}
    if(fs.existsSync(file)&&fs.statSync(file).isDirectory())file=path.join(file,'index.html');
    if(variant==='baseline'&&pathname==='/oculus-guide.js')file=baseline;
    if(!file||!fs.existsSync(file)||!fs.statSync(file).isFile()){res.writeHead(404).end();return;}
    const ext=path.extname(pathname.endsWith('/')?'index.html':pathname);
    res.writeHead(200,{'Content-Type':types[ext]||'application/octet-stream','Content-Length':fs.statSync(file).size,'Cache-Control':ext==='.html'?'no-cache':'public, max-age=600'});
    fs.createReadStream(file).pipe(res);
   }catch{res.writeHead(500).end();}
  }).listen(0,'127.0.0.1',()=>resolve({s,url:'http://127.0.0.1:'+s.address().port+'/'}));
 });
}
const profiles=[
 {name:'desktop',viewport:{width:1440,height:900},latency:20,download:10e6/8,upload:5e6/8,cpu:1},
 {name:'mobile-emulated',viewport:{width:390,height:844},latency:100,download:1.6e6/8,upload:750000/8,cpu:4}
];
async function sample(page,base,lang){
 await page.goto(base+lang+'/',{waitUntil:'load',timeout:60000});
 await page.waitForLoadState('networkidle',{timeout:60000});
 await page.waitForTimeout(500);
 return page.evaluate(()=>{
  const n=performance.getEntriesByType('navigation')[0];
  const r=performance.getEntriesByType('resource').filter(e=>new URL(e.name).origin===location.origin);
  const a=window.__lfPerf;
  return {ttfb_ms:n.responseStart-n.startTime,fcp_ms:performance.getEntriesByName('first-contentful-paint')[0]?.startTime??null,lcp_ms:a.lcp,cls:a.cls,domcontentloaded_ms:n.domContentLoadedEventEnd,load_ms:n.loadEventEnd,settled_ms:performance.now(),same_origin_transfer_bytes:n.transferSize+r.reduce((x,e)=>x+e.transferSize,0),same_origin_decoded_bytes:n.decodedBodySize+r.reduce((x,e)=>x+e.decodedBodySize,0),resources:r.map(e=>({path:new URL(e.name).pathname,transfer_bytes:e.transferSize,decoded_bytes:e.decodedBodySize})),deferred_paths:r.map(e=>new URL(e.name).pathname)};
 });
}
(async()=>{
 assert.ok(baseline&&fs.existsSync(baseline),'PERF_BASE_GUIDE must point to the exact reference JS');
 const servers={baseline:await server('baseline'),candidate:await server('candidate')};
 const browser=await chromium.launch({executablePath:process.env.CHROME_PATH,headless:true,args:['--no-sandbox','--disable-dev-shm-usage']});
 const results=[];
 const gallery=[];
 const fontImports=[...fs.readFileSync(path.join(root,'style.css'),'utf8').matchAll(/@import\s+url\(['"]?([^'"\)]+)['"]?\)/g)].map(m=>m[1]);
 try{
  for(const profile of profiles)for(const lang of ['fr','en'])for(let run=1;run<=3;run++)for(const variant of (run%2?['baseline','candidate']:['candidate','baseline'])){
   const ctx=await browser.newContext({viewport:profile.viewport,deviceScaleFactor:1,reducedMotion:'reduce'});
   try{
    await ctx.addInitScript(()=>{
     const p=window.__lfPerf={lcp:null,cls:0};
     try{new PerformanceObserver(list=>{for(const e of list.getEntries())p.lcp=e.startTime;}).observe({type:'largest-contentful-paint',buffered:true});}catch{}
     let start=0,last=0,sum=0;
     try{new PerformanceObserver(list=>{for(const e of list.getEntries()){if(e.hadRecentInput)continue;if(!sum||e.startTime-last>1000||e.startTime-start>5000){start=e.startTime;sum=0;}sum+=e.value;last=e.startTime;p.cls=Math.max(p.cls,sum);}}).observe({type:'layout-shift',buffered:true});}catch{}
    });
    const page=await ctx.newPage(),cdp=await ctx.newCDPSession(page);
    await cdp.send('Network.enable');
    await cdp.send('Network.setBlockedURLs',{urls:['https://*']});
    await cdp.send('Network.emulateNetworkConditions',{offline:false,latency:profile.latency,downloadThroughput:profile.download,uploadThroughput:profile.upload});
    await cdp.send('Emulation.setCPUThrottlingRate',{rate:profile.cpu});
    for(const cache of ['cold','warm']){
     const data=await sample(page,servers[variant].url,lang);
     data.deferred_paths=data.deferred_paths.filter(x=>deferred.includes(x));
     if(variant==='candidate'){
      assert.equal(data.deferred_paths.length,0,'Optional data fetched before opening');
      assert.ok(!data.resources.some(r=>/\/master\/.*\.(glb|gltf)$/.test(r.path)),'3D loaded before activation');
     }
     results.push({profile:profile.name,lang,run,variant,cache,...data});
    }
    if(variant==='candidate'){
     const started=Date.now();
     await page.locator('.home-fr-dialogue-fold > summary').click();
     await page.locator('[data-oculus-form]').waitFor({state:'visible',timeout:60000});
     const loaded=await page.evaluate(()=>performance.getEntriesByType('resource').map(e=>new URL(e.name).pathname));
     assert.ok(loaded.includes('/catalogue.json')&&loaded.includes('/data-manifest.json'),'Catalogue must be verified on opening');
     assert.ok(!loaded.includes('/consummatio/release.json'),'Console must wait for a question');
     results[results.length-1].dialogue_open_to_ready_ms=Date.now()-started;
    }
   }finally{await ctx.close();}
  }
  for(const lang of ['fr','en']){
   const ctx=await browser.newContext({viewport:{width:390,height:844},reducedMotion:'reduce'});
   try{
    const page=await ctx.newPage(),cdp=await ctx.newCDPSession(page);await cdp.send('Network.enable');await cdp.send('Network.setBlockedURLs',{urls:['https://*']});
    await page.goto(servers.candidate.url+lang+'/craft/gallery/whipmaking/',{waitUntil:'load'});
    const images=await page.locator('[data-portfolio-record] img').evaluateAll(ns=>ns.map(n=>({loading:n.getAttribute('loading'),width:Number(n.getAttribute('width')),height:Number(n.getAttribute('height'))})));
    assert.ok(images.length>0&&images[0].loading==='eager'&&images.slice(1).every(i=>i.loading==='lazy')&&images.every(i=>i.width>0&&i.height>0),'Gallery loading/dimension contract');
    gallery.push({lang,images:images.length,eager:images.filter(i=>i.loading==='eager').length,lazy:images.filter(i=>i.loading==='lazy').length,dimensions:images.filter(i=>i.width>0&&i.height>0).length});
   }finally{await ctx.close();}
  }
  const metrics=['ttfb_ms','fcp_ms','lcp_ms','cls','domcontentloaded_ms','load_ms','settled_ms','same_origin_transfer_bytes','same_origin_decoded_bytes'];
  const groups=[];
  for(const p of profiles)for(const lang of ['fr','en'])for(const cache of ['cold','warm'])for(const variant of ['baseline','candidate']){
   const rows=results.filter(r=>r.profile===p.name&&r.lang===lang&&r.cache===cache&&r.variant===variant);
   groups.push({profile:p.name,lang,cache,variant,samples:rows.length,medians:Object.fromEntries(metrics.map(k=>[k,median(rows.map(r=>r[k]))])),initial_optional_requests:rows.map(r=>r.deferred_paths.length)});
  }
  fs.writeFileSync(output,JSON.stringify({scope:'localhost uncompressed HTTP, identical generated pages, baseline guide replacement only; third-party HTTPS blocked; synthetic emulation, not real user metrics. INP not measured.',browser:browser.version(),profiles,fontImports,gallery,groups,results},null,2));
  console.log('PERFORMANCE_AB_PASS',JSON.stringify(groups));
 }finally{await browser.close();for(const x of Object.values(servers))x.s.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
