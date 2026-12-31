// Run from repository root after sync_wires.py. Uses the viewer's
// bundled THREE code to test the actual generated tubes without a GPU.
//   node src/tests/wire_routes.cjs
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const THREE = require(path.resolve('viewer/vendor/three/build/three.core.js'));
const page = name => fs.readFileSync('src/page/'+name,'utf8');
const code = [
  page('shell.html').match(/const V = [^;]*;/)[0],
  "const $=()=>({hidden:true}),draw=()=>{}, labelsNow=()=>{}, car=new THREE.Group(), scene=new THREE.Scene(); let SY='';",
  page('wir.txt').replace('@@WIR@@',page('wir_lines.json')),
  page('pins.txt').replace('@@PINS@@',page('connectors.json')).replace('@@HOUSINGS@@',page('housing_refs.json')),
  page('fuse.txt').split('function fuseLinks')[0].replace('@@FUSES@@',page('fuses.json')),
  "return {WIR,WC,PIN,WPL,fuseIds,pinLinks,wireChanges,wireKey,wireCode,wireRefs,wireSections,wireRuns,wplaces,wway,wadj,wireGates,make(s,c,i){SY=s;wc=c;ww=i;wire3d();return WG},wireOff};"
];
const {WIR,WC,PIN,WPL,fuseIds,pinLinks,wireChanges,wireKey,wireCode,wireRefs,wireSections,
       wireRuns,wplaces,wway,wadj,wireGates,make,wireOff}=Function('THREE',code.join('\n'))(THREE);
// Check the installed locations on both ends of all edges, including
// branches which are not currently highlighted by a diagnostic circuit.
// The viewer rounds to 1 mm and converts (+aft,+left,+up) to scene axes.
const places=JSON.parse(page('places.json'));
for(const [a,edges] of Object.entries(wadj)){
  const [x,y,z]=places[a],end=new THREE.Vector3(y,z,-x).multiplyScalar(.001);
  for(const [b,,p] of edges)
    assert(p[0].distanceTo(end)<.0009,a+' misplaced at start of '+a+' to '+b);
}
const jobs=new Set(),rows=new Map(),matches=new Set(),terminalColors=new Map();
let wires=0,transitions=0,meshes=0,separated=0;
function validate(g,id){
  assert(g.children.length,id+' empty');
  for(const m of g.children){
    const {position,color}=m.geometry.attributes;
    assert(position.count>0 && position.array.every(Number.isFinite),id+' invalid vertex');
    if(color)assert(color.count===position.count && color.array.every(Number.isFinite),id+' invalid color');
    meshes++;
  }
}
function route(w){
  const via=wplaces(w),out=[via[0]],id=wireKey(w);
  for(let i=1;i<via.length;i++){
    const path=wway(via[i-1],via[i]);
    assert(path.length,id+' missing path to '+via[i]);
    for(const [n] of path){
      assert(!wireGates.has(n)||n===via[i],id+' unexpected plug '+n);
      out.push(n);
    }
  }
  return out;
}
for(const [sys,list] of Object.entries(WIR))for(const [key,c] of Object.entries(list)){
  if(jobs.has(c))continue;
  jobs.add(c);
  validate(make(sys,key,-1),sys+'.'+key);
  for(const [i,w] of c.l.entries()){
    const id=wireKey(w),section=wireSections(w),path=route(w),{runs,missing}=wireRuns(w);
    // The selected trace can separate overlapping colors. Both ends
    // of every run must stay exactly at the original loom locations.
    const single=wireRuns(w,true);
    assert.equal(single.missing,false,id+' selected routing');
    const seat=new THREE.Vector3(.675,1.014,.120);
    if(runs.length && path[0]==='RB')assert(runs[0].P[0].distanceTo(seat)<.008,id+' relay block departure');
    if(runs.length && path.at(-1)==='RB')assert(runs.at(-1).P.at(-1).distanceTo(seat)<.008,id+' relay block arrival');
    assert.equal(single.runs.length,runs.length,id+' run count');
    let shifted=false;
    for(const [n,r] of single.runs.entries()){
      const p=runs[n].P;
      assert(p[0].equals(r.P[0]) && p.at(-1).equals(r.P.at(-1)),id+' shifted terminal');
      assert(r.width.length===r.P.length && r.R.length===r.P.length,id+' offset lengths');
      assert(r.width.every(x=>x>=.00749 && x<=.01251),id+' bad radius');
      if(r.width.some(x=>x<.01249))shifted=true;
    }
    if(shifted){
      assert(wireCode(w).includes(' → '),id+' offset on single color');
      separated++;
    }
    for(const [ix,p] of path.entries()){
      if(!/^(?:BD[234]|BF[234]|BL[1345]|BW1|IP3|Ia[234]|Ib1|Ic2|Ig1|Id[13]|IX[12]|IU[1-4]|IM2|If1|IN2|IW3|Id4|IF2|Ii1|Ij1|IQ2|IA2|ID[345]|IV[34]|II[345]|IH2|IC2|IY2|BS1|BT1|BA[34]|BC[34])$/.test(p))continue;
      assert(ix>0 && ix+1<path.length && path[ix-1]!==path[ix+1],id+' returned through same side of '+p);
    }
    assert(!missing,id+' incomplete');
    assert(path.every(Boolean),id+' missing node');
    assert(runs.length || path.length===1 && ['RB','RB8'].includes(path[0]),id+' no visual path');
    for(const {ref,other,color,bus,via} of section){
      if(color)assert(color.split('-').every(c=>WC[c]),id+' unknown color '+color);
      if(bus)assert(via[0]===via.at(-1)||[via[0],via.at(-1)].sort().join('/')==='JC25/JC26'||/^J[567]D?$/.test(via[0])&&via[0].slice(0,2)===via.at(-1).slice(0,2),id+' hidden wire '+ref+' '+other);
    }
    for(const ref of wireRefs(w)){
      const [code,n]=ref.split('-');
      if(!n||!PIN[code])continue;
      assert(PIN[code].some(p=>p.slice(2).some(face=>face.some(t=>String(t[0])===n))),id+' bad pin '+ref);
      assert(pinLinks.get(ref)?.some(t=>t.w===w),id+' missing pin link '+ref);
      const colors=wireCode(w,ref).split(' → ').sort().join(' ');
      if(terminalColors.has(ref))assert.equal(colors,terminalColors.get(ref),ref+' inconsistent colors');
      else terminalColors.set(ref,colors);
    }
    if(wireChanges[id]){
      matches.add(id);
      assert(wireCode(w).includes(' → '),id+' missing change');
      for(const k of Object.keys(wireChanges[id])){
        if(k)assert(section.some(g=>g.ref===k),id+' absent anchor '+k);
      }
      transitions++;
    }
    validate(make(sys,key,i),id);
    rows.set(id,{path,w});
    wires++;
  }
}
wireOff();
assert.equal(matches.size,Object.keys(wireChanges).length,'obsolete color rule');
assert.equal(WIR.ahc.dlc,WIR.ign.dlc);
assert.equal(WIR.brk.dlc,WIR.ign.dlc);
const row=id=>{assert(rows.has(id),'missing '+id);return rows.get(id)};
function through(id,...nodes){
  const {path}=row(id);let j=0;
  for(const n of path)if(n===nodes[j])j++;
  assert.equal(j,nodes.length,id+' expected '+nodes.join(' ')+' in '+path.join(' '));
}
for(const [pin,n,color] of [[6,3,'R'],[4,4,'Y'],[21,6,'BR']]){
  const id='BD:B9-'+pin+'>LCS:A31-'+n;
  through(id,...(pin===4?['JC28']:[]),'DGD','IU3','IPG','DR','IM2','A31');
  assert.equal(wireCode(row(id).w),color+' → SB → '+color,id+' color and pin assignment');
}
through('BD:B9-3>LSW:C16-12','II5','CC','COL16');
through('LSW:C16-16>G2:II','COL16','CC','II3','JC3','JR');
const declaredJoints=["J1","J3","J4","J6","J8","J11","J12","J14","J17","J18","J19","J20","J21","J25","J26","J27","J28","Ia2","Ib1","IP3","Ia3","Ia4","Ic2","Id1","Id3"];
for(const plug of declaredJoints){
  const expected=(/^(J18|J19)$/.test(plug)?'JC18':/^(J20|J21)$/.test(plug)?'JC20':plug.replace(/^J/,'JC'));
  assert.equal(WPL[plug],expected,plug+' mapped to another branch');
  assert(PIN[plug]?.length,plug+' missing face');
}
for(const {w} of rows.values()){
  for(const {ref,other,bus} of wireSections(w)){
    if(!other)continue;
    const pair=[ref,other].map(p=>p.split('-')[0]).sort().join('/');
    if(['J18/J19','J20/J21','J28/J28'].includes(pair))assert(bus,pair+' external strap');
  }
}
through('CI:C28-1>LR:C5-9','DLB','Ia3','DJ','Ia4','DLB');
through('JR:GAUGE2-10A>NS:P1-2','DJ','Ia4','DLB','IN2');
through('QG:G4-6>MD:M6-11','DLB','Ic2','DLC');
through('EN:E5-23>QP:L5-4','JC17','IN2','DRC','Id1','DRB','ID4');
through('EN:E8-30>ME:C13-11','DRC','Id3','DRB');
through('IG:I18-6>C1:I1-1','JC4','Ia4','IN2','JC27','coil1');
through('QG:G4-7>DL:D7-7','DRT','JC28','DRT','J4C');
function color(id,ref,expected){assert.equal(wireCode(row(id).w,ref),expected,id+' '+ref)}
assert.deepEqual(fuseIds(row('JL:OBD-2-7.5A>DL:D7-16').w),[45]);
assert.deepEqual(row('CL:A5-1>AP:A47-21').w.k,['6D-25','6B-10']);
assert.deepEqual(row('RA:A32-15>RX:R25-3').w.k,['BL4-1','BD3-19']);
through('RA:A32-15>RX:R25-3','RAM','RQ','BL','BL4','BLf','BLr','BFr','BD3','BF45','RHT');
through('G4:BM>QP:L5-6','BM','BMs','BF45','JC22','J22','BD3','BFr','CPMC');
through('G7:BK>RA:A32-22','BK','Qcam','RQ','JC25','RQ','RAM');
through('E:S22-9>D4:D32-4','KL','IDU','ID5','ID','SI');
through('E:S21-1>HB:H15-1','IDU','ID3','ID','SI');
through('EN:E9-5>QP:L5-8','IDU','ID4','ID','SI');
through('SK:A42-18>S3:A35-1','KL','IA2','ID','SI');
through('JL:EFI2>QP:L5-9','JL','ID','SI');
through('AP:A46-10>RA:A32-18','JR','IVU','IV4','IV','RSI');
through('JR:ECU-B2-10A>RA:A32-1','JR','IV','RSI');
through('AR:2>PU:A49-2','RB','EL','GL','ERB','GR','ER','PM');
through('SK:A42-11>DL:D7-13','SE','ERB','J7D','J7','DL');
through('SY:3>ST:S1-1','RB','ED1','ECin','STA');
through('BT:+>SBAT:S2-1','BPOS','STB');
// PS 1, F15–18 use the No.2 loom. F19 is the output lug.
through('FL:F19-1>AL:G2-1','FL19','ALF','ALT','AG2');
through('FL:F15-1>F5:in','LF15','FB','RB');
through('FL:F16-1>JL:AHC-B','LF16','FB','RB','GL','GLI','JL');
through('FL:F17-1>JR:RH-SEAT-30A','LF17','FB','RB','GL','ERB','GR','GRI','JR');
through('FL:F18-1>HX:5','LF18','FB','RB');
// CM 2. Sender circuits run on the upper IP loom to 2Q,
// then via 2K, floor No.1, BB1 and the fuel tank wire.
for(const [end,start,p,q,j,col] of [[2,4,63,19,5,'Y-B'],[1,6,62,21,1,'Y-R'],[3,2,61,13,6,'Y-G']]){
  const id='ME:C15-'+start+'>FSN:F12-'+end;
  through(id,'C15','MTR','MT','IPQL','2Q','JL','SI','SO','BC1','FPC');
  assert.deepEqual(row(id).w.k,['2Q-'+p,'2K-'+q,'BB1-'+j]);
  color(id,'2Q-'+p,'SB');
  color(id,'2K-'+q,col);
  color(id,'F12-'+end,col);
}
for(const [id,{w,path}] of rows){
  const a=w.a==='ME',e=w.b==='ME';
  if(!a&&!e)continue;
  const code=(a?w.p:w.e).split('-')[0];
  assert.equal(path.at(a?0:-1),code,id+' meter port');
  assert.equal(path.at(a?1:-2),/^C1[23]$/.test(code)?'MTL':'MTR',id+' meter pair');
}
through('CL:A5-1>AP:A47-21','CMC','J6D','J6','ACP');
through('G1:IF>DL:D7-4','IN1','JL','DL');
through('G2:II>CK:D1-3','INR','JR','CK');
through('EN:E6-34>TO:V3-1','EBin','ETP','ETV','SPP');
through('CD:D4-2>SK:A43-3','ETD','ETV','ETP','EBin','EU','JR','ERB','SE');
through('EN:E6-10>TX:E1-15','EG','HR0','EBin','EB2','EBout','E1P');
through('G6:ED>VS:V2-2','ED','EBin','EB1','EBout','TH1','TH2','TH3','VSS');
through('E:S21-12>TR:D5-1','EB1','EBout','TH1','TH2','TH3','SWL');
through('EN:E6-2>O1:A50-1','EGI','EG','HR0','HL0','o11');
through('EN:E6-1>O3:A51-1','EGI','EG','HR0','o21');
through('JL:EFI2>O2:H6-2','EU','EBin','EB3','EBout','o12');
through('JL:EFI2>O4:H12-2','EU','EBin','o22');
for(const w of WIR.air.rctl.l){
  assert.equal(route(w).includes('BW1'),false,'R8/R34 should not cross BW1');
  assert.equal(w.k.some(k=>k.startsWith('BW1-')),false,'extra BW1 reference');
}
color('G6:ED>DL:D7-5',null,'BR → SB → BR');
color('G6:ED>DL:D7-5','IX1-9','BR → SB');
color('G6:ED>DL:D7-5','3Q-53','SB');
color('G6:ED>DL:D7-5','D7-5','BR');
color('LUSL:L3-1>LUML:P26-1','P26-1','L-W');
color('JL:EFI2>O2:H6-2','H6-2','B-Y');
color('SHTL:S3-2>RHE:R6-3','IU1-13','W-G → SB');
color('SHTR:S4-2>RHE:R6-3','R6-3','W-R');
color('JR:ECU-IG2-10A>RY:R17-3','BW1-1','B-W → R-L');
assert.deepEqual(fuseIds(row('JL:ECU-IG1-10A>TP:T25-1').w),[40]);
assert.deepEqual(fuseIds(row('JL:GAUGE1-10A>ME:C15-11').w),[39]);
assert.deepEqual(fuseIds(row('JR:MET-7.5A>ME:C12-10').w),[63]);
assert.deepEqual(fuseIds(row('JR:ECU-B2-10A>ME:C15-12').w),[51]);
through('TP:T26-3>TLA:T30-1','TP26','DGR','JL','Ii1','DML','FDL','T30');
through('TP:T26-2>TRA:T31-1','TP26','DGR','JR','Ij1','DMR','FDR','T31');
through('TP:T25-8>TSET:T27-3','TP25','Id4','DGD','IU1','IPG','IF2','IPC','T27');
through('TP:T25-7>TSEL:T28-2','TP25','Id4','DGD','IU1','IPG','IQ2','T28');
through('SHTL:S3-2>RHE:R6-3','DGD','IU1','IPG','JC6','IF2','IPC','RHE');
through('E:S20-11>ME:C13-4','DGD','IU2','IPG');
through('SK:A43-6>ME:C13-15','DGD','IU4','IPG');
through('EN:E5-24>C1:I1-2','EH','If1','EHI','EGI');
color('TP:T25-8>TSET:T27-3',null,'G-W → SB → G-W');
color('TP:T25-7>TSEL:T28-2','IQ2-4','SB → G');
color('TP:T25-5>ME:C13-13','3Q-24','SB');
color('TP:T25-3>ME:C15-16','J14-B','SB');
const cam=WIR.trn.camera;
assert.equal(cam.l.length,30);
assert.equal(cam.c.length,15);
for(const code of ['A57-1','A57-2','A57-3','A57-4','T21-39','T22-8','Ig1-12','BH1-8','T20-4'])assert(pinLinks.get(code)?.length,code+' missing circuit');
for(const id of ['JR:RADIO-10A>VCU:T22-1','JL:ACC-7.5A>VCU:T22-5','NS:P1-1>VCU:T21-27']) {
  assert(wireSections(row(id).w).some(g=>g.bus&&g.via[0]==='JC25'&&g.via.at(-1)==='JC26'),id+' missing bridge');
}
assert.deepEqual(fuseIds(row('JR:RADIO-10A>VCU:T22-1').w),[54]);
assert.deepEqual(fuseIds(row('JL:ACC-7.5A>VCU:T22-5').w),[31]);
assert.deepEqual(fuseIds(row('JR:ECU-IG2-10A>VCU:T22-2').w),[60]);
assert.deepEqual(fuseIds(row('JR:GAUGE2-10A>NS:P1-2').w),[62]);
through('E:S20-7>CV:C36-1','ID5','BF45','BD4','BFr','BF4','BI','RT','Bb2');
through('SK:A42-21>S4:A36-2','IA2','BF45','BD3','BFr','BF2','BI','RT','SRR');
through('EN:E9-22>QP:L5-3','ID4','BD3','BFr','CPMC');
through('JR:ECU-IG2-10A>RV:R15-1','RQ','BW1','ACvalve','RVL');
through('RA:A32-13>RY:R17-1','RAM','RQ','BW1','ACvalve','ACtop','RRL');
through('RA:A32-4>RP:R16-2','RAM','RQ','BW1','ACvalve','ACtop','RPT');
through('RA:A32-7>RE:R21-1','RAM','RQ','BW1','ACvalve','ACtop','RES2');
for(const {w,path} of rows.values()){
  if(w.e.startsWith('L5-'))assert(!path.includes('BI')&&!path.includes('RT'),wireKey(w)+' incorrect frame lead');
  if(w.k.some(n=>n.startsWith('BW1-')))assert(path.includes('BW1'),wireKey(w)+' missing cooler connection');
}
through('NS:P1-1>VCU:T21-27','NSW','IN2','DLB','Ia4','DJ','JL','BF45','BD2','BFr','BLr','BL1','BL','JC25','JC26','T21');
through('VCU:T21-20>VCM:T20-4','T21','STO','RSI','Qcam','BZ1','BLr','BFr','BY1','BH1','T20');
through('VCU:T21-9>MD:M6-28','T21','STO','Ig1','DRA','DC','DISP');
through('NAV:N3-6>VCU:T21-16','N3','AVb','T21');
color('VCM:T20-1>VCU:T21-39','T20-1','BR');
color('VCM:T20-1>VCU:T21-39','BZ1-1','BR');
for(const ref of ['BH1-8','BY1-2','T21-39'])color('VCM:T20-1>VCU:T21-39',ref,'');
color('VCU:T21-9>MD:M6-28',null,'');
color('T:T8-15>TM:T9-5','T9-5','');
through('T:T8-15>TM:T9-5','DJ','II3','CC','TM');
through('T:T8-13>TM:T9-3','DJ','II5','CC','TM');
through('JL:ECU-IG1-10A>SA:C17-1','J5','IH2','CC');
through('SK:A44-21>SA:C17-9','DJ','II3','CC');
color('JL:ACC-7.5A>VCU:T22-5',null,'SB → GR');
color('JL:ACC-7.5A>NAV:N2-18',null,'SB → GR');
for(const [k,count] of Object.entries({locks:19,actuators:20,courtesy:8,remote:4})){
  assert.equal(WIR.body[k].l.length,count,'body.'+k);
}
for(const code of ['IC2','IY2','BS1','BT1','BA3','BA4','BC3','BC4']){
  assert.equal(WPL[code],code,code+' modeled junction');
  assert(PIN[code]?.length,code+' missing connector');
}
through('JL:2I-2>DMS:P12-9','JL','2I','DML','P12');
through('BD:B7-24>DMS:P12-7','IC2','DML','P12');
through('BD:B7-10>LF1:D21-3','IC2','DML','BS1','D21');
through('DMS:P12-16>LF1:D21-4','P12','BS1','D21');
through('JL:2Q-10>DRS:D20-1','JL','JR','3J','DMR','D20');
through('BD:B7-30>RF1:D22-4','IY2','DMR','BT1','D22');
through('RF1:D22-1>G2:II','D22','BT1','DMR','3I','JR');
through('JL:2K-42>LR1:D23-3','BA3','DWL','D23');
through('LR1:D23-1>G4:BM','D23','DWL','BA4','J22','BM');
through('JL:2K-25>RR1:D24-4','BD4','BL5','BC4','DWR','D24');
through('JL:2G-3>RR1:D24-3','BC3','DWR','D24');
through('BD:B7-22>DKB:B3-3','JR','JL','BQ2','B3');
through('JL:2K-38>BST:B4-2','BP3','Pup','BH2','B4');
through('BD:B8-7>BHC:B2-2','ID4','J22','BP4','BH1','B2');
through('BD:B9-14>KYU:U1-2','JR','KSW','U1');
through('KYU:U1-1>G1:IF','U1','KSW','JR','JL');
through('JR:DOME-10A>DRC:D27-5','JR','3Q','IPQR','IPRx','IPQC','IPLx','IPQL','2Q','JL','BP4','D27tap','D27');
through('BD:B8-4>DRC:D27-2','ID4','BP4','D27tap','D27');
through('DRC:D27-1>G4:BM','D27','D27tap','BP4','J22','BM');
color('BD:B7-22>DKB:B3-3',null,'G-B → SB → G-B');
color('JL:2Q-9>DRS:D20-3','3I-7','G-W');
color('JR:DOME-10A>DRC:D27-5',null,'SB → L-Y');
for(const ref of ['P12-9','D18-3','D19-1','B3-2','U1-2','D20-1','D27-5','BP4-8',
      'BC4-13','BA3-9','B4-2','D16-1','B8-3','IC2-13','BT1-8'])assert(pinLinks.get(ref)?.length,ref+' lock circuit');
through('JL:2Q-10>DRS:D20-1','JL','2Q','IPQL','IPLx','IPQC','IPRx','IPQR','3Q','JR','3J','D20');
assert.deepEqual(fuseIds(row('JR:DOME-10A>DRC:D27-5').w),[55]);
assert.deepEqual(fuseIds(row('JR:P/W-FL-20A>DMS:P12-10').w),[57]);
for(const [id,{w,path}] of rows){
  for(const segment of wireSections(w)){
    if(segment.bus)continue;
    const shield=segment.color==='SB';
    for(const gate of ['2Q','3Q']){
      if(![segment.ref,segment.other].some(s=>s.startsWith(gate+'-'))||!segment.color)continue;
      assert(shield && segment.via.includes(gate),id+' missing sky blue integration lead at '+gate);
    }
    if(!shield)assert(!segment.via.some(p=>p==='IPLx'||p==='IPRx'),id+' assigned to integration wire');
  }
  if(path.includes('IPLx')&&path.includes('IPRx')){
    assert(path.includes('IPQC'),id+' missing upper integration run');
  }
}
// 2006 POS, CIL and ILL. Same offset housing, different fuses.
// The console feed and return go through different inline pairs.
assert.equal(WIR.body.woofer.l.length,4);
assert.equal(WIR.body.speakers.l.length,14);
for(const [a,b,c,d] of [[6,33,41,2],[15,34,42,4],[5,35,39,1],[14,36,40,3]]){
  const id='AUP:S6-'+a+'>SUBW:W4-'+d;
  through(id,'S6','IV4','ID4','JC22','W4');
  const wire=WIR.body.woofer.l.find(w=>w.p==='S6-'+a);
  assert.deepEqual([...wire.k],['IV4-'+b,'ID4-'+c]);
}
through('AUP:S6-2>NAV:N2-1','S6','N2');
through('NAV:N2-2>TWL:T13-2','N2','IV3','IC2','FDaudioL','T13');
through('AUP:S6-1>FSR:F9-1','S6','IV3','IY2','FDaudioR','F9');
through('AUP:S6-4>RSL:R19-1','S6','IV4','ID4','BA3','DWL','R19');
through('AUP:S6-3>RSR:R20-1','S6','BC3','DWR','R20');
for(const [src,join,dest,from,to] of [['3','3','1','R','B'],['10','2','2','W','Y']]){
  const id='AUP:S6-'+src+'>RSR:R20-'+dest;
  color(id,'S6-'+src,from);
  color(id,'BC3-'+join,from+' → '+to);
  color(id,'R20-'+dest,to);
}
assert.equal(WIR.body.sockets.l.length,8);
assert.equal(WIR.body.traylamp.l.length,4);
for(const [unit,id,ground] of [['POF','P4','G1:IF'],['POC','P5','G2:II'],['POL','P9','G4:BM'],['CIG','C10','G1:IF']]){
  const cig=id==='C10',key='JL:'+(cig?'CIG':'PWR-OUTLET')+'-15A>'+unit+':'+id+'-2';
  assert.deepEqual(fuseIds(row(key).w),[cig?30:29]);
  assert.equal(wireCode(row(key).w),cig?'GR':'G-R');
  assert.equal(wireCode(row(unit+':'+id+'-1>'+ground).w),'W-B');
}
through('JL:PWR-OUTLET-15A>POF:P4-2','JL','DRA','IGC','CigTap','P4');
through('CIG:C10-1>G1:IF','C10','JC11','JL','IN1');
through('JL:PWR-OUTLET-15A>POC:P5-2','JL','DJ','Ia2','DLB','CLA','IP3','CLB','P5');
through('POC:P5-1>G2:II','P5','CLB','IP3','CLA','IGC','Ib1','DRA','JR','INR');
through('JL:PWR-OUTLET-15A>POL:P9-2','BMs','P9Tap','P9');
through('POL:P9-1>G4:BM','P9','BMs','BM');
for(const key of ['JBC:4A-13>LRG:C11-2','JBC:4D-3>ALS:A29-1'])assert.equal(wireCode(row(key).w),'G');
for(const key of ['LRG:C11-1>JBC:4A-11','ALS:A29-2>JBC:4D-7'])assert.equal(wireCode(row(key).w),'W-G');
assert(separated>0 && separated<transitions,'expected overlapping and separate color transitions');
console.log(jobs.size+' circuits, '+wires+' rows, '+transitions+' multi-color paths, '+terminalColors.size+' terminal links, '+meshes+' meshes verified, '+separated+' selected leads separated.');
