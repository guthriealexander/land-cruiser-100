// Toolbar, part panel links and folded Learn sections in viewer/_t.html. Result in window.RES3
window.RES3 = {done: false, err: [], n: {}}; (async () => {
  const $ = i => document.getElementById(i), R = RES3, bad = m => { if (R.err.length < 40) R.err.push(m); }, c = (k, n = 1) => { R.n[k] = (R.n[k] || 0)+n; }, W = (ms = 30) => new Promise(r => setTimeout(r, ms)), vis = e => e.checkVisibility();
  addEventListener('error', e => bad('error '+e.message));
  try {
    T.nav(''); T.sync(); await W();
    for (const [b, o] of [['tOpen', 'oOpen'], ['tShow', 'oShow'], ['tMeas', 'oMeas'], ['tLight', 'oLight']]) {
      $(b).click(); await W(); if (!vis($(o)) || $(b).getAttribute('aria-expanded') !== 'true') bad(b+' does not open'); if ([...document.querySelectorAll('.tool')].filter(vis).length !== 1) bad('more than one panel at '+b);
      const r = $(o).getBoundingClientRect(), s = $('stage').getBoundingClientRect(); if (r.right > s.right+1 || r.top < s.top-1 || r.bottom > $('bar').getBoundingClientRect().top+1) bad('panel outside '+b+' '+[r.right, s.right, r.top, s.top]);
      if ([...$('bar').querySelectorAll('button')].some(e => e.getBoundingClientRect().right > s.right)) bad('toolbar too wide'); c('tools');
      if (b === 'tMeas') { if ($('meas').getAttribute('aria-pressed') !== 'true') bad('measure not on'); $('mpts').click(); await W(); if (!$('tMeas').classList.contains('on')) bad('measure mark'); $('mdone').click(); await W(); if ($('meas').getAttribute('aria-pressed') === 'true' || $('mpts').getAttribute('aria-pressed') === 'true' || vis($(o))) bad('measure stays'); }
      else { $(b).click(); await W(); if (vis($(o))) bad(b+' stays open'); }
    }
    $('tShow').click(); const i = $('sys').querySelector('input'), n0 = T.parts.filter(p => p.o.visible).length; i.click(); await W(); const n1 = T.parts.filter(p => p.o.visible).length; $('all').click(); await W(); if (n1 >= n0 || T.parts.filter(p => p.o.visible).length < n0) bad('show and hide '+[n0, n1]); $('tShow').click();
    for (const p of T.parts) { const r = T.repairsOf(p), w = T.circuitsOf(p); if (r.length) c('parts with repairs'); if (w.length) c('parts with circuits'); r.forEach(e => { if (!T.VW[e.k].J[e.n]) bad('repair '+e.n); }); }
    const pad = T.find('Front brake pads')[0]; T.goPart(pad); T.sync(); await W(300); if (!vis($('plinks'))) bad('no links'); if (vis($('pl'))) bad('part shows twice');
    const b = $('plinks').querySelector('.list button'); if (!/front pads/.test(b.textContent)) bad('first repair '+b.textContent); b.click(); await W(); if (!T.job) bad('repair does not start'); $('bk').click(); await W(); if (!T.sel || T.sel !== pad) bad('back to the part');
    for (const k of Object.keys(T.VW)) { T.nav(k); await W(0); const l = [...$('x-learn').querySelectorAll('details.fold')]; c('folded', l.length); if (l.some(d => d.open)) bad(k+' open'); if ([...$('x-learn').querySelectorAll('.warn')].some(e => e.closest('.fold'))) bad(k+' hides a warning'); l.forEach(d => { d.open = true; }); await W(0); if (document.documentElement.scrollWidth > innerWidth+1) bad(k+' too wide'); l.forEach(d => { d.open = false; }); const a = document.querySelector('aside'); R.n[k+' screens'] = +((innerWidth < 900 ? $('panes').scrollHeight/innerHeight : a.scrollHeight/a.clientHeight)).toFixed(1); }
    T.nav('brk'); T.sync(); T.pick(pad); await W(200); if (!vis($('pl'))) bad('no card in a system'); $('pld').click(); await W(300); if (vis($('pl')) && innerWidth >= 900) bad('card with details'); if (!vis($('plinks'))) bad('no links in a system'); $('pback').click(); T.nav('');
  } catch (e) { bad('THROW '+e.stack.slice(0, 400)); }
  R.done = true;
})(); 'started'
