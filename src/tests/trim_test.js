// Run on a fully loaded viewer/_t.html after editing the trim or loom.
// Exercise the actual buttons, view filters, part inspector and drawings.
(() => {
  const T = window.T, el = id => document.getElementById(id);
  function ok(x, msg) { if (!x) throw Error('Trim check failed, '+msg); }
  function part(name, side) {
    const a=T.parts.filter(p=>p.d.part===name && (!side||p.d.side===side));
    ok(a.length===1, name+' '+(side||'')+' matched '+a.length);
    return a[0];
  }
  function matrix(p){ p.o.updateWorldMatrix(true,false); return p.o.matrixWorld.clone(); }
  function moved(p,before) {
    return matrix(p).elements.some((x,i)=>Math.abs(x-before.elements[i])>1e-7);
  }
  function click(group) {
    const b=[...el('open').children].find(x=>x.textContent===group);
    ok(b,group+' button');
    b.click();
    ok(b.getAttribute('aria-pressed')===String(!!T.goal[group]),group+' visual state');
  }
  function settle(){
    for(let i=0;i<38;i++)T.advanceDoors(.4);
    T.place();
  }
  const looks=[
    ['fronttray','Front ash receptacle box'],['socketwire','Front power outlet'],
    ['kneepanel','LH lower instrument panel'],['glovelock','Glove compartment lock cylinder'],
    ['lefttrim','Quarter trim lower board, left'],['quartercup','Folding cup holder ring'],
    ['wooferbox','Woofer with box'],['wooferplug','Floor No.1 wire'],
    ['rearinsert','Rear door ash receptacle','left'],['hatchtrim','Back door inside handle bezel']
  ];
  T.nav('');
  for (const [view,name,side] of looks) {
    ok(T.viewAt.has(view),view+' missing from Browse');
    T.inspectView(view);
    ok(part(name,side).o.visible,view+' hides '+name);
    ok(!el('shotHint').hidden && el('shotHint').textContent,view+' hint');
  }
  const ash=part('Front ash receptacle box'), carrier=part('Front ash receptacle retainer');
  const cup=part('Folding cup holder tray'), ring=part('Folding cup holder ring');
  const fixed=[carrier,part('Front power outlet'),part('Center lower cluster finish panel'),
    part('Rear cup holder','left'),part('Quarter trim lower board, left'),part('Woofer with box')];
  const home = new Map([...fixed,ash,cup,ring].map(p=>[p,matrix(p)]));
  T.inspectView('fronttray');
  ok(T.open.Ashtray===1 && moved(ash,home.get(ash)),'ashtray preset');
  const d=matrix(ash).elements, c=home.get(ash).elements;
  ok(Math.abs(Math.abs(d[14]-c[14])-.047)<.0001 && Math.abs(d[12]-c[12])<.00001,'drawer stroke');
  click('Ashtray'); settle();
  ok(!T.open.Ashtray && !moved(ash,home.get(ash)),'drawer return');
  click('Third-row cup'); T.advanceDoors(.4); T.place();
  ok(T.goal['Third-row ring'] && moved(cup,home.get(cup)) && !moved(ring,home.get(ring)),'tray leads the hoop');
  settle();
  ok(moved(ring,home.get(ring)),'hoop engagement');
  click('Third-row cup'); settle();
  for(const [p,m] of home)ok(!moved(p,m),p.d.part+' did not return');
  T.inspectView('quartercup');
  ok(T.open['Third-row cup']===1 && T.open['Third-row ring']===1,'open cup preset');
  T.inspectView('cabin');
  ok(!T.open['Third-row ring'] && !T.open['Third-row cup'],'leaving close-up');
  const glove=['cover','cylinder','handle'].map(x=>part('Glove compartment lock '+x));
  const rest=glove.map(matrix);
  click('Glove box'); settle();
  glove.forEach((p,i)=>ok(moved(p,rest[i]),p.d.part+' detached'));
  click('Glove box'); settle();
  glove.forEach((p,i)=>ok(!moved(p,rest[i]),p.d.part+' did not return'));
  for (const [name,side,pn,plate] of [
    ['Rear door ash receptacle','left','74140-60010-B1','ash'],
    ['Rear door ash receptacle','right','74130-60050-B1','ash'],
    ['Quarter trim lower board, left',null,'62603-60040-B1','side'],
    ['Glove compartment lock cylinder',null,'69056-60180','lockset'],
    ['Back door inside handle bezel',null,'69277-60030-B1','hatchlock'],
    ['Front console box',null,'58811-60210-B0','console'],
    ['Front console panel',null,'58804-60132','console'],
    ['Cargo floor carpet',null,'58570-60771-B1','carpet'],
    ['Rear console box wire',null,'82176-60044','wire'],
    ['Woofer with box',null,'86150-0W020','speaker']
  ]) {
    T.pick(part(name,side));
    ok(el('info').textContent.includes(pn),name+' part number');
    const url=T.DOCS['EPC-'+plate+'06'][1];
    if(plate!=='speaker')ok(!!el('info').querySelector('a[href*="toyotapartsdeal.com/parts-list/2006-"]'),name+' alternate list');
    ok([...el('info').querySelectorAll('a')].some(a=>a.href===url),name+' diagram');
  }
  const rearBox=T.fastOf(part('Rear console box'));
  ok(rearBox.count===8 && rearBox.l.length===0 && /changer/.test(rearBox.note),
    'rear console marks depend on changer version');
  ok(T.fastOf(part('Front console box')).count===2,'front console box bolts');
  ok(T.fastOf(part('Console rear end panel')).count===4,'rear trim screw and clip count');
  const consoleClips=T.FAST['Front console panel']||[];
  ok(consoleClips.length===6 && consoleClips.every(q=>q[0]===5),'upper console retainers');
  ok(T.FAST['Front ash receptacle retainer'].filter(q=>q[0]===3).length===2,'front retainer screws');
  ok(T.FAST['Quarter trim lower board, left'].filter(q=>q[0]===3).length===7,'left board screws');
  ok(T.FAST['Rear cup holder L'].filter(q=>q[0]===3).length===4,'folding holder screws');
  T.pick(carrier);
  ok(/Vehicle Interior · PDF p/.test(el('info').textContent),'retainer manual');
  T.pick(null);
  for(const [view,name,codes] of [
      ['socketwire','Dash wire',['C10','C11','A29','P4']],
      ['wooferplug','Floor No.1 wire',['W4']],
      ['wooferbox','Floor No.1 wire',['W4','P9']],
      ['socketwire','Cigarette lighter socket',['C10']],
      ['socketwire','Cigarette lighter illumination',['C11']],
      ['socketwire','Ashtray illumination',['A29']],
      ['socketwire','Front power outlet',['P4']],
      ['wooferbox','Rear power outlet',['P9']],
      ['wooferplug','Woofer with box',['W4']]]){
    T.inspectView(view);
    T.pick(part(name));
    ok(T.LAB.map(q=>q.t).join()===codes.join(),view+' '+name+' plug labels '+T.LAB.map(q=>q.t).join());
    for(const q of T.LAB){
      ok(q.b.getAttribute('aria-label').startsWith(q.t+' · '),q.t+' label');
      q.b.click();
      ok(el('pinCodes').value===q.t,view+' opens '+q.t);
      el('pinClose').click();
    }
  }
  T.nav('');
  for(const p of T.parts.filter(T.isLoom)){
    T.pick(p);
    ok(T.LAB.length>0,p.d.part+' needs a connector label');
    ok(T.LAB.every(q=>q.at.toArray().every(Number.isFinite)),p.d.part+' label position');
  }
  for(const [name,code] of [['Engine room No.4 wire','F1'],['Roof No.1 wire','V6'],
      ['Roof No.2 wire','P11'],['Roof No.3 wire','F10']]){
    T.pick(part(name));
    const label=T.LAB.find(q=>q.t.startsWith(code+' · ')||q.t==='Plug '+code);
    ok(label,name+' missing '+code);
    label.b.click();ok(el('pinCodes').value===code,name+' opens '+code);
    el('pinClose').click();
  }
  T.pick(null);
  T.pinOpen('W4');
  ok(/90980-10795.*4-way female.*D–53.*PDF 143/.test(el('pinHousing').textContent),'W4 housing');
  const input=el('pinFilter');
  for(const text of ['9098010760','90980-10760']){
    input.value=text; input.oninput();
    const labels=[...el('pinMessage').querySelectorAll('button')].map(p=>p.textContent.split(' ')[0]);
    ok(labels.includes('C10') && labels.includes('P4'),'shared housing '+text);
  }
  el('pinClose').click();
  T.nav('body'); T.openTab('wire');
  for (const [k,terms] of Object.entries({
    sockets:['POS 407–409','CIL 200–201'],traylamp:['ILL 301–310'],
    speakers:['AS-NS 161–170','Harness tests','Audio / Visual · PDF'],woofer:['AS-NS 161–170']
  })){
    T.wireSet(k);
    const box=el('drawingPages');
    ok(!box.hidden && terms.every(t=>box.textContent.includes(t)),k+' source pages');
    ok(box.querySelector('a[href*="forum.ih8mud.com"]') || box.textContent.startsWith('EM0011U'),k+' source book'); // the public version has the name without a link
  }
  T.wireSet(''); T.nav('');
  console.log('Trim controls, '+looks.length+' views, part diagrams, housing lookup and circuit pages passed');
})();
