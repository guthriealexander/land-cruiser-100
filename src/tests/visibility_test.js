// In viewer/_t.html. Manual visibility never consumes a repair cutaway.
(() => {
  const t=window.T, $=id=>document.getElementById(id), one=name=>t.find(name)[0];
  const yes=(ok,reason)=>{if(!ok)throw new Error(reason)};
  const a=one('Front door panel L'), b=one('Front door panel R'), c=one('Rear door panel L');
  const hide=p=>{t.pick(p);$('hide').click();yes(!p.o.visible&&!t.ghosted(p),'hidden part leaked into the scene')};
  const key=(el=document.body,meta=false)=>el.dispatchEvent(new KeyboardEvent('keydown',
      {key:'z',ctrlKey:!meta,metaKey:meta,bubbles:true,cancelable:true}));
  t.wholeTruck(); $('all').click(); t.setOpen('Front door L');t.advanceDoors(1);t.place();
  const eye=t.cam.position.clone(), at=t.ctl.target.clone();
  hide(a);hide(b);hide(c);
  yes(!$('hideUndo').hidden && $('hiddenParts').children.length===3,'missing undo or individual names');
  $('tShow').click();
  $('hiddenParts').children[1].click();
  yes(b.o.visible && !a.o.visible && !c.o.visible && $('hiddenParts').children.length===2,'restore by side');
  $('tShow').click();
  $('hideUndo').click();
  yes(!a.o.visible && c.o.visible && t.goal['Front door L'],'undo changed door state');
  yes(t.cam.position.distanceTo(eye)<1e-6 && t.ctl.target.distanceTo(at)<1e-6,'undo moved the camera');
  yes(key($('q')) && !a.o.visible,'native text undo');
  yes(!key() && a.o.visible && $('hideUndo').hidden,'Ctrl+Z failed');
  yes(key(),'captured unnecessary shortcut');
  const group=[...$('sys').querySelectorAll('input')].find(e=>e.value===a.sys);
  hide(a);group.click();yes(!c.o.visible && t.off.has(a.sys),'group still visible');
  yes(!key(document.body,true) && !a.o.visible && c.o.visible && group.checked,'group and part undo');
  t.goPart(a);yes(a.o.visible && $('hideUndo').hidden,'finding a hidden part');
  t.closeUp('cabin');
  hide(c);hide(b);
  $('restoreHidden').click();yes(c.o.visible&&b.o.visible&&t.here().a==='cabin','restore in cutaway');
  hide(a);t.pick(b);$('rem').click();yes(!!t.steps && key(),'manual hide interrupted a procedure');
  t.closePlay();yes(!a.o.visible,'a guided removal cleared hide history');
  $('all').click();t.wholeTruck();
  yes(a.o.visible && $('hideUndo').hidden && $('hiddenSet').hidden,'show all did not reset');
  for(const n of Object.keys(t.goal))if(t.goal[n])t.setOpen(n,true);
  for(let i=0;i<5;i++)t.advanceDoors(1);
  t.place();t.pick(null);
  console.log('Visibility passed. Side, order, controls, context, editable fields, group, search, removal and camera.');
})();