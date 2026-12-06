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
 assert.equal(R.eligible(''),false);assert.equal(R.eligible(' '.repeat(5)),false);assert.equal(R.eligible('x'.repeat(181)),false);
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
test('neural control appears before local output and local submission never determines eligibility',()=>{
 for(const lang of ['fr','en']){
  const html=fs.readFileSync('site/'+lang+'/index.html','utf8');
  assert.ok(html.indexOf('data-oculus-remote="" hidden')<html.indexOf('data-oculus-answer=""'));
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

test('only known pre-inference challenge failures permit one explicit retry',()=>{
 for(const data of [
 {mode:'local',stage:'challenge',reason:'turnstile-error',code:'600010'},
 {mode:'local',stage:'challenge',reason:'turnstile-expired'},
 {mode:'local',stage:'challenge',reason:'turnstile-api-missing'},
 {mode:'local',stage:'general',reason:'challenge',http:403,diagnostic:'turnstile-timeout-or-duplicate'},
 {mode:'local',stage:'draft',reason:'unavailable',http:503,diagnostic:'server-challenge'}
 ])assert.equal(R.retryableChallenge(data),true);
 for(const data of [
 {mode:'local',stage:'challenge',reason:'turnstile-error',code:'110200'},
 {mode:'local',stage:'challenge',reason:'turnstile-error',code:'600999'},
 {mode:'local',stage:'general',reason:'challenge',http:403,diagnostic:'turnstile-missing-input-secret'},
 {mode:'local',stage:'general',reason:'challenge',http:403,diagnostic:'turnstile-action-mismatch'},
 {mode:'local',stage:'general',reason:'challenge',http:403,diagnostic:'turnstile-hostname-mismatch'},
 {mode:'local',stage:'general',reason:'challenge',http:403,diagnostic:'turnstile-http-400'},
 {mode:'local',stage:'general',reason:'challenge',http:403},
 {mode:'local',stage:'general',reason:'challenge',http:403,diagnostic:'turnstile-invalid-input-secret'},
 {mode:'local',stage:'general',reason:'unavailable',http:503,diagnostic:'server-quota'},
 {mode:'local',stage:'general',reason:'upstream-unavailable',http:200,diagnostic:'provider-network'},
 {mode:'local',stage:'general',reason:'quota',http:200},
 {mode:'local',stage:'general',reason:'network'},
 {mode:'general',answer:'ok'}
 ])assert.equal(R.retryableChallenge(data),false);
});

test('loader API-missing reason is distinct from network failure',async()=>{for(const reason of ['turnstile-api-missing','turnstile-load','turnstile-load-timeout']){let posts=0;const d=await R.requestDraft(q,'fr',{signal:new AbortController().signal,challenge:async()=>{throw Object.assign(Error('fixture'),{challengeReason:reason});},fetcher:async url=>{if(!url.endsWith('/health'))posts++;return Response.json(health);}});assert.equal(d.reason,reason);assert.equal(posts,0);}});
