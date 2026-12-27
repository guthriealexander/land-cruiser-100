// Run in _t.html once both model files have loaded. Exercise the actual
// switch rather than injecting a transformation or rotating the camera.
(() => {
  const {inspectView,parts,open,goal,advanceDoors,place}=window.T;
  const get=n=>{const p=parts.filter(x=>x.d.part===n);if(p.length!==1)throw Error(n+' count '+p.length);return p[0];};
  const check=(ok,msg)=>{if(!ok)throw Error('Glove box test failed '+msg);};
  const matrix=p=>{p.o.updateWorldMatrix(true,false);return p.o.matrixWorld.clone();};
  const same=(a,b)=>a.elements.every((x,i)=>Math.abs(x-b.elements[i])<1e-7);
  const box=get('Glove compartment door'),cord=get('Glove compartment damper cord');
  const fixed=['Glove box lamp','Tire pressure warning select switch','Instrument panel under cover No.1',
    'Glove compartment door damper','Lower No.2 panel','Automatic antenna relay','Engine ECU',
    'Lamp wire','Front passenger airbag'].map(get);
  const g='Glove box',button=[...document.querySelectorAll('#open button')].find(x=>x.textContent===g);
  inspectView('glove');
  check(!!button&&open[g]===0&&!goal[g],'initial control state');
  const originals=[box,cord,...fixed].map(matrix);
  const [a,b]=cord.strut;
  let length=0;
  const sample=()=>{
    place();
    const a1=a.clone().applyMatrix4(cord.w.matrix),b1=b.clone().applyMatrix4(cord.w.matrix);
    check(a1.distanceTo(a)<1e-6,'moving damper outlet');
    check(b1.distanceTo(b.clone().applyMatrix4(box.o.parent.matrix))<1e-6,'detached hook');
    fixed.forEach((p,i)=>check(same(matrix(p),originals[2+i]),p.d.part+' moved'));
    return a1.distanceTo(b1);
  };
  for(const state of [1,0]){
    button.click();
    check(goal[g]===state&&button.getAttribute('aria-pressed')===String(!!state),'switch state');
    for(let i=0;i<30;i++){advanceDoors(.4);length=sample();}
    check(open[g]===state,'motion incomplete');
    if(state){
      check(!same(matrix(box),originals[0]),'box did not open');
      check(length>a.distanceTo(b)+.018,'cord did not extend');
    }
  }
  [box,cord,...fixed].forEach((p,i)=>check(same(matrix(p),originals[i]),p.d.part+' failed to return'));
  console.log('Glove box control, cord endpoints, stationary panel and closed pose pass');
})();
