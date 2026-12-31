// From the project root run node src/tests/console_motion.cjs after export.
// --source tests the controls before export using the current hinge constants.
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const THREE = require(path.resolve('viewer/vendor/three/build/three.core.js'));
const read = file => fs.readFileSync(file, 'utf8').replace(/\r\n/g,'\n');
const shell = read('src/page/shell.html');
const shots = read('src/page/inspect.txt');
const design = read('src/lc_console_audio.py');
const lid='Console lid', tray='Lower box', cups='Tray cups', drawer='Rear cups';
const moving=[lid,tray,cups,drawer];
const pivot=design.match(/^PIVOT=\((.+)\)$/m)[1].split(',').map(Number);
const angle=Number(design.match(/^ANGLE=([\d.]+)/m)[1]);
const stroke=Number(design.match(/^STROKE=([\d.]+)/m)[1]);
const shade='Roof shade';
const slider=read('src/lc_roofslider.py');
const moonPivot=slider.match(/^PIVOT=\((.+)\)$/m)[1].split(',').map(Number);
const sweep=Number(slider.match(/^SWEEP=([\d.]+)/m)[1]);
const source=process.argv.includes('--source');
let piv={};
if (source) {
  // Match lc_parts.pivots. The default run checks the actual export.
  for (const g of moving) piv[g]={p:pivot,axis:[0,1,0],sign:1,max:angle};
  piv[drawer]={slide:[stroke,0,0]};
  piv[shade]={p:moonPivot,axis:[0,1,0],sign:1,max:sweep};
} else {
  const expected=new Map([
    ['Console box lid',lid],['Console box lock',lid],
    ['Console upper tray',tray],['Console folding cup holder',cups],
    ['Rear console cup holder',drawer],['Sliding roof sunshade',shade]
  ]);
  for (const file of ['parts.glb','parts2.glb']) {
    const b=fs.readFileSync('viewer/'+file);
    assert.equal(b.toString('ascii',0,4),'glTF');
    const json=JSON.parse(b.toString('utf8',20,20+b.readUInt32LE(12)));
    const p=json.scenes[0].extras.pivots;
    if(file==='parts.glb') piv=p;
    for(const g of [...moving,shade]) assert.deepEqual(p[g],piv[g],file+' '+g);
    for(const n of json.nodes) {
      const name=n.extras?.part;
      if(/^Sliding roof /.test(name) && name!=='Sliding roof sunshade') {
        assert.notEqual(n.extras.grp,shade,name+' stays in the closed position');
      }
      if(expected.has(name)) {
        assert.equal(n.extras.grp,expected.get(name),name+' group');
        expected.delete(name);
      }
    }
  }
  assert.equal(expected.size,0,Array.from(expected.keys()).join(', '));
  for(const g of [lid,tray,cups]) {
    assert.deepEqual(piv[g].p,pivot);
    assert.equal(piv[g].max,angle);
  }
  assert.deepEqual(piv[drawer].slide,[stroke,0,0]);
  assert.deepEqual(piv[shade],{p:moonPivot,axis:[0,1,0],sign:1,max:sweep});
}
function section(text,start,end) {
  const a=text.indexOf(start), b=text.indexOf(end,a);
  assert(a>=0 && b>a,'Missing section '+start);
  return text.slice(a,b);
}
// Execute the actual control handlers, animation and inspection logic.
const api=Function('THREE','piv',[
  'const open={},goal={};let setOpen;for(const g in piv)open[g]=goal[g]=0;',
  'const ignore=()=>{}, loadOpening=ignore, document={createElement:()=>({append:ignore,setAttribute:ignore})};',
  'const $=()=>({append:ignore,children:[],querySelectorAll:()=>[]}), parts=[{d:{part:"Console box lid"}}],pid=p=>p.d.part;',
  'const SY="",SU="",job=null,steps=null,ctl={target:new THREE.Vector3(),update:ignore};',
  'let only=null,spread=0;const cam={position:new THREE.Vector3(),aspect:1,updateProjectionMatrix:ignore};',
  'const place=ignore,setThirdPose=ignore,pick=ignore,unseek=ignore,toolsOpen=ignore,show=ignore;',
  shell.match(/const V = [^;]*;/)[0],
  section(shell,'const turn =','function place('),
  section(shell,'const ease =','R.setAnimationLoop('),
  'const sel=null, AP=null,draw=ignore, COVER=/^$/, label=pid;',
  read('src/page/access.txt'),
  'const B=openingControls();',
  "let truckScans=null;", // No owner scan pack in this isolated test.
  section(shots,"let inspection =","function inspectInit("),
  'return {B,turn,V,open,goal,advanceDoors,setOpen,inspectView,stopInspect,inspectionViews};'
].join('\n'))(THREE,piv);
const {B,turn,V,open,goal,advanceDoors,setOpen,inspectView,stopInspect}=api;
const point=V(...pivot).multiplyScalar(.001), probe=point.clone().add(V(-.18,0,0));
const close=(a,b)=>assert(Math.abs(a-b)<1e-7,a+' != '+b);
const push=g=>B.find(b=>b.keys.includes(g)).onclick();
// A real guide shoe must follow the cylindrical rail in vehicle coordinates.
// Verify through the production Three.js transform, including the axis swap.
function verifyShade(){
  const x=1422,y=436;
  const [cx,,cz]=moonPivot;
  const radius=7931-.000080*y*y-25.2;
  const z=cz+Math.sqrt(radius*radius-(x-cx)*(x-cx));
  const a=open[shade]*sweep*Math.PI/180;
  const u=cx+(x-cx)*Math.cos(a)+(z-cz)*Math.sin(a);
  const w=cz-(x-cx)*Math.sin(a)+(z-cz)*Math.cos(a);
  const p=V(x,y,z).multiplyScalar(.001).applyMatrix4(turn(shade,open[shade]));
  close(p.distanceTo(V(u,y,w).multiplyScalar(.001)),0);
  if(open[shade]===1) assert(u>x+345 && u<x+354,'shade travels along the rails');
}
function verify(){
  verifyShade();
  for(const g of moving) assert(open[g]>=0 && open[g]<=1 && [0,1].includes(goal[g]));
  const effective=open[lid]*(1-open[cups])+open[tray]*open[cups];
  assert(open[tray]<=effective+1e-10 && effective<=open[lid]+1e-10);
  for(const g of [lid,tray,cups]){
    const transform=turn(g,open[g]);
    close(point.clone().applyMatrix4(transform).distanceTo(point),0);
    const a=(g===cups?effective:open[g])*angle*Math.PI/180;
    const expected=point.clone().add(V(-.18*Math.cos(a),0,.18*Math.sin(a)));
    close(probe.clone().applyMatrix4(transform).distanceTo(expected),0);
  }
  const dz=V(stroke*.001*open[drawer],0,0);
  close(new THREE.Vector3().applyMatrix4(turn(drawer,open[drawer])).distanceTo(dz),0);
}
function settle(speed=.18) {
  for(let n=0;n<200;n++) {
    const changed=advanceDoors(speed);
    verify();
    if(!changed)return;
  }
  assert.fail('Motion did not settle');
}
for(const k of ['consolebox','consolecups','consoledrive','gpstap','roomcenter','roomrear']){
  inspectView(k); verify();
  assert.equal(open[tray],+(k==='consolebox'));
  assert.equal(open[drawer],+(k==='consolecups'));
}
stopInspect();
for(const k of ['roofshade','roofcassette','roofguide','roofmotor','roofdrains','roofgutter']){
  inspectView(k); verify();
  assert.equal(open[shade],+(k==='roofshade'),k);
  const visible=api.inspectionViews[k][4];
  const exemplars={roofshade:'sunshade',roofcassette:'housing',roofguide:'drive cable',roofmotor:'drive gear',
    roofdrains:'drain hose, rear',roofgutter:'guide rail stopper'};
  assert(visible({d:{part:'Sliding roof '+exemplars[k],side:'left'}}),k);
}
stopInspect(); push(shade); settle();
assert.equal(open[shade],1);
push(cups); settle();
assert.deepEqual(moving.map(g=>open[g]),[1,0,1,0]);
push(tray); settle();
assert.deepEqual(moving.map(g=>open[g]),[1,1,0,0]);
push(lid); settle();
assert.deepEqual(moving.map(g=>open[g]),[0,0,0,0]);
// Interrupt strokes at repeatable partial positions, including reduced motion.
for(let n=1;n<=800;n++){
  if(n%3===0) push(moving[((n*12347)^Math.floor(n/19))&3]);
  if(n%7===0)push(shade);
  advanceDoors(n%47===0?1:.14);
  verify();
}
setOpen(lid,true);setOpen(drawer,true);setOpen(shade,true);settle(1);
assert.equal(open[shade],0);
assert.deepEqual(moving.map(g=>open[g]),[0,0,0,0]);
console.log('Console and roof shade motion passed ('+(source?'source':'export')+'), 12 views and 800 interruption frames.');
