'use strict';
const fs=require('node:fs'),assert=require('node:assert/strict');
const [prior,expanded,current]=process.argv.slice(2).map(p=>JSON.parse(fs.readFileSync(p,'utf8')));
assert.equal(prior.questionsSha256,expanded.questionsSha256);
assert.equal(prior.questionsSha256,current.questionsSha256);
assert.equal(expanded.corpusSha256,current.corpusSha256);
assert.deepEqual(prior.codeSha256,expanded.codeSha256);
const keys=['recallAt5Known','mrrAt5','ndcgAt5Known','endToEndKnownComplete','negativeAbstentionRate','positiveAbstentionRate','lexicalP95Ms','dispatchP95Ms'];
function compare(a,b,c){return Object.fromEntries(keys.filter(k=>[a,b,c].every(x=>x[k]!=null)).map(k=>[k,{retrievalis:a[k],expandedCorpus:b[k],candidate:c[k],delta:c[k]-a[k]}]));}
const report={schema:'oculus.corpus-unificatus.v1',legacyCorpus:prior.corpusSha256,expandedCorpus:current.corpusSha256,questionsSha256:current.questionsSha256,coverage:current.coverage,overall:compare(prior.overall,expanded.overall,current.overall),categories:Object.fromEntries(Object.keys(prior.byCategory).map(k=>[k,compare(prior.byCategory[k],expanded.byCategory[k],current.byCategory[k])]))};
fs.writeFileSync('corpus-unificatus-ab.json',JSON.stringify(report,null,2)+'\n');
console.log(JSON.stringify(report,null,2));

const regression=[];
for(const [cat,values] of Object.entries(report.categories)){
 for(const k of ['recallAt5Known','endToEndKnownComplete','negativeAbstentionRate']){
  if(values[k]?.delta < -1e-12)regression.push(cat+': '+k);
 }
}
if(regression.length){console.error('Corpus expansion regression: '+regression.join(', '));process.exitCode=1;}
