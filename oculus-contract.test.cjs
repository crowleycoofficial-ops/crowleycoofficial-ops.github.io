// Exercise the actual Worker handler against the actual browser validators.
 // Run from either repository's CI with OCULUS_CORE_DIR pointing at the checked-out backend.
const {test}=require('node:test');
const assert=require('node:assert/strict');
const path=require('node:path');
const {pathToFileURL}=require('node:url');
const R=require('./oculus-remote.js');
const root=process.env.OCULUS_CORE_DIR;
assert.ok(root,'OCULUS_CORE_DIR must point to a complete backend checkout');
const load=p=>import(pathToFileURL(path.resolve(root,'src',p)).href);
const core=Promise.all([load('nexus.mjs'),load('providers.mjs'),load('nexus-corpus.mjs'),load('sapientia.mjs')]);
const now=Date.parse('2026-12-08T10:00:00Z');
async function fixture(origin='https://crowleycoofficial-ops.github.io'){
 const [{handle},{CANDIDATES},{corpusFor},{retrieve}]=await core;
 const c=CANDIDATES.find(x=>x.id==='groq-gpt-oss'),rid='0123456789abcdef0123';
 const policy={enabled:true,freeOnly:true,noPaidFallback:true,billingVerified:true,publicUseApproved:true,privacyApproved:true,noPaymentMethod:true,checkedAt:new Date(now).toISOString()};
 let upstream,deny=false,calls=0;
 const env={NEXUS_ENABLED:'true',WORKERS_FREE_CONFIRMED:'true',NEXUS_POLICY:JSON.stringify({[c.id]:policy}),GROQ_API_KEY:'mock',CLIENT_HMAC:'ab'.repeat(32),TURNSTILE_SECRET:'mock',
 QUOTA:{idFromName:x=>x,get:()=>({fetch:async u=>{
  if(u==='https://internal/reserve')return Response.json(deny?{ok:false,reason:'quota'}:{ok:true,rid});
  assert.ok(['https://internal/settle','https://internal/trip'].includes(u),'unexpected internal request');return Response.json({ok:true});
 }})}};
 const fetcher=async u=>{
  if(u==='https://challenges.cloudflare.com/turnstile/v0/siteverify')return Response.json({success:true,hostname:new URL(origin).hostname,action:'oculus'});
  assert.equal(u,'https://api.groq.com/openai/v1/chat/completions','unexpected provider URL');calls++;return Response.json(upstream);
 };
 const dispatch=(route,options={})=>handle(new Request('https://worker.example'+route,{...options,headers:{Origin:origin,'Content-Type':'application/json','CF-Connecting-IP':'192.0.2.1'}}),env,{fetcher,now});
 const post=(route,question,lang='fr')=>dispatch(route,{method:'POST',body:JSON.stringify({lang,question,consent:true,candidate:c.id,turnstile:'fixture'})});
 const result=(content,model=c.model)=>({model,usage:{total_tokens:420},choices:[{finish_reason:'stop',message:{content}}]});
 return {c,dispatch,post,answer:(s)=>{upstream=result(s)},invalidModel:()=>{upstream=result('x','other')},deny:()=>{deny=true},calls:()=>calls,doc:(q,lang)=>{const ids=retrieve(q,corpusFor(lang),lang).map(x=>x.id);assert.ok(ids.length,'test question must retrieve evidence');upstream=result(JSON.stringify({claims:[{text:'A measurement has uncertainty.',citations:[ids[0]]}]}));}};
}
test('actual /health: compatible modes; unknown contract major and malformed fields rejected',async()=>{
 const f=await fixture(),res=await f.dispatch('/health'),h=await res.json();
 assert.equal(res.status,200);assert.deepEqual(h.modes,['documentary','general']);
 if(process.env.OCULUS_REQUIRE_V1==='1')assert.equal(h.contract,1);
 for(const m of h.modes)assert.equal(R.healthOK(h,m),true,m);
 for(const bad of [{...h,contract:2},{...h,contract:'1'},{...h,modes:'general'},{...h,gatewayReady:false},{...h,service:'other'}])assert.equal(R.healthOK(bad,'general'),false);
 assert.equal(f.calls(),0);
});
test('actual /v1/general: browser transport, accepted response and negative controls',async()=>{
 const f=await fixture();f.answer('A triangle has three sides.');
 const d=await R.requestDraft('What is a triangle?','en',{mode:'general',signal:new AbortController().signal,challenge:async()=> 'fixture',fetcher:(u,o)=>f.dispatch(new URL(u).pathname,o)});
 assert.equal(d.mode,'general');assert.equal(R.generalOK(d),true);assert.equal(f.calls(),1);
 for(const bad of [{...d,displayAsVerified:true},{...d,truncated:'false'},{...d,sources:[]}])assert.equal(R.generalOK(bad),false);
});
test('actual /v1/draft: FR/EN and canonical origins with reference validation',async()=>{
 for(const origin of ['https://crowleycoofficial-ops.github.io','https://luxferox.eu','https://www.luxferox.eu']){
  for(const [lang,q] of [['fr','Explique les incertitudes en métrologie.'],['en','Explain measurement uncertainty in metrology.']]){
   const f=await fixture(origin);f.doc(q,lang);const res=await f.post('/v1/draft',q,lang),d=await res.json();
   assert.equal(res.status,200);assert.equal(R.draftOK(d,lang,origin),true,JSON.stringify({origin,lang,mode:d.mode,reason:d.reason}));assert.equal(f.calls(),1);
   assert.equal(R.draftOK({...d,audit:{...d.audit,semanticVerification:true}},lang,origin),false);
   assert.equal(R.draftOK({...d,claims:[{...d.claims[0],citations:['unknown']}]},lang,origin),false);
   assert.equal(R.draftOK({...d,sources:[{...d.sources[0],url:'https://example.invalid/'}]},lang,origin),false);
  }
 }
});
test('actual local failures never pass validators: invalid request, quota, provider mismatch, abstention',async()=>{
 for(const [scenario,route,q,reason,status,count] of [['invalid','/v1/general','','invalid-request',400,0],['quota','/v1/general','What is a triangle?','quota',200,0],['model','/v1/general','What is a triangle?','upstream-unavailable',200,1],['abstention','/v1/draft','Explique les incertitudes en métrologie.','abstention',200,1]]){
  const f=await fixture();f.answer(scenario==='abstention'?'{"claims":[]}':'A triangle has three sides.');
  if(scenario==='quota')f.deny();if(scenario==='model')f.invalidModel();
  const res=await f.post(route,q),d=await res.json();assert.equal(res.status,status,scenario);assert.equal(d.mode,'local');assert.equal(d.reason,reason);assert.equal(R.generalOK(d),false);assert.equal(R.draftOK(d,'fr'),false);assert.equal(f.calls(),count);
 }
});

test('V: automatic negotiation, bounded memory and strict source abstention across both repositories',async()=>{
 const f=await fixture(),h=await f.dispatch('/health').then(r=>r.json());
 const capable=R.healthOK(h,'auto');
 if(process.env.OCULUS_REQUIRE_ASK==='1')assert.equal(capable,true,'staged backend must advertise ask-v1/history-v1');
 const ask=(q,history=[])=>R.requestDraft(q,'en',{mode:'auto',history,signal:new AbortController().signal,challenge:async()=> 'fixture',fetcher:(u,o)=>f.dispatch(new URL(u).pathname,o)});
 if(!capable){
  assert.equal((await ask('What is a banana?')).reason,'mode-unavailable');assert.equal(f.calls(),0);return;
 }
 f.answer('A banana is a fruit.');
 const a=await ask('What is a banana?',[{question:'What is a fruit?',answer:'A botanical structure.'}]);
 assert.equal(R.generalOK(a),true,JSON.stringify(a));assert.equal(f.calls(),1);
 f.doc('LF-NOT-013-2','en');
 const d=await ask('LF-NOT-013-2');
 assert.equal(R.draftOK(d,'en','https://crowleycoofficial-ops.github.io'),true,JSON.stringify(d));assert.equal(f.calls(),2);
 const absent=await ask('LF-NOT-999-999');assert.equal(absent.reason,'insufficient-evidence');assert.equal(f.calls(),2);
 const follow=await ask('Why?',[{question:'LF-NOT-013-2',answer:'Earlier context, not evidence.'}]);
 assert.equal(R.draftOK(follow,'en','https://crowleycoofficial-ops.github.io'),true,JSON.stringify(follow));assert.equal(f.calls(),3);
});
