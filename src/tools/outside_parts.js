// Measures which parts a person can see from outside with everything closed. Run it in viewer/_t.html:
//   const s = document.createElement('script'); s.src = '...outside_parts.js'; document.body.append(s)     Result: window.OUT
// Each part gets one flat color. 72 viewpoints around the truck, first with the glass as a solid, then without the glass.
(async () => {
  const {R, scene, THREE, parts} = T, W = 1200, H = 800, rt = new THREE.WebGLRenderTarget(W, H), cam = new THREE.PerspectiveCamera(35, W/H, .05, 60), px = new Uint8Array(W*H*4);
  T.wholeTruck(); await new Promise(r => setTimeout(r, 300));
  const best = new Float64Array(parts.length), shown = [], keep = [], glass = [];
  scene.traverse(o => { if (o.isMesh || o.isLine || o.isSprite) { shown.push([o, o.visible]); if (!o.userData.p) o.visible = false; } });
  parts.forEach((p, i) => { const mat = new THREE.ShaderMaterial({side: THREE.DoubleSide, uniforms: {c: {value: new THREE.Vector3(((i+1) & 255)/255, ((i+1) >> 8)/255, 0)}}, vertexShader: 'void main(){gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: 'uniform vec3 c;void main(){gl_FragColor=vec4(c,1.);}'}); p.o.traverse(m => { if (m.isMesh) { keep.push([m, m.material]); if (m.material.transparent) glass.push(m); m.material = mat; } }); });
  const bg = scene.background, cc = R.getClearColor(new THREE.Color()), ca = R.getClearAlpha(); scene.background = null; R.setClearColor(0, 0); R.setRenderTarget(rt);
  for (const e of [4, 16, 42]) for (let a = 0; a < 360; a += 15) {
    const r = 6.6, E = e*Math.PI/180, A = a*Math.PI/180; cam.position.set(r*Math.cos(E)*Math.sin(A), .85+r*Math.sin(E), -1.55+r*Math.cos(E)*Math.cos(A)); cam.lookAt(0, .85, -1.55); cam.updateMatrixWorld();
    for (const solid of [true, false]) { for (const g of glass) g.visible = solid; R.clear(); R.render(scene, cam); R.readRenderTargetPixels(rt, 0, 0, W, H, px); const n = new Uint32Array(parts.length); for (let i = 0; i < px.length; i += 4) { const k = px[i]+px[i+1]*256; if (k) n[k-1]++; } n.forEach((v, i) => { if (v > best[i]) best[i] = v; }); }
    if (a % 45 === 0) await new Promise(r => setTimeout(r));
  }
  R.setRenderTarget(null); R.setClearColor(cc, ca); scene.background = bg; keep.forEach(([m, k]) => { m.material = k; }); shown.forEach(([o, v]) => { o.visible = v; }); T.draw();
  const tri = p => p.m.reduce((s, [m]) => s+m.geometry.index.count/3, 0);
  window.OUT = parts.map((p, i) => [p.o.userData.name || p.o.name, best[i], tri(p), p.d.part]).filter(r => r[1] > 0).sort((x, y) => y[1]-x[1]);
  // The names for src/page/outside.json: easy to see for their weight in triangles
  window.OUTNAMES = OUT.filter(r => r[1] >= 60 && r[1]/r[2] >= .012).map(r => r[0]).sort();
})();
