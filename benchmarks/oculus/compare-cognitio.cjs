'use strict';
const fs=require('node:fs'),assert=require('node:assert/strict');
const [a,b]=process.argv.slice(2).map(p=>JSON.parse(fs.readFileSync(p,'utf8')));
assert.equal(a.corpusSha256,b.corpusSha256);assert.equal(a.questionsSha256,b.questionsSha256);
assert.deepEqual(a.snapshotDigests,b.snapshotDigests);assert.ok(b.snapshotDigests);
const keys=['recallAt5Known','mrrAt5','ndcgAt5Known','endToEndKnownComplete','endToEndKnownRecall','negativeAbstentionRate','positiveAbstentionRate','dispatchP95Ms'];
const cmp=(x,y)=>Object.fromEntries(keys.filter(k=>x[k]!=null&&y[k]!=null).map(k=>[k,{before:x[k],after:y[k],delta:y[k]-x[k]}]));
const report={schema:'oculus.cognitio-integrata.v1',corpusSha256:a.corpusSha256,questionsSha256:a.questionsSha256,snapshotDigests:a.snapshotDigests,overall:cmp(a.overall,b.overall),categories:Object.fromEntries(Object.keys(a.byCategory).map(k=>[k,cmp(a.byCategory[k],b.byCategory[k])])),integratedTurns:b.results.filter(r=>r.integration?.memory?.length).length,caseTransitions:b.results.map((r,i)=>({id:r.id,before:a.results[i].returnedIds,after:r.returnedIds,integrated:r.integration}))};
fs.writeFileSync('cognitio-ab.json',JSON.stringify(report,null,2)+'\n');
console.log(JSON.stringify({...report,caseTransitions:undefined},null,2));
const bad=[];
for(const [cat,values] of Object.entries(report.categories))for(const k of ['recallAt5Known','endToEndKnownComplete','negativeAbstentionRate'])if(values[k]?.delta < -1e-12)bad.push(cat+': '+k);
if(bad.length){console.error('Regression: '+bad.join(', '));process.exitCode=1;}
