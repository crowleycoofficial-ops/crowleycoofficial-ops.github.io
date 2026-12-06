'use strict';
const test=require('node:test'),assert=require('node:assert/strict'),E=require('../../assistant-engine.js');
const p=(id,fr,en)=>({id,kind:'note',title:{fr:'Notice',en:'Record'},text:{fr,en},route:'notes/'+id,anchor:'',sources:[]});
const corpus={schema_version:'1.0',mode:'extractive',passages:[
 p('case-alpha','La sellerie utilise un harnachement. Chapitre 3 : calibration.','Saddlery uses horse tack. Chapter 3: calibration.'),
 p('case-beta','La mesure du chapitre 5 concerne le verre.','The measurement in chapter 5 concerns glass.'),
 p('case-gamma','Le dépliant présente une moyenne et une médiane.','The leaflet presents an average and a median.')
]};
const I=E.createIndex(corpus,'fr');
test('single digit identifiers survive tokenization',()=>{assert.deepEqual(E.tokens('chapitre 3'),['chapitre','3']);assert.equal(E.search(I,'chapitre 3','',5,{focused:true}).results[0].p.id,'case-alpha');assert.equal(E.search(I,'chapitre 9','',5,{focused:true}).status,'no-match');});
test('multiword aliases and cross-language retrieval',()=>{assert.equal(E.search(I,'horse tack','',5,{focused:true}).results[0].p.id,'case-alpha');assert.equal(E.search(I,'average median','',5,{focused:true}).results[0].p.id,'case-gamma');});
test('unknown terms reduce coverage and no evidence abstains',()=>{const r=E.search(I,'sellerie blorpxy','',5,{focused:true});assert.equal(r.results[0].coverage,.5);assert.deepEqual(r.ignored,['blorpxy']);assert.equal(E.search(I,'blorpxy trazzax','',5,{focused:true}).status,'no-match');});
test('RRF is deterministic and extracts remain source-bound',()=>{const a=E.search(I,'mesure chapitre','',5,{focused:true});assert.deepEqual(a,E.search(I,'mesure chapitre','',5,{focused:true}));for(const r of a.results){assert.ok(r.p.text.fr.includes(r.excerpt));assert.ok(Number.isFinite(r.rrfScore));}assert.equal(E.search(I,'sellerie','publication').results.length,0);});
