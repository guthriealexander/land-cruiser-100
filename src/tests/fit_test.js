// Run in the assembled viewer test page with all meshes loaded.
// Check the compressed GLB at actual size, including the opening controls.
// These are regression samples, not dimensions of the Toyota hand tool.
(() => {
  const t=window.T, {Vector3,Box3,Raycaster}=t.THREE;
  const $=id=>document.getElementById(id);
  const check=(ok,why)=>{if(!ok)throw Error('Fit test. '+why)};
  const names = Object.keys(t.inspectionViews);
  for(const key of names) check(t.viewAt.has(key),'view missing from Browse '+key);
  for(const key of t.viewAt.keys()) check(Object.hasOwn(t.inspectionViews,key),'unknown view '+key);
  check(document.querySelectorAll('#ar button[data-view]').length===names.length,'duplicate Browse entry');
  const v=(x,y,z)=>new Vector3(y,z,-x).multiplyScalar(.001);
  function settle(){
    for(let n=0;n<8;n++)if(!t.advanceDoors(1))break;
    t.place();t.show();t.scene.updateMatrixWorld(true);
  }
  function clear(){
    t.wholeTruck();$('all').click();$('shutAll').click();settle();
  }
  function view(key) {
    check(t.viewAt.has(key),'not in Browse '+key);
    t.closeUp(key);settle();
    check(!$('here').hidden && $('hereh').textContent===t.inspectionViews[key][0],'missing title '+key);
  }
  function toggle(key) {
    const b=[...$('hereOpen').children].find(x=>x.dataset.key===key);
    check(b,'view lacks '+key);b.click();settle();
  }
  const along=(a,b,margin)=>{
    const box=new Box3().setFromPoints([a,b]).expandByScalar(margin);
    return t.parts.filter(p=>p.o.visible&&box.intersectsBox(new Box3().setFromObject(p.o)))
      .flatMap(p=>p.m.map(([mesh])=>mesh));
  };
  const first=(meshes,from,to)=>{
    const dir=to.clone().sub(from), far=dir.length();
    const hit=new Raycaster(from,dir.normalize(),0,far).intersectObjects(meshes,false)[0];
    return hit?.object.userData.p.d.part;
  };
  clear();
  {
    const lid='Spare wheel carrier lid', receiver='Spare tire carrier';
    const entry=v(3940.5,22,653.4),end=v(3503,0,487.2),dir=end.clone().sub(entry).normalize();
    const eye=entry.clone().addScaledVector(dir,-.052);
    const u=dir.clone().cross(v(0,1,0)).normalize(),w=dir.clone().cross(u);
    const target=end.clone().addScaledVector(dir,.064);
    const closed=()=>check(first(along(eye,target,.01),eye,target)===lid,'lid does not span the opening');
    closed();
    view('sparelid');
    const path=along(eye,target,.01);
    const hit=first(path,eye,target);
    check(hit===receiver,'center of hoist path reached '+hit);
    let samples=1;
    for(const r of [4,6.5,8,9])for(let a=0;a<32;a++){
      const offset=u.clone().multiplyScalar(.001*r*Math.cos(a*Math.PI/16))
                    .addScaledVector(w,.001*r*Math.sin(a*Math.PI/16));
      const obj=first(path,eye.clone().add(offset),end.clone().add(offset));
      check(!obj||obj===receiver,'opening blocked by '+obj+' at radius '+r+' angle '+a);
      samples++;
    }
    toggle('Spare tire access');closed();
    console.log('Bumper step. Lid seated before and after, '+samples+' tool paths checked.');
  }
  clear();
  {
    view('gateseal');
    const hatch=t.find('Hatch panel')[0],pose=hatch.o.matrixWorld.clone();
    check(!t.open.Hatch,'gates open at entry');
    toggle('Hatch');
    check(t.open.Hatch===1 && !t.open['Tail gate'] && !hatch.o.matrixWorld.equals(pose),'wrong gate moved');
    toggle('Hatch');
    check(hatch.o.matrixWorld.equals(pose),'hatch did not reseat');
  }
  clear();
  {
    view('rearcarrier');
    const casting=t.parts.filter(p=>/^(Rear axle housing$|Rear differential )/.test(p.d.part));
    check(casting.length===13,'missing differential parts '+casting.length);
    const rest=new Map(casting.map(p=>[p,p.o.position.clone()]));
    const change=k=>{
      const b=$('hereOpen').querySelector('[data-carrier]');
      check(b?.dataset.carrier===k,'missing shortcut for '+k);
      b.click();settle();
      check(t.here().a===k,'wrong view after '+k);
    };
    change('diffbench');
    let moved=0;
    for(const p of t.parts){
      const goes=/^Rear differential (?!filler|drain)/.test(p.d.part);
      check(!!p.cutMove===goes,'exploded offset '+p.d.part);
      if(!goes)continue;
      const d=p.o.position.clone().sub(rest.get(p));
      check(d.distanceTo(v(-425,0,0))<1e-6,'drift '+p.d.part);
      moved++;
    }
    check(moved===10,'shifted '+moved+' pieces');
    check(t.parts.filter(p=>p.o.visible).length===13,'wrong parts at flange');
    change('rearcarrier');
    for(const p of casting)check(rest.get(p).equals(p.o.position),'reseating '+p.d.part);
    check(!t.parts.some(p=>p.cutMove),'inspection offsets remained');
    const studs=t.FAST['Rear axle housing'].filter(q=>q[0]===4);
    const nuts=t.FAST['Rear differential carrier'].filter(q=>q[0]===2);
    check(studs.length===10 && nuts.length===10,'carrier nut or stud count');
    for(const [,x,y,z] of nuts){
      const fit=studs.filter(a=>Math.hypot(a[2]-y,a[3]-z)<.25);
      check(fit.length===1 && x<fit[0][1],'nut axis missed its stud');
    }
    check(nuts.filter(n=>n[1]<2770).length===2,'long stud positions');
    for(const part of casting){
      t.pick(part);
      check($('info').querySelector('a[href*="/UZJ100L/12374/chassis/4101"]'),'4101 missing on '+part.d.part);
      check($('info').querySelector('a[href$="/rear_axle_housing_differential.html"]'),'US list missing on '+part.d.part);
    }
    for(const p of t.parts.filter(p=>/^Rear axle (shaft|hub)$/.test(p.d.part))){
      t.pick(p);
      check($('info').querySelector('a[href$="/rear_axle_shaft_hub.html"]'),'shaft list on '+p.d.part);
    }
    t.pick(t.find('Rear axle housing')[0]);
    check($('info').textContent.includes('semi-floating'),'housing description');
    console.log('Rear axle. Checked '+casting.length+' housing and gear links plus both wheel ends.');
  }
  clear();t.pick(null);
})();