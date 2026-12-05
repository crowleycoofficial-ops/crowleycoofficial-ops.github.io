const test=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const vm=require('node:vm');
const source=fs.readFileSync('app.js','utf8');
const match=source.match(/function oculusApproach\(current,target,elapsed,tau\)\{[^}]+\}/);
assert.ok(match,'MOTUS interpolation missing');
const approach=vm.runInNewContext('('+match[0]+')');
for(const tau of [37,72,105,280]){
 test('refresh-independent interpolation tau='+tau,()=>{
  const simulate=hz=>{let value=0;for(let i=0;i<hz;i++)value=approach(value,1,1000/hz,tau);return value;};
  for(const hz of [30,60,90,120,144])assert.ok(Math.abs(simulate(hz)-(1-Math.exp(-1000/tau)))<1e-12);
 });
}
test('interpolation monotonic, no overshoot, no movement at zero or negative elapsed',()=>{
 assert.equal(approach(3,10,0,72),3);
 assert.equal(approach(3,10,-10,72),3);
 assert.ok(approach(3,10,33,72)>3&&approach(3,10,33,72)<10);
 assert.ok(approach(10,3,33,72)<10&&approach(10,3,33,72)>3);
});
