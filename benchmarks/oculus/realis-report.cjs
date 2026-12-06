/* Release audit: no automatic threshold promotion; measured candidate ranking only. */
'use strict';
const fs=require('node:fs'),assert=require('node:assert/strict');
const [dev,test,dense,dispatch]=process.argv.slice(2).map(p=>JSON.parse(fs.readFileSync(p,'utf8')));
assert.equal(dev.corpusSha256,test.corpusSha256);assert.equal(dev.vectorSha256,test.vectorSha256);
assert.equal(test.corpusSha256,dispatch.corpusSha256);assert.equal(test.questionsSha256,dispatch.questionsSha256);
assert.notEqual(dev.questionsSha256,test.questionsSha256);
const qs=dev.results,positive=qs.filter(x=>x.expected.length),negative=qs.filter(x=>!x.expected.length);
const mean=x=>x.length?x.reduce((s,n)=>s+n,0)/x.length:null;
const score=r=>r.dense[0]?.score??-1;
// Choose candidate thresholds on development data only. This does not certify answerability.
const thresholds=[...new Set(qs.map(score))].sort((a,b)=>a-b).concat([1.00001]);
const sweep=thresholds.map(t=>({t,developmentPositiveAcceptance:mean(positive.map(r=>+(score(r)>=t))),developmentNegativeAbstention:mean(negative.map(r=>+(score(r)<t)))}));
const candidate=sweep.filter(r=>r.developmentNegativeAbstention>=.95).sort((a,b)=>b.developmentPositiveAcceptance-a.developmentPositiveAcceptance||b.t-a.t)[0];
const tp=test.results.filter(x=>x.expected.length),tn=test.results.filter(x=>!x.expected.length);
const thresholdDiagnostic={...candidate,heldOutPositiveAcceptance:mean(tp.map(r=>+(score(r)>=candidate.t))),heldOutNegativeAbstention:mean(tn.map(r=>+(score(r)<candidate.t))),deployed:false,reason:'Similarity is not answerability; no automatic semantic promotion.'};
const r=dispatch.overall,b=test.overall.ranking;
const goals={lexicalRecallAt5:{actual:r.recallAt5Known,target:.90},hybridCandidateRecallAt5:{actual:b.rrf.recallAt5Known,target:.90},mrrAt5:{actual:b.rrf.mrrAt5,target:.85},ndcgAt5:{actual:b.rrf.ndcgAt5Known,target:.85},negativeAbstention:{actual:r.negativeAbstentionRate,target:.95},contextComplete:{actual:dispatch.byCategory.contexte.endToEndKnownComplete,target:.90},lexicalP95Ms:{actual:r.lexicalP95Ms,target:200,direction:'max'}};
for(const x of Object.values(goals))x.passed=x.direction==='max'?x.actual<=x.target:x.actual>=x.target;
const report={schema:'oculus.validatio-realis.report.v1',corpusSha256:test.corpusSha256,vectorSha256:test.vectorSha256,developmentQuestions:dev.questionsSha256,heldOutQuestions:test.questionsSha256,scope:'New author-generated held-out candidate labels, no independent human review. CPU batch timing, not Chromebook. No automatic answerability promotion.',goals,thresholdDiagnostic,ranking:b,dispatch:r,categories:dispatch.byCategory,unmappedDocuments:dispatch.results.reduce((n,x)=>n+x.unmappedDocumentCount,0),failedGoals:Object.keys(goals).filter(k=>!goals[k].passed)};
fs.writeFileSync('validatio-realis-report.json',JSON.stringify(report,null,2)+'\n');
console.log(JSON.stringify({...report,categories:undefined},null,2));
