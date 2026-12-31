// Run after loading viewer/_t.html. Test the actual scene matrices and
// the installed motion data, including movement while a job is reversed.
(() => {
  const T=window.T, {THREE,find,installMM:off}=T;
  const verify=(ok,...s)=>{if(!ok)throw new Error('Powertrain check failed '+s.join(' '));};
  const part=n=>{const p=find(n);verify(p.length===1,'not a single part',n,p.length);return p[0]};
  const v=(x,y,z)=>new THREE.Vector3(y*.001,z*.001,-x*.001);
  const close=(a,b,...s)=>verify(a.distanceTo(b)<1e-6,...s,'drift, mm',a.distanceTo(b)*1000);
  const anchor=(n,p)=>{
    const {o,q0,home}=part(n);
    verify(q0 && o.quaternion,'stationary actor',n);
    const a=p.clone().sub(home).applyQuaternion(q0.clone().invert()).applyQuaternion(o.quaternion).add(o.position);
    close(a,p,n);
  };
  T.wholeTruck(); T.unspin(); T.place();
  const root=v(243+off.trans,0,660);
  verify(off.engine===off.trans && off.transfer===off.trans,'case origins');
  const ring=v(1153+off.transfer,-190,542);
  const fj=v(250,-190,480).addScaledVector(v(210,0,54).normalize(),.083);
  const ft=v(853+off.front,-190,542), rt=v(1323+off.rear,-190,542), rj=v(2561,-100,382);
  for(let spin=10;spin<=360;spin+=10){
    for(const [front,first,last] of [[true,fj,ft],[false,rt,rj]]) {
      T.driveProp(front,spin);T.place();
      const name=(front?'Front':'Rear')+' propeller shaft';
      for(const [end,c] of [['front',first],['rear',last]]){
        anchor(name,c);
        anchor(name+' flange yoke, '+end,c);
        anchor(name+' spider, '+end,c);
      }
      anchor((front?'Front':'Rear')+' differential drive pinion',front?first:last);
    }
  }
  T.unspin();T.place();
  T.driveTo(525);
  for(let k=1;k<=2;k++)anchor('Center differential pinion '+k,ring);
  T.unspin();T.place();
  for (const gear of ['P','R','D1','D2','D3','D4','D5']) {
    T.gearTo(623,T.TS[gear]);
    for(const n of ['Drive plate and ring gear','Torque converter','Input shaft and clutch drum',
                    'Front planetary carrier','Rear carrier and output shaft'])anchor(n,root);
    anchor('Parking lock pawl',v(877.022+off.trans,-66,563.764));
    const direction=v(-1,0,.03498/.99939).normalize();
    for(const group of Object.values(T.TG.PL))for(const [n,,c] of group){
      const a=v(...c).sub(root);
      const {o,q0,home}=part(n), b=v(...c).sub(home).applyQuaternion(q0.clone().invert())
                  .applyQuaternion(o.quaternion).add(o.position).sub(root);
      verify(Math.abs(a.dot(direction)-b.dot(direction))<1e-6 &&
             Math.abs(a.length()-b.length())<1e-6,'orbit',n,gear);
    }
  }
  T.unspin(); T.place(); T.throttlePose(true); T.place();
  anchor('Throttle valve',v(-280+off.engine,0,1054)); T.throttlePose(false);
  T.acisPose(67); anchor('Intake air control valves (ACIS)',v(218+off.engine,0,1077));
  T.acisPose(0); T.unspin(); T.place();
  const shaft=part('Rear propeller shaft');
  verify(shaft.bend,'sliding tube unavailable');
  for(let h=-1;h<1.01;h+=.125){
    T.poseHeight(h);
    for(const [end,c] of [['front',rt],['rear',rj]]){
      const pressed=T.bent(shaft,c);
      const parent=part('Rear propeller shaft spider, '+end).o.parent.matrix;
      close(pressed,c.clone().applyMatrix4(parent),'suspension',end,h);
    }
  }
  T.poseHeight(0);
  const counts={'Automatic transmission (A750F)':10,'Torque converter':6,
    'Drive plate and ring gear':8,'Transmission mount':4,'Transfer case (HF2A)':6,
    'Transfer rear extension housing':9,'Front propeller shaft':8,'Rear propeller shaft':8,
    'Starter motor':3,'Fan pulley':4,'Fluid coupling':4,'V-bank cover':4,
    'Air switching valve L':2,'Air switching valve R':2};
  for (const [name,need] of Object.entries(counts)){
    const f=T.fastOf(part(name));verify(f.l.length===need,'marker count',name,f.l.length,need);
  }
  let i=0;
  for(const [name,pair] of [['Oil filter','Oil filter service cover'],['Oil pan drain plug','Engine under cover No.3']]){
    const p=part(name);
    verify(p.d.first.includes(pair),'service door',name,p.d.first);
    if(!i++){
      const path=off.filter;
      for(const [j,d] of p.route.marks.entries())close(T.trav(p,d),v(...path[j]),'path mark',j);
      const list=T.VW.eng.J['Change the oil and the filter']();
      const xyz=list.find(step=>step.m?.[name]).m[name];
      p.mv=v(...xyz).multiplyScalar(1000);
      for(const way of [1,0,1,0]) {
        p.mv=way?v(...xyz).multiplyScalar(1000):null;
        const frames=way?47:36;
        for(let j=0;j<frames;j++) {
          T.slide(.19);
          close(p.mc||new THREE.Vector3(),T.trav(p,p.progress||0),'animated service path',way,j);
        }
      }
      T.slide(1);T.slide(1);
      verify(!p.mc&&!p.mv,'reset oil service position');
    }
  }
  T.wholeTruck();
  console.log('Powertrain viewer passed. 36 shaft angles, 17 suspension poses, seven ranges, throttle and ACIS, fastener sets and oil service.');
})();
