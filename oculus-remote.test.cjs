const {test}=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const R=require('./oculus-remote.js');
const q='LF-NOT-013';
const path='notes/metrologie-incertitudes/#part-2', id='lf-not-013-2';
const health={service:'oculus-nexus',version:'0.6.0',remoteConfigured:true,gatewayReady:true,availability:'configuration-only',candidates:[{id:'groq-gpt-oss',model:'openai/gpt-oss-120b',state:'configured-unverified'}]};
const source={id,title:'Example',url:'https://crowleycoofficial-ops.github.io/fr/'+path,status:'editorial-synthesis',limits:'Synthetic example',version:'1.0'};
const draft={mode:'draft',status:'unverified-draft',displayAsVerified:false,candidate:'groq-gpt-oss',audit:{semanticVerification:false},claims:[{text:'Exemple.',citations:[id]}],sources:[source]};
test('neural offer depends on a valid raw question, not local results',()=>{
 assert.equal(R.eligible(q),true);
 assert.equal(R.eligible(q,{capability:'documentary',documents:[]}),true);
 assert.equal(R.eligible(q,{capability:'unknown'}),true);
 assert.equal(R.eligible(''),false);assert.equal(R.eligible(' '.repeat(5)),false);assert.equal(R.eligible('x'.repeat(1200)),true);assert.equal(R.eligible('x'.repeat(1201)),false);
});
test('health must report exact staged configuration and gateway readiness',()=>{assert.equal(R.healthOK(health),true);assert.equal(R.healthOK({...health,gatewayReady:false}),false);assert.equal(R.healthOK({...health,version:'0.5.0'}),false);});
test('remote draft must remain unverified and use pinned source URLs',()=>{assert.equal(R.draftOK(draft,'fr'),true);assert.equal(R.draftOK({...draft,displayAsVerified:true},'fr'),false);assert.equal(R.draftOK({...draft,sources:[{...source,url:'javascript:alert(1)'}]},'fr'),false);assert.equal(R.draftOK({...draft,claims:[{text:'x',citations:['fake']}]},'fr'),false);});
test('one opt-in query only, no history or third-party evidence text',async()=>{const calls=[];const d=await R.requestDraft(q,'fr',{signal:new AbortController().signal,challenge:async()=>{calls.push('challenge');return 'fixture';},fetcher:async(url,options)=>{calls.push(url);assert.equal(options.credentials,'omit');if(url.endsWith('/health'))return Response.json(health);assert.deepEqual(JSON.parse(options.body),{question:q,lang:'fr',consent:true,candidate:'groq-gpt-oss',turnstile:'fixture'});return Response.json(draft);}});assert.equal(d.mode,'draft');assert.deepEqual(calls,[R.WORKER+'/health','challenge',R.WORKER+'/v1/draft']);});
test('inactive health never loads challenge or posts query',async()=>{let calls=0;const d=await R.requestDraft(q,'fr',{signal:new AbortController().signal,challenge:()=>{throw Error('no challenge');},fetcher:async()=>{calls++;return Response.json({...health,remoteConfigured:false});}});assert.equal(d.mode,'local');assert.equal(calls,1);});
test('failed challenge never posts query',async()=>{let calls=0;const d=await R.requestDraft(q,'fr',{signal:new AbortController().signal,challenge:()=>{throw Error('fail');},fetcher:async()=>{calls++;return Response.json(health);}});assert.equal(d.mode,'local');assert.equal(calls,1);});
test('built bilingual page includes local bridge, no automatic external script',()=>{for(const l of ['fr','en']){const html=fs.readFileSync('site/'+l+'/index.html','utf8');assert.match(html,/data-oculus-remote="" hidden/);assert.match(html,/oculus-remote\.js\?v=/);assert.doesNotMatch(html,/<script[^>]+challenges\.cloudflare\.com/);assert.match(html,/data-remote-run/);}assert.equal(fs.readFileSync('site/oculus-remote.js','utf8'),fs.readFileSync('oculus-remote.js','utf8'));});

test('visitor regression: Whitworth and metrology notes do not block approved neural synthesis',()=>{
 const question='Explique les incertitudes en métrologie.';
 const mixed={capability:'documentary',documents:[
  {id:'outside',path:'craft/precision-machining/#history-precision-machining-3'},
  {id:'lf-not-013-2',path:'notes/metrologie-incertitudes/#part-2'},
  {id:'lf-not-013-3',path:'notes/metrologie-incertitudes/#part-3'}
 ]};
 assert.equal(R.eligible(question,mixed),true);
 assert.equal(R.eligible(question,{...mixed,documents:mixed.documents.slice(0,1)}),true);
});
test('real built corpus: metrology query provides at least one approved neural source',async()=>{
 const E=require('./assistant-engine.js'),G=require('./oculus-guide.js'),O=require('./oculus-cognition.js');
 const corpus=JSON.parse(fs.readFileSync('site/assistant-corpus.json','utf8'));
 const catalogue=JSON.parse(fs.readFileSync('site/catalogue.json','utf8'));
 const q='Explique les incertitudes en métrologie.',lang='fr',index=E.createIndex(corpus,lang),records=G.catalogue(catalogue,lang);
 const plan=O.analyze(O.create(),q,lang);
 const result=await O.dispatch({q:plan.q,lang,plan,console:()=>null,answer:x=>G.answer(records,x,lang),loadIndex:()=>index,retrieve:(i,x)=>G.retrieve(i,x,lang,E)});
 assert.equal(plan.q,q);
 assert.equal(result.capability,'documentary');
 assert.ok(result.documents.some(x=>x.path==='notes/metrologie-incertitudes/#part-2'));
 assert.equal(R.eligible(q,result),true);
});
test('mixed source question sends only raw query; never client source excerpts',async()=>{
 const question='Explique les incertitudes en métrologie.';
 const res=await R.requestDraft(question,'fr',{signal:new AbortController().signal,challenge:async()=> 'fixture',fetcher:async(url,options)=>{
  if(url.endsWith('/health'))return Response.json(health);
  assert.deepEqual(JSON.parse(options.body),{question,lang:'fr',consent:true,candidate:'groq-gpt-oss',turnstile:'fixture'});
  return Response.json(draft);
 }});
 assert.equal(res.mode,'draft');
});

test('visitor regression: long metrology question can reach neural mode despite irrelevant Substack hits',async()=>{
 const question="Pourquoi une mesure comportant six décimales peut-elle être moins fiable qu'une mesure comportant deux décimales ? Relie précision, étalonnage et incertitude.";
 const local={capability:'documentary',documents:[
 {id:'substack-8c1dc5824a834a30f4ee',path:'notes/substack/substack-8c1dc5824a834a30f4ee/'},
 {id:'substack-14aa7772b7ae3d231d74',path:'notes/substack/substack-14aa7772b7ae3d231d74/'},
 {id:'substack-5bd0133abf738274aa68',path:'notes/substack/substack-5bd0133abf738274aa68/'}
 ]};
 assert.equal(R.eligible(question,local),true);assert.equal(R.eligible(question),true);
 let calls=0;
 const response=await R.requestDraft(question,'fr',{signal:new AbortController().signal,challenge:async()=> 'fixture',fetcher:async(url,options)=>{
  calls++;if(url.endsWith('/health'))return Response.json(health);
  assert.deepEqual(JSON.parse(options.body),{question,lang:'fr',consent:true,candidate:'groq-gpt-oss',turnstile:'fixture'});
  return Response.json(draft);
 }});
 assert.equal(response.mode,'draft');assert.equal(calls,2);
});
test('known server abstention and quota codes survive bridge, arbitrary text does not',async()=>{
 for(const reason of ['insufficient-evidence','quota','<script>arbitrary</script>']){
  const d=await R.requestDraft(q,'fr',{signal:new AbortController().signal,challenge:async()=> 'fixture',fetcher:async(url)=>Response.json(url.endsWith('/health')?health:{mode:'local',reason})});
  assert.equal(d.reason,reason.startsWith('<')?'unavailable':reason);
 }
});
test('remote options start closed after the local answer and local submission never determines eligibility',()=>{
 for(const lang of ['fr','en']){
  const html=fs.readFileSync('site/'+lang+'/index.html','utf8');
  const localAnswer=html.indexOf('data-oculus-answer=""');
  const remoteOptions=html.indexOf('<details class="oculus-options" data-remote-options hidden>');
  const remoteBox=html.indexOf('data-oculus-remote="" hidden');
  assert.ok(localAnswer>=0&&remoteOptions>localAnswer&&remoteBox>remoteOptions);
 }
 const source=fs.readFileSync('oculus-guide.js','utf8');
 assert.ok(source.includes("input.addEventListener('input',()=>remote?.offer(input.value.trim()))"));
 assert.ok(!source.includes('remote?.offer(raw,last)'));
});

test('diagnostic preserves exact phase, fixed reason and HTTP status',async()=>{
 const options={signal:new AbortController().signal,challenge:async()=> 'fixture'};
 const health403=await R.requestDraft(q,'fr',{...options,fetcher:async()=>new Response('blocked',{status:403})});
 assert.deepEqual(health403,{mode:'local',reason:'health-http',stage:'health',http:403});
 const challenge403=await R.requestDraft(q,'fr',{...options,fetcher:async url=>url.endsWith('/health')?Response.json(health):Response.json({mode:'local',reason:'challenge'},{status:403})});
 assert.deepEqual(challenge403,{mode:'local',reason:'challenge',stage:'draft',http:403});
 const invalid=await R.requestDraft(q,'fr',{...options,fetcher:async url=>Response.json(url.endsWith('/health')?health:{...draft,claims:[{text:'fixture',citations:['unknown-id']}]})});
 assert.deepEqual(invalid,{mode:'local',reason:'draft-rejected',stage:'draft',http:200});
 const blocked=await R.requestDraft(q,'fr',{...options,fetcher:async()=>{throw new TypeError('arbitrary internal error');}});
 assert.deepEqual(blocked,{mode:'local',reason:'network',stage:'health'});
});
test('successful reception transitions through stages and preserves validated draft',async()=>{
 const phases=[];
 const d=await R.requestDraft(q,'fr',{signal:new AbortController().signal,challenge:async()=> 'fixture',progress:s=>phases.push(s),fetcher:async url=>Response.json(url.endsWith('/health')?health:draft)});
 assert.deepEqual(phases,['health','challenge','draft','received']);
 assert.deepEqual(d,draft);
});

test('Turnstile code is preserved only as a six-digit diagnostic',async()=>{
 for(const [code,expected] of [['110200','110200'],['malicious text',undefined]]){
  const d=await R.requestDraft(q,'fr',{signal:new AbortController().signal,challenge:async()=>{throw Object.assign(Error('fixture'),{challengeReason:'turnstile-error',challengeCode:code});},fetcher:async()=>Response.json(health)});
  assert.equal(d.reason,'turnstile-error');assert.equal(d.stage,'challenge');assert.equal(d.code,expected);
 }
});

test('general mode is explicitly negotiated and independent of corpus',async()=>{
 const h={...health,version:'0.7.0',modes:['documentary','general']},a={mode:'general',status:'model-generated',displayAsVerified:false,candidate:'groq-gpt-oss',answer:'General fixture.',truncated:false};
 assert.equal(R.healthOK(health,'general'),false);assert.equal(R.healthOK(h,'general'),true);assert.equal(R.healthOK(h),true);assert.equal(R.generalOK(a),true);assert.equal(R.generalOK({...a,sources:[]}),false);
 let calls=0;
 const opt={mode:'general',signal:new AbortController().signal,challenge:async()=> 'fixture'};
 const d=await R.requestDraft('What is a triangle?','en',{...opt,fetcher:async(url,options)=>{calls++;if(url.endsWith('/health'))return Response.json(h);assert.equal(url,R.WORKER+'/v1/general');assert.deepEqual(JSON.parse(options.body),{question:'What is a triangle?',lang:'en',consent:true,candidate:'groq-gpt-oss',turnstile:'fixture'});return Response.json(a);}});
 assert.deepEqual(d,a);assert.equal(calls,2);
 const old=await R.requestDraft(q,'fr',{...opt,challenge:()=>{throw Error('must not start');},fetcher:async()=>Response.json(health)});
 assert.equal(old.reason,'mode-unavailable');
});
test('both neural modes have a distinct user-visible control',()=>{for(const l of ['fr','en']){const html=fs.readFileSync('site/'+l+'/index.html','utf8');assert.match(html,/data-remote-general/);assert.match(html,/data-remote-run/);}});

test('general route exposes a fixed server diagnostic and never labels itself draft',async()=>{
 const h={...health,version:'0.7.0',modes:['documentary','general']};
 for(const [code,expected] of [['server-quota','server-quota'],['provider-http-429','provider-http-429'],['private error',undefined],['turnstile-invalid-input-secret','turnstile-invalid-input-secret'],['turnstile-hostname-mismatch','turnstile-hostname-mismatch'],['turnstile-http-500','turnstile-http-500']]){
  const a=await R.requestDraft(q,'fr',{mode:'general',signal:new AbortController().signal,challenge:async()=> 'fixture',fetcher:async url=>url.endsWith('/health')?Response.json(h):Response.json({mode:'local',reason:'unavailable',diagnostic:code},{status:503})});
  assert.equal(a.stage,'general');assert.equal(a.http,503);assert.equal(a.diagnostic,expected);
 }
});

test('canonical source URLs are pinned to the current approved site during migration',()=>{const newOrigin='https://luxferox.eu';const moved={...draft,sources:[{...source,url:newOrigin+'/fr/'+path}]};assert.equal(R.draftOK(moved,'fr',newOrigin),true);assert.equal(R.draftOK(draft,'fr',newOrigin),false);assert.equal(R.draftOK(moved,'fr','https://luxferox.eu.evil.example'),false);assert.equal(R.draftOK({...moved,sources:[{...moved.sources[0],url:newOrigin+'.evil.example/fr/'+path}]},'fr',newOrigin),false);});

test('www migration pins source URLs to www, not apex or spoofed host',()=>{const origin='https://www.luxferox.eu';const moved={...draft,sources:[{...source,url:origin+'/fr/'+path}]};assert.equal(R.draftOK(moved,'fr',origin),true);assert.equal(R.draftOK(draft,'fr',origin),false);assert.equal(R.draftOK(moved,'fr','https://luxferox.eu'),false);assert.equal(R.draftOK(moved,'fr','https://www.luxferox.eu.evil.example'),false);});

test('D-10: explicit contract major takes precedence over release version',()=>{
 const h={...health,version:'0.8.0',contract:1,modes:['documentary','general']};
 for(const m of h.modes)assert.equal(R.healthOK(h,m),true);
 assert.equal(R.healthOK({...h,contract:2},'general'),false);
 assert.equal(R.healthOK({...h,contract:'1'},'general'),false);
 assert.equal(R.healthOK({...h,contract:undefined},'general'),false);
 assert.equal(R.healthOK({...h,modes:['general',7]},'general'),false);
 assert.equal(R.healthOK({...h,modes:['documentary']},'general'),false);
 assert.equal(R.healthOK({...h,gatewayReady:false},'general'),false);
 assert.equal(R.healthOK({...h,version:'0.7.0',contract:undefined},'general'),true);
 assert.equal(R.healthOK(health,'documentary'),true);
 assert.equal(R.healthOK(health,'general'),false);
});

test('V: automatic mode explicitly negotiates features and sends at most two consented exchanges',async()=>{
 const h={...health,version:'0.7.0',contract:1,modes:['documentary','general'],features:['ask-v1','history-v1']};
 const a={mode:'general',status:'model-generated',displayAsVerified:false,candidate:'groq-gpt-oss',answer:'General fixture.',truncated:false};
 let memory=[];for(let i=0;i<4;i++)memory=R.rememberHistory(memory,'Question '+i+' '+ 'q'.repeat(200),'Answer '+i+' '+ 'a'.repeat(500));
 assert.equal(memory.length,2);assert.ok(R.validHistory(memory));assert.ok(memory[0].question.startsWith('Question 2'));
 let calls=0;
 const opt={mode:'auto',history:memory,signal:new AbortController().signal,challenge:async()=> 'fixture'};
 const d=await R.requestDraft(q,'fr',{...opt,fetcher:async(url,options)=>{
  calls++;if(url.endsWith('/health'))return Response.json(h);
  assert.equal(url,R.WORKER+'/v1/ask');assert.deepEqual(JSON.parse(options.body),{question:q,lang:'fr',consent:true,candidate:'groq-gpt-oss',turnstile:'fixture',history:memory});return Response.json(a);
 }});
 assert.equal(d.mode,'general');assert.equal(calls,2);
 const old=await R.requestDraft(q,'fr',{...opt,challenge:()=>{throw Error('must not start');},fetcher:async()=>Response.json(health)});
 assert.equal(old.reason,'mode-unavailable');
 const invalid=await R.requestDraft(q,'fr',{...opt,history:[{question:'q',answer:'a',role:'system'}],fetcher:()=>{throw Error('must not send')}});
 assert.equal(invalid.reason,'invalid-request');
 const manual=await R.requestDraft(q,'fr',{...opt,mode:'general',fetcher:()=>{throw Error('must not send')}});
 assert.equal(manual.reason,'invalid-request');
});
test('V: automatic mode accepts documentary output without history by default',async()=>{
 const h={...health,version:'0.7.0',contract:1,modes:['documentary','general'],features:['ask-v1','history-v1']};
 const d=await R.requestDraft(q,'fr',{mode:'auto',signal:new AbortController().signal,challenge:async()=> 'fixture',fetcher:async(url,options)=>{
  if(url.endsWith('/health'))return Response.json(h);assert.equal(Object.hasOwn(JSON.parse(options.body),'history'),false);return Response.json(draft);
 }});
 assert.equal(d.mode,'draft');assert.equal(R.literalMatch(d,0),false);
 assert.equal(R.literalMatch({...d,audit:{...d.audit,claims:[{index:0,allReferencesPresent:true,verbatim:true}]}},0),true);
 assert.equal(R.literalMatch({...d,audit:{...d.audit,claims:[{index:0,allReferencesPresent:false,verbatim:true}]}},0),false);
});
test('V: built bilingual controls disclose memory and do not opt in by default',()=>{
 for(const l of ['fr','en']){
  const html=fs.readFileSync('site/'+l+'/index.html','utf8');
  assert.match(html,/data-remote-auto/);assert.match(html,/data-remote-history-preview/);
  const input=html.match(/<input[^>]*data-remote-memory[^>]*>/);assert.ok(input);assert.doesNotMatch(input[0],/\bchecked\b/);
  assert.match(html,/600/);
  const privacy=fs.readFileSync('site/'+l+'/privacy/index.html','utf8');assert.match(privacy,/Groq/);assert.match(privacy,/600/);
 }
});

test('VI: deadline propagates cancellation without AbortSignal.any or timeout',async()=>{const c=new AbortController(),d=R.deadline(c.signal,1000);c.abort();assert.equal(d.signal.aborted,true);d.dispose();const t=R.deadline(null,1);await new Promise(r=>t.signal.addEventListener('abort',r,{once:true}));assert.equal(t.signal.reason.name,'TimeoutError');t.dispose();});
test('VI: generated bilingual input permits 1200 characters and has optional diagnostics and voice',()=>{for(const l of ['fr','en']){const html=fs.readFileSync('site/'+l+'/index.html','utf8');assert.match(html,/id="oculus-question"[^>]*maxlength="1200"/);assert.match(html,/data-remote-debug/);assert.match(html,/data-remote-read/);}});

test('VI: contextual disclosures precede sending and memory reset in both languages',()=>{
 for(const lang of ['fr','en']){
  const html=fs.readFileSync('site/'+lang+'/index.html','utf8');
  assert.match(html,/data-local-disclosure/);
  const remote=html.indexOf('id="oculus-remote-disclosure"'),memory=html.indexOf('id="oculus-memory-disclosure"'),send=html.indexOf('data-remote-auto=');
  assert.ok(remote>=0&&memory>remote&&send>memory);
  assert.match(html,/data-remote-auto="" aria-describedby="oculus-remote-disclosure oculus-memory-disclosure"/);
  assert.match(html,/data-remote-memory-clear="" hidden/);
  assert.match(html,/data-remote-memory="" aria-describedby="oculus-memory-disclosure"/);
 }
});
