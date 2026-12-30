// Evaluate in the assembled test page once the two scene files have loaded.
(() => {
  const t=window.T, $=id=>document.getElementById(id);
  const yes=(v,why)=>{if(!v)throw Error(why)};
  const part=name=>{const p=t.find(name)[0]; yes(p,'No part '+name);return p};
  const press=name=>{
    const b=[...$('closures').querySelectorAll('button')].find(b=>b.textContent===name);
    yes(b,'No control '+name);return b;
  };
  const step=k=>{const on=t.advanceDoors(k);t.place();return on};
  const pose=()=>{
    for(let n=0;n<8;n++)if(!step(1))break;
    for(const name in t.goal)yes(t.open[name]===t.goal[name],'Motion jammed at '+name);
    t.show();t.scene.updateMatrixWorld(true);
  };
  const shut=()=>{$('shutAll').click();pose()};
  const action=p=>{t.pick(p);yes(!$('flipPart').hidden,'No contextual action for '+p.d.part);$('flipPart').click()};
  t.wholeTruck(); $('all').click(); shut();
  const eye=t.cam.position.clone(),at=t.ctl.target.clone();
  for(const row of ['Front','Rear']) {
    const a=part(row+' door panel L'),b=part(row+' door panel R');
    const pair=press(row+' doors');
    action(a);pose();
    yes(t.goal[a.d.grp]&&!t.goal[b.d.grp],'door sides coupled');
    yes(pair.getAttribute('aria-pressed')==='mixed','indeterminate state');
    pair.click();pose();yes(t.open[a.d.grp]&&t.open[b.d.grp],'both doors');
    press(row+' right').click();pose();yes(t.open[a.d.grp]&&!t.open[b.d.grp],'one door');
    action(a);pose();yes(pair.getAttribute('aria-pressed')==='false','pair reset');
  }
  for(const name of ['Fuel filler door','Quarter storage lid, right','Front power outlet cover',
                     'Rear power outlet cover','Glove compartment lock handle','Check connector cover']) {
    const p=part(name), saved=p.o.matrixWorld.clone();
    action(p);pose();
    yes(p.o.visible && !p.o.matrixWorld.equals(saved),'no hinge '+name);
    yes($('flipPart').textContent==='Close','missing close '+name);
    action(p);pose();yes(p.o.matrixWorld.equals(saved),'hinge drift '+name);
  }
  shut();
  const covers=['Jack storage cover','First-aid compartment cover','Cowl fuse access cover L',
    'Cowl fuse access cover R','Engine room R/B cover','Engine room R/B No.8 cover',
    'Fusible link block cover','Positive terminal cover','Center room lamp lens','Rear room lamp lens',
    'Tail gate service hole cover L','Tail gate service hole cover R',
    'Navigation disc cover','Spare wheel carrier lid','Oil filter service cover','Rear floor service hole cover'];
  for(const name of covers) {
    const p=part(name), g=p.d.grp;
    shut();action(p);
    if(g==='Fusible links') {
      for(let n=0;n<20 && !t.open['Battery terminal'];n++)step(.25);
      yes(t.open.Hood>.9 && t.open['Battery terminal']>0 && !t.open[g],'links opened under terminal shield');
    }
    if(g==='Main fuse box'){
      yes(t.goal.Hood,'main box stays under hood');
      step(.3);yes(!t.open[g]&&t.open.Hood>0,'premature lid removal');
    }
    pose();
    yes(!p.o.visible && !t.ghosted(p) && $('hideUndo').hidden && t.open[g]===1,'removed '+name);
    yes($('flipPart').textContent==='Refit cover','missing refit '+name);
    $('flipPart').click();pose();
    yes(p.o.visible && t.open[g]===0,'refit '+name);
  }
  press('Fusible links').click();pose();
  press('Battery terminal').click();step(.3);
  yes(t.open['Battery terminal']===1 && !t.goal['Fusible links'],'shield refitted too soon');
  pose();yes(!t.open['Fusible links'] && !t.open['Battery terminal'],'battery covers still open');
  press('Main fuse box').click();pose();
  press('Hood').click();step(.4);
  yes(t.open.Hood===1 && !t.goal['Main fuse box'],'hood closed too soon');
  pose();
  const glass=part('Sliding roof glass'), shade=part('Sliding roof sunshade');
  action(glass);step(.25);
  yes(t.open['Roof shade']>0 && !t.open['Moon roof'],'shade should lead glass');
  pose();
  for(const n of ['Moon roof','Moon gutter','Moon deflector','Roof shade'])yes(t.open[n]===1,'roof '+n);
  action(shade);step(.1);yes(t.open['Roof shade']===1&&t.open['Moon roof']<1,'roof should close first');
  pose();
  for(const n of ['Moon roof','Moon gutter','Moon deflector','Roof shade'])yes(t.open[n]===0,'close '+n);
  {
    const left=part('Quarter window L'),right=part('Quarter window R');
    const sw=part('Power quarter window switch R'),base=sw.o.matrixWorld.clone();
    const panes=[left,right], rest=panes.map(p=>p.o.matrixWorld.clone());
    const pair=press('Quarter windows');
    const motors=['L','R'].map(s=>part('Rear quarter window motor '+s));
    action(left);pose();
    yes(!left.o.matrixWorld.equals(rest[0])&&right.o.matrixWorld.equals(rest[1]),'independent glass');
    yes(pair.getAttribute('aria-pressed')==='mixed','quarter pair state');
    action(sw);pose();
    yes(!right.o.matrixWorld.equals(rest[1])&&sw.o.matrixWorld.equals(base),'switch moved with pane');
    yes(pair.getAttribute('aria-pressed')==='true','quarter pair open');
    // Compare decoded coordinates, as GLB positions may be interleaved
    // normalized integers, while the deforming mesh is float32.
    const changed=a=>{
      const q=new t.THREE.Vector3(),r=q.clone();
      for(let i=0;i<a.position.count;i++) {
        q.fromBufferAttribute(a.position,i);
        r.fromBufferAttribute(a.pos,i);
        if(Math.fround(q.x)!==r.x || Math.fround(q.y)!==r.y || Math.fround(q.z)!==r.z)return true;
      }
      return false;
    };
    for(const m of motors)yes(m.vent?.meshes.some(changed),'quarter link stayed behind');
    press('Left quarter window').click();pose();
    yes(left.o.matrixWorld.equals(rest[0])&&t.open['Right quarter window'],'close quarter independently');
    pair.click();pose();pair.click();pose();
    for(const [i,p] of panes.entries()){
      yes(p.o.matrixWorld.equals(rest[i]),'unseated window '+i);
      for(const m of [p,motors[i]])for(const a of m.vent.meshes)
        yes(!changed(a),'link or seal drift');
    }
  }
  {
    const lid='Spare tire access', gate='Tail gate';
    press(gate).click();pose();press(lid).click();step(.25);
    yes(!t.goal[gate] && !t.open[lid] && t.open[gate]>0,'lid raised under open gate');
    pose();press(gate).click();step(.25);
    yes(!t.goal[lid] && !t.open[gate] && t.open[lid]>0,'gate moving over loose lid');
    shut();
  }
  {
    const leaf=part('Tail gate panel'),inv=leaf.o.matrixWorld.clone().invert();
    const caps=['L','R'].map(side=>part('Tail gate service hole cover '+side));
    const rel=caps.map(p=>p.o.matrixWorld.clone().premultiply(inv));
    press('Tail gate').click();pose();
    for(const [i,p] of caps.entries()){
      const m=leaf.o.matrixWorld.clone().invert().multiply(p.o.matrixWorld);
      yes(m.elements.every((x,j)=>Math.abs(x-rel[i].elements[j])<1e-6),'cover left tailgate');
    }
    shut();
    for(const [j,n] of ['Left tailgate cover','Right tailgate cover'].entries()){
      press(n).click();pose();
      yes(!caps[j].o.visible && caps[1-j].o.visible && !part('Tail gate trim panel').o.visible,'access through trim');
      t.wholeTruck();shut();
    }
  }
  const belt=part('Rear No.2 seat outer belt R');
  press('Cargo pocket').click();pose();
  const a=belt.beltMove?.meshes;
  yes(a?.length && a.some(m=>m.live.array.some((n,i)=>n!==m.xyz[i])),'webbing unchanged');
  shut();yes(a.every(m=>m.live.array.every((n,i)=>n===m.xyz[i])),'belt drift');
  const scuff=part('Tail gate scuff plate');
  yes(scuff.bridge,'missing hinged bridge');
  {
    press('Tail gate').click();pose();
    const m=scuff.bridge.obj.matrix.clone(),v=new t.THREE.Vector3(0,1,0).transformDirection(m);
    yes(v.z<-.98 && Math.abs(v.y)<.15,'bridge does not follow mat');
    shut();yes(scuff.bridge.obj.matrix.equals(new t.THREE.Matrix4()),'bridge drift');
  }
  for(const b of ['Rear left','Jack cover','Fuel door','Moon roof','Tail gate','Passenger fuses','Diagnostic cap','Tray cups'])press(b).click();
  pose();shut();
  yes(!Object.values(t.open).some(Boolean)&&$('shutAll').disabled,'close all');
  yes(t.cam.position.distanceTo(eye)<1e-6 && t.ctl.target.distanceTo(at)<1e-6,'close all moved camera');
  let tested=0;
  for(const b of $('closures').querySelectorAll('button.peek')){
    const name=b.previousElementSibling.textContent;
    const p=t.parts.find(p=>p.d.grp===name);
    yes(p,'cover without a matching part '+name);
    b.click();pose();yes(t.goal[name],'no view for '+name);
    const local=[...$('hereOpen').children].find(x=>x.dataset.key===name);
    yes(local,'no action in view '+name);
    local.click();pose();
    yes(!t.open[name] && p.o.visible,'closed cover missing from view '+name);
    tested++;
  }
  yes(tested===20,'missing access shortcuts '+tested);
  t.wholeTruck();shut();
  press('Fuel pump access').click();pose();
  yes(!part('Front floor carpet').o.visible && !part('Rear floor service hole cover').o.visible,'pump still obstructed');
  t.wholeTruck();shut();
  t.closeUp('rearvent');pose();
  const toggle=$('hereOpen').querySelector('[data-key="Left quarter window"]');
  yes(toggle&&t.open['Left quarter window'],'open left quarter preset');
  toggle.click();pose();yes(!t.open['Left quarter window'],'close left quarter in view');
  t.closeUp('rearcarrier');
  for(const name of ['Rear axle housing','Rear differential carrier','Rear differential drive pinion']){
    const p=part(name);t.pick(p);
    const a=$('info').querySelector('a[href*="/chassis/4101"]');
    yes(a && a.textContent==='Amayama diagram 4101' && a.target==='_blank','4101 for '+name);
  }
  t.wholeTruck();shut();
  const jack=part('Jack storage cover');
  t.closeUp('jack'); yes(!jack.o.visible && part('Vehicle jack').o.visible,'jack preset');
  press('Jack cover').click();pose();yes(jack.o.visible,'refit in jack view');
  press('Jack cover').click();pose();t.goPart(jack);pose();
  yes(jack.o.visible && !t.goal['Jack cover'],'find removed part');
  action(jack);pose();$('only').click();pose();yes(jack.o.visible,'isolating removed part');
  $('only').click(); t.wholeTruck();shut();t.pick(null);
  console.log('Access passed. Four doors, quarter windows and linkage, hinges, interlocks, '+covers.length+' covers, jack view, camera, bridge '+!!scuff.bridge);
})();