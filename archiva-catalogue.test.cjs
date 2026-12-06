const test=require('node:test'),assert=require('node:assert/strict');
const {matches}=require('./archiva-catalogue.js');
test('accent insensitive AND search',()=>{assert.equal(matches('Archives nationales, année 2024',{},'annee archives',{}),true);assert.equal(matches('Archives nationales',{},'archives 2024',{}),false);});
test('all facets must match',()=>{const f={institution:'NARA',edition:'FY2024-Q1',status:'reference-only',release:'official-publication'};assert.equal(matches('NARA',f,'nara',{status:'reference-only',edition:'FY2024-Q1'}),true);assert.equal(matches('NARA',f,'',{status:'preserved-exact'}),false);});
