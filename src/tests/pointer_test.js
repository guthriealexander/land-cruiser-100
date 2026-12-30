// Run after loading the viewer test page. Send events to the WebGL canvas.
// Cover clicks, measurement and selection must use the same hit point.
(() => {
  const t=window.T,c=t.R.domElement,$=id=>document.getElementById(id);
  const assert=(x,why)=>{if(!x)throw Error('Canvas. '+why)};
  const settle=()=>{
    for(let k=0;k<8;k++)if(!t.advanceDoors(1))break;
    t.place();t.show();t.cam.updateMatrixWorld(true);t.scene.updateMatrixWorld(true);
  };
  const pose=k=>{t.closeUp(k);settle()};
  const rect=c.getBoundingClientRect();
  assert(rect.width>20&&rect.height>20,'canvas hidden');
  function point(x,y){return [rect.left+rect.width*x,rect.top+rect.height*y]}
  function event(name,[x,y],pointerType='mouse',id=1) {
    c.dispatchEvent(new PointerEvent(name,{pointerId:id,pointerType,isPrimary:true,button:0,
      buttons:name==='pointerdown'?1:0,clientX:x,clientY:y,bubbles:true,cancelable:true}));
  }
  function click(where,kind,id){
    event('pointerdown',where,kind,id);event('pointerup',where,kind,id);settle();
  }
  t.wholeTruck();$('all').click();$('shutAll').click();settle();
  pose('sparelid');
  const hole=point(.5,.5),lid='Spare wheel carrier lid',g='Spare tire access';
  const toggle=[...$('hereOpen').children].find(b=>b.dataset.key===g);
  assert(toggle && t.goal[g],'missing spare controls');
  toggle.click();settle();
  const p=t.at(...hole);
  assert(p?.d.part===lid,'unexpected part over opening '+p?.d.part);
  event('pointerdown',hole);event('pointerup',point(.54,.5));settle();
  assert(!t.goal[g],'drag opened lid');
  event('pointerdown',hole);event('pointermove',point(.58,.5));event('pointermove',hole);
  event('pointerup',hole);settle();
  assert(!t.goal[g],'drag returning to the same point opened lid');
  pose('sparelid');[...$('hereOpen').children].find(b=>b.dataset.key===g).click();settle();
  event('pointerdown',hole);event('pointercancel',hole);event('pointerup',hole);settle();
  assert(!t.goal[g],'cancelled action opened lid');
  click(hole);
  assert(t.sel===p&&t.goal[g]&&!p.o.visible,'mouse did not lift the lid');
  $('flipPart').click();settle();
  click(hole,'touch',2);
  assert(t.sel===p&&t.goal[g]&&!p.o.visible,'touch did not lift the lid');
  $('flipPart').click();settle();
  $('meas').click();settle();
  click(point(.47,.51));click(point(.53,.51));
  const value=$('note').textContent;
  assert(/^[1-9]\d* mm in a straight line/.test(value)&&!value.includes('NaN'),value);
  assert(!t.goal[g],'measurement opened lid');
  $('meas').click();settle();
  pose('rearcarrier');
  const mid=point(.50,.50);
  const p2=t.at(...mid);
  assert(/Rear (axle|differential|propeller)/.test(p2?.d.part),'rear axle center not visible');
  click(mid);
  assert(t.sel===p2,'mouse missed axle');
  $('hide').click();settle();assert(!p2.o.visible,'clicked part did not hide');
  $('hideUndo').click();settle();assert(p2.o.visible,'clicked part did not restore');
  t.wholeTruck();$('shutAll').click();settle();
  console.log('Pointer events passed. Drag, cancel, mouse, touch, axle selection, hide, undo and measure.',value);
})();