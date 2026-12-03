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
