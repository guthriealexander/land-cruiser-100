// Run from the project root with node src/tests/seat_motion.cjs.
const assert=require('node:assert/strict');
const source=require('node:fs').readFileSync('src/page/seats.txt','utf8');
const body=source.slice(source.indexOf('function advanceSeats(k)'),source.indexOf('let seatNow'));
const SG={L1:{s:100,r:30},L2:{f:1,t:1},R3:{u:1,f:1}}, SN=structuredClone(SG);
const step=new Function('SG','SN','inspection','setThirdPose','draw','seek',body+'\nreturn advanceSeats;')(SG,SN,false,()=>{},()=>{},null);
const zero=()=>{for(const row of Object.values(SN))for(const a in row)row[a]=0;};
const move=dt=>step(1-Math.exp(-dt/110));
const times=[];
for(const fps of [12,24,30,60,120]){
  zero();
  for(let i=0;i<Math.round(.5*fps);i++)move(1000/fps);
  times.push(SN.L1.s);
  for(let i=0;i<Math.ceil(fps*1.1);i++)move(1000/fps);
  assert.deepEqual(SN,SG,'settles at '+fps+' fps');
  assert.equal(move(1),false);
}
assert.ok(Math.max(...times)-Math.min(...times)<.00001,'independent of frame rate');
for(const k of [1,9]){
  zero();assert.equal(step(k),true);assert.deepEqual(SN,SG,'snap safely');
  for(const row of Object.values(SG))for(const a in row)row[a]=-row[a];
  assert.equal(step(k),true);assert.deepEqual(SN,SG,'reverse safely');
}
assert.doesNotMatch(source,/advanceSeats\(9\)/);
console.log('Seat travel settled at 12–120 fps and snapped exactly in reduced motion.');
