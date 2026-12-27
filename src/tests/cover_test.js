// Clicks on doors and covers. Load it in _t.html. Result: window.RES4
(async () => {
  const R = window.RES4 = {done: false, err: [], n: 0, opened: []}, W = ms => new Promise(r => setTimeout(r, ms)), c = document.querySelector('#stage canvas');
  const click = (x, y) => { for (const t of ['pointerdown', 'pointerup']) c.dispatchEvent(new PointerEvent(t, {clientX: x, clientY: y, bubbles: true, button: 0, pointerId: 1, pointerType: 'mouse'})); };
  // a place on the picture where the part named n is in front
  const spot = n => { const b = c.getBoundingClientRect(); for (let y = .05; y < 1; y += .03) for (let x = .04; x < 1; x += .03) { const q = T.at(b.left+x*b.width, b.top+y*b.height); if (q && n.test(q.d.part) && T.at(b.left+x*b.width+3, b.top+y*b.height)===q) return [b.left+x*b.width, b.top+y*b.height, q]; } return null; };
  const look = (eye, at) => { T.cam.position.set(...eye); T.ctl.target.set(...at); T.ctl.update(); T.cam.updateMatrixWorld(true); };
  const go = async (name, n, want, on) => { const s = spot(n); if (!s) { R.err.push(name+': part not in sight'); return; } click(s[0], s[1]); await W(1300); R.n++; if (T.sel !== s[2]) R.err.push(name+': not selected'); if (!!T.goal[want] !== on) R.err.push(`${name}: ${want} is ${T.goal[want] ? 'open' : 'closed'}`); else if (on) R.opened.push(want); };
  try {
    T.wholeTruck(); await W(200);
    await go('door', /^Front door panel/, 'Front door L', true); await go('door trim or panel', /^Front door (panel|trim board)/, 'Front door L', false);
    await go('rear window', /^Rear door (panel|glass)/, 'Rear door L', true); await go('hood', /^Hood panel/, 'Hood', true); await go('hood again', /^Hood (panel|inner panel|insulator)/, 'Hood', false);
    await go('mirror', /^Outer rear view mirror/, 'Front door L', false);
    look([-2.6, 1.9, -8.6], [0, .9, -3]); await go('hatch', /^(Hatch glass|Hatch panel|Rear window defogger)$/, 'Hatch', true); await go('tail gate', /^Tail gate (panel|trim panel)/, 'Tail gate', true); await go('tail gate again', /^Tail gate (panel|trim panel)/, 'Tail gate', false); if (!T.goal.Hatch) R.err.push('hatch closed with the tail gate');
    T.closeUp('cabin'); await W(300); const s = spot(/^Glove compartment door$/); if (s) await go('glove box', /^Glove compartment door$/, 'Glove box', true);
    // no opening during a repair or a measurement
    T.wholeTruck(); for (const g in T.goal) if (T.goal[g]) T.setOpen(g, true); await W(900); document.getElementById('tMeas').click(); const m = spot(/^Hood panel/); click(m[0], m[1]); if (T.goal.Hood) R.err.push('hood opened while measuring'); document.getElementById('mdone').click(); T.wholeTruck();
  } catch (e) { R.err.push(String(e.stack || e).slice(0, 300)); }
  R.done = true;
})();
