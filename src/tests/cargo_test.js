// Run in a fresh _t.html after both GLBs have been loaded.
// Exercise node transforms on the production viewer, including parent groups.
(() => {
  const {inspectView,parts,goal,open,advanceDoors,place}=window.T;
  function check(v,...m){if(!v)throw Error('Cargo test failed '+m.join(' '));}
  const part=(name,side)=>{
    const matches=parts.filter(p=>p.d.part===name&&(!side||side===p.d.side));
    check(matches.length===1,name,side,'count',matches.length);return matches[0];
  };
  const matrix=p=>{p.o.updateWorldMatrix(true,false);return p.o.matrixWorld.clone();};
  const center=p=>p.home.clone().setFromMatrixPosition(matrix(p));
  const snapshot=()=>new Map(parts.map(p=>[p,matrix(p)]));
  function same(m,n){return m.elements.every((x,i)=>Math.abs(x-n.elements[i])<1e-8);}
  const compare=(m,n)=>{for(const [p,k] of m)check(same(k,n.get(p)),p.d.part,p.d.side,'moved after return');};
  const hit=name=>[...document.querySelectorAll('#open button')].find(b=>b.textContent===name).click();
  inspectView('tail');
  const closed=snapshot();
  const upper=['Rear wiper','Rear wiper motor and link','Back door upper wire','Connector BH1','Connector BH2','Rear washer hose, hatch','Rear washer nozzle',
          'Pillar No.1 wire, hatch section','Television camera (rear)','High mounted stop light'].map(n=>part(n));
  const lower=['Rear license plate and holder','Back door lower wire','Tail gate key cylinder','Tail gate trim panel','Upper back door striker'].map(n=>part(n));
  const stat=['Connector BQ2','Rear washer hose, body','Pillar No.1 wire','Back door lower wire, body section'].map(n=>part(n));
  for(const s of ['left','right']){
    upper.push(part('License plate light',s));
    lower.push(part('Rear combination light, tail gate',s),part('Tail gate lock cable',s));
    stat.push(part('Rear combination light, body',s),part('Rear turn signal bulb (7440)',s),part('Back-up bulb (921)',s));
  }
  hit('Tail gate');
  check(goal.Hatch===1&&goal['Tail gate']===1,'opening order');
  advanceDoors(.4); place();
  check(open.Hatch>0&&open['Tail gate']===0,'lower opened first');
  for(let j=0;j<26;j++)advanceDoors(.6);
  place();
  check(open.Hatch===1&&open['Tail gate']===1,'did not open');
  for(const [list,g] of [[upper,'Hatch'],[lower,'Tail gate']])for(const p of list){
    check(p.d.grp===g,p.d.part,'on incorrect leaf');
    check(!same(matrix(p),closed.get(p)),p.d.part,'did not move');
  }
  for(const p of stat)check(same(matrix(p),closed.get(p)),p.d.part,'moved with door');
  for(const name of ['Hatch wiring bellows','Tail gate wiring bellows','Rear washer hose, joint']){
    const p=part(name),[a,b]=p.strut;
    const moved=b.clone().applyMatrix4(p.w.matrix);
    const ref=p.d.on==='Hatch'?upper[0]:lower[0];
    check(a.distanceTo(a.clone().applyMatrix4(p.w.matrix))<1e-6,name,'moved body attachment');
    check(moved.distanceTo(b.clone().applyMatrix4(ref.o.parent.matrix))<1e-6,name,'detached at door');
  }
  hit('Hatch');
  check(!goal.Hatch&&!goal['Tail gate'],'closing order');
  advanceDoors(.4);place();
  check(open.Hatch===1&&open['Tail gate']<1,'hatch closed first');
  for(let j=0;j<28;j++)advanceDoors(.6);
  place();compare(closed,snapshot());
  for(let i=0;i<3;i++){
    inspectView('gateopen');check(open.Hatch===1&&open['Tail gate']===1,'preset');
    inspectView('cargo');
    for(const p of [...upper,...lower])check(!p.o.visible,p.d.part,'visible in cargo view');
    inspectView('seatfold');
    for(const s of ['left','right']){
      const p=part('Rear No.2 seat back',s);
      check(p.o.visible&&center(p).y<1.22,'seatback not folded',s);
    }
    inspectView('stowed');
    for(const [s,k] of [['left',1],['right',-1]]){
      const p=part('Rear No.2 seat cushion',s);
      check(k*center(p).x>.30&&center(p).y>1.05&&center(p).z<-3.19&&Math.abs(matrix(p).elements[5])<p.o.scale.y*.3,'seat not stowed',s,center(p).toArray(),p.home.toArray());
      const b=part('Rear No.2 seat outer leg',s);
      check(same(matrix(b),closed.get(b)),'moving outboard floor anchor',s);
    }
    inspectView('emptycargo');
    check(!part('Rear No.2 seat cushion','left').o.visible,'seat still present');
    check(part('Rear No.2 seat hook covers','right').o.visible,'missing caps');
    inspectView('tail');
    compare(closed,snapshot());
  }
  for(let pass=0;pass<2;pass++){
    inspectView('row2legs');
    const hook=part('Rear No.1 seat floor striker');
    inspectView('row2up');
    check(same(matrix(hook),closed.get(hook)),'floor hooks moved');
    for(const [side,inner,outer] of [['left',-.044,.519],['right',-.148,null]]){
      const c=part('Rear No.1 seat cushion',side);
      const h=part('Rear No.1 seat hinge',side);
      check(same(matrix(h),closed.get(h)),'hinge moved',side);
      check(Math.abs(matrix(c).elements[5])<c.o.scale.y*.02,'cushion angle',side);
      for(const [id,y] of [['inner',inner],['outer',outer]]){
        if(outer===null && id==='outer'){
          check(!parts.some(p=>p.d.side===side && p.d.part==='Rear No.1 seat hook cover outer'),'extra right cover');
          continue;
        }
        const p=part('Rear No.1 seat hook cover '+id,side),q=center(p);
        check(p.o.visible&&Math.abs(q.x-y)<.01&&Math.abs(q.z+2.420)<.01&&Math.abs(q.y-.714)<.012,
              'hook cover position',side,id,q.toArray());
      }
    }
    inspectView('row2bolts');
    check(!part('Rear No.1 seat leg cover','left').o.visible,'leg cover in bolt view');
    inspectView('tail');
    compare(closed,snapshot());
  }
  hit('Hood');
  for(let j=0;j<27;j++)advanceDoors(.6);
  place();
  const hoodLeaves=['Hood inner panel','Washer nozzles','Windshield washer hose, hood','Hood latch loop'].map(n=>part(n));
  const engineBay=['Windshield washer hose, supply','Hood release cable','Hood lock','Windshield washer jar','Windshield wiper link'].map(n=>part(n));
  for(const side of ['left','right']){
    hoodLeaves.push(part('Hood hinge leaf',side)); engineBay.push(part('Hood hinge',side));
  }
  check(open.Hood===1,'hood failed to open');
  for(const p of hoodLeaves)check(p.d.grp==='Hood'&&!same(matrix(p),closed.get(p)),p.d.part,'did not follow hood');
  for(const p of engineBay)check(!p.d.grp&&same(matrix(p),closed.get(p)),p.d.part,'moved with hood');
  hit('Hood');
  for(let j=0;j<27;j++)advanceDoors(.6);
  place();
  compare(closed,snapshot());
  inspectView('');
  console.log('Cargo OK. Checked',upper.length,'upper,',lower.length,'lower,',stat.length,'fixed and all',parts.length,'transforms.');
})();
