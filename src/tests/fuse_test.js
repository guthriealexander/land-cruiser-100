// Run against the loaded _t.html model. Verify each printed position,
// optional blanks and every corresponding selection in the actual viewer.
(()=>{
 const T=window.T,$=id=>document.getElementById(id);
 const check=(v,...a)=>{if(!v)throw new Error('Fuse test failed '+a.join(' '))};
 const {fuses,slots}=T.fuseData;
 const numbers=Object.values(slots).flat(2).filter(n=>n>0);
 check(new Set(numbers).size===75 && numbers.length===75,'index');
 check(T.fuseFind('#45')[0]===45 && T.fuseFind('OBD-2')[0]===45,'OBD');
 check(T.fuseFind('AHC').length===3,'AHC');
 check(T.fuseFind('7.5').includes(45),'decimal');
 let seen=0;
 T.fuseOpen(34);
 for(const n of numbers){
    const f=fuses[n],name=T.fuseName(f);
    T.fuseShow(n);
    const active=$('fuseGrid').querySelectorAll('[aria-pressed=true]');
    check(active.length===1 && Number(active[0].dataset.slot)===n,n,'grid');
    const matches=T.find(name);
    if(f.blank){
      check(!matches.length && $('fuseLocate').hidden,n,'unassigned');
      continue;
    }
    check(matches.length===1 && !$('fuseLocate').hidden,n,'part',name,matches.length);
    check(T.fuseParts.get(name)===n,n,'part map');
    seen++;
 }
 for(const n of [1,2,3,21,29,34,37,38,45,50,51,59,68,71,72,73,74,75]){
    T.fuseOpen(n);
    $('fuseLocate').click();
    const p=T.sel;
    check(!$('fuseDialog').open && p && p.d.part===T.fuseName(fuses[n]),'select',n);
    check(p.o.visible, 'hidden',n);
    check(!$('partFuse').hidden,'missing return',n);
    $('partFuse').click();
    check($('fuseDialog').open && $('fuseList').value===String(n),'return',n);
    $('fuseClose').click();
 }
 const used=new Set();
 for(const list of Object.values(T.WIR)) for(const c of Object.values(list)) for(const w of c.l){
    for(const n of T.fuseIds(w))used.add(n);
 }
 check([1,2,3,21,34,37].every(n=>used.has(n)),'wiring links',Array.from(used));
 T.inspectView('');
 console.log('Fuse map OK',seen,'model fuses',numbers.length-seen,'empty positions',used.size,'circuit-linked');
})();
