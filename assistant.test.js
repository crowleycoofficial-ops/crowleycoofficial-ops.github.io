const test=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const {createIndex,search,norm}=require('./assistant-engine.js');
const payload=JSON.parse(fs.readFileSync('site/assistant-corpus.json','utf8'));
const fr=createIndex(payload,'fr'),en=createIndex(payload,'en');
test('real corpus covers domains and preserves original text',()=>{
 assert.ok(fr.docs.length>=100);
 for(const d of fr.docs){assert.ok(d.p.route);assert.ok(d.p.sources.every(s=>s.url.startsWith('https://')));}
});
for(const [lang,index,q,needle,kind] of [
 ['fr',fr,'Metylovice','Metylovice','history'],
 ['fr',fr,'Sheffield taillanderie','Sheffield','history'],
 ['fr',fr,'borne Landauer','Landauer','project'],
 ['fr',fr,'Sutra du Diamant','Dunhuang','history'],
 ['en',en,'Diamond Sutra','Dunhuang','history'],
 ['en',en,'Graulhet leather','Graulhet','history']
]){
 test(lang+' '+q,()=>{
  const r=search(index,q,kind);
  assert.ok(r.results.length,JSON.stringify(r));
  assert.ok(r.results.some(x=>norm(x.p.title[lang]+' '+x.excerpt).includes(norm(needle))));
  for(const x of r.results){const body=x.p.text[lang].replace(/\s+/g,' ');assert.ok(body.includes(x.excerpt.replace(/\s+/g,' ')));assert.equal(x.p.kind,kind);}
 });
}
test('unknown and empty questions abstain',()=>{
 assert.equal(search(fr,'quasarxyz glorpzz').status,'no-match');
 assert.equal(search(fr,'comment ça').results.length,0);
});
test('source scope prevents irrelevant cross-domain returns',()=>{
 assert.equal(search(fr,'Metylovice','publication').results.length,0);
});
test('query is plain text, no markup or evaluation',()=>{
 assert.doesNotThrow(()=>search(fr,'<script>alert(1)</script>'));
});

// OCULUS IV: mathematical gaze checks, independent of the browser renderer.
{
 const oculusTest=require('node:test');
 const oculusAssert=require('node:assert/strict');
 const {aim,direction,R,DEPTH,MAX_SLOPE}=require('./oculus3d.js');
 oculusTest('OCULUS neutral optical axis',()=>{oculusAssert.deepEqual(aim(0,0),[0,0]);const d=direction(0,0);oculusAssert.ok(Math.abs(d[2]-1)<1e-12);});
 oculusTest('OCULUS pole intersects virtual pointer line',()=>{for(const [x,y] of [[50,20],[-130,90],[0,-100]]){const d=direction(...aim(x,y));oculusAssert.ok(Math.abs(d[0]/d[2]*DEPTH-x)<1e-9);oculusAssert.ok(Math.abs(-d[1]/d[2]*DEPTH-y)<1e-9);oculusAssert.ok(Math.abs(Math.hypot(...d)-1)<1e-12);}});
 oculusTest('OCULUS preserves angular limit and direction at extreme pointer positions',()=>{const d=direction(...aim(10000,-9000));oculusAssert.ok(d[0]>0&&d[1]>0&&d[2]>0);oculusAssert.ok(Math.abs(Math.hypot(d[0],d[1])/d[2]-MAX_SLOPE)<1e-12);});
}
