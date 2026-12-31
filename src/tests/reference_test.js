// Run in viewer/_t.html after both model stages have loaded.
(() => {
  const t=window.T, c=t.R.domElement, $=id=>document.getElementById(id);
  const check=(ok,why)=>{if(!ok)throw Error('Reference points. '+why)};
  const settle=()=>{ t.place(); t.show(); t.cam.updateMatrixWorld(true); t.scene.updateMatrixWorld(true); };
  const panel=t.ptG, sites=panel.children, points=()=>sites.filter(m=>panel.visible && m.visible);
  const world=m=>m.getWorldPosition(new t.THREE.Vector3());
  const screen=m=>{
    const p=world(m).project(t.cam), r=c.getBoundingClientRect();
    check(r.width>20 && r.height>20,'canvas is hidden');
    check(Math.abs(p.x)<1 && Math.abs(p.y)<1 && p.z<1,'point outside '+m.userData.pt);
    return {clientX:r.left+(1+p.x)*r.width/2,clientY:r.top+(1-p.y)*r.height/2};
  };
  function tap(m,kind='mouse'){
    for(const name of ['pointerdown','pointerup']){
      c.dispatchEvent(new window.PointerEvent(name,{...screen(m),pointerId:2,pointerType:kind,
        isPrimary:true,button:0,buttons:name==='pointerdown'?1:0,bubbles:true,cancelable:true}));
    }
    settle();
  }
  t.wholeTruck(); t.closeUp('baymarks'); settle();
  check(sites.length===115 && points().length===12,'scope');
  check(new Set(sites.map(m=>m.position.toArray().map(n=>Math.round(n*1e4)).join(','))).size===sites.length,'duplicate coordinates');
  for(const m of sites){
    const d=m.userData.pt;
    check(!/ [LR] [LR]$/.test(d),d);
    if(m.position.x)check(d.endsWith(m.position.x<0?' R':' L'),d);
  }
  const note=()=>$('note').textContent;
  for(const m of points()){
    check(m.userData.pt.startsWith('Engine bay: DI-3 '),'bay only');
    tap(m);
    check(note().includes(m.userData.pt),m.userData.pt+' → '+note());
  }
  const get=label=>points().find(m=>m.userData.pt.endsWith(label));
  const a=get('Front fender nut, front L'),b=get('Front fender nut, front R');
  tap(a,'touch');check(note().includes('ahead of')&&note().includes('left of center'),note());
  tap(get('Cowl top center mark'));check(note().includes('on the centerline'),note());
  $('tMeas').click();$('meas').click();tap(a);tap(b,'touch');
  const width=Math.round(world(a).distanceTo(world(b))*1000);
  check(width===1556 && note().startsWith(width+' mm in a straight line.'),note());
  $('mpts').click(); check(points().length===115,'all markers');
  $('baypts').click();check(points().length===12,'bay markers');
  $('mdone').click();check(!points().length && $('meas').getAttribute('aria-pressed')==='false','stop');
  t.closeUp('baymarks');settle();t.closeUp('engineprofile');settle();
  check(!points().length,'markers left when changing view');
  t.wholeTruck();
  console.log('Reference points passed. 115 distinct markers, 12 engine bay picks and a 1556 mm span.');
})();