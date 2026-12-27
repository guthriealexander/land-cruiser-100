// Makes the three files that the page downloads from viewer/parts.glb and viewer/parts2.glb:
//   outside.glb   the parts that a person can see from outside (src/page/outside.json). The page shows them first.
//   inside.glb and inside2.glb   all other parts, in two files because of the size limit for one file
// Shapes do not change. The tool compares every number and every triangle with the original files.
// run: node src/tools/split_view.mjs
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {spawn} from 'node:child_process';
import {fileURLToPath} from 'node:url';
import {MeshoptDecoder} from '../vendor/meshoptimizer/meshopt_decoder_reference.mjs';

const at = p => fileURLToPath(new URL(p, import.meta.url)), V = n => at('../../viewer/'+n), EXT = 'KHR_meshopt_compression';
const SIZE = {SCALAR: 1, VEC3: 3}, BYTES = {5120: 1, 5122: 2, 5123: 2, 5125: 4};

function read(file) {
  const raw = fs.readFileSync(file), end = 20+raw.readUInt32LE(12), doc = JSON.parse(raw.toString('utf8', 20, end)), bin = raw.subarray(end+8);
  const views = doc.bufferViews.map(v => {
    const e = v.extensions?.[EXT]; if (!e) return new Uint8Array(bin.subarray(v.byteOffset || 0, (v.byteOffset || 0)+v.byteLength));
    const out = new Uint8Array(e.count*e.byteStride); MeshoptDecoder.decodeGltfBuffer(out, e.count, e.byteStride, bin.subarray(e.byteOffset, e.byteOffset+e.byteLength), e.mode, e.filter); return out;
  });
  const data = j => { const a = doc.accessors[j], v = doc.bufferViews[a.bufferView], s = v.byteStride || BYTES[a.componentType]*SIZE[a.type], o = a.byteOffset || 0; return {a, s, target: v.target, u: views[a.bufferView].subarray(o, o+s*a.count)}; };
  return {doc, data};
}

function write(file, nodes, scene) {
  const J = {asset: {version: '2.0', generator: 'land-cruiser-100 split_view.mjs'}, extensionsUsed: ['KHR_mesh_quantization'], extensionsRequired: ['KHR_mesh_quantization'], scene: 0, scenes: [{nodes: nodes.map((_, i) => i), ...(scene ? {extras: scene} : {})}], nodes: [], meshes: [], materials: [], accessors: [], bufferViews: []};
  const bin = [], mats = new Map(); let at = 0;
  const put = ({a, s, target, u}) => {
    const pad = (4-at%4)%4; bin.push(Buffer.alloc(pad)); at += pad; J.bufferViews.push({buffer: 0, byteOffset: at, byteLength: u.length, target, ...(target === 34962 ? {byteStride: s} : {})}); bin.push(Buffer.from(u)); at += u.length;
    const {byteOffset, ...rest} = a; J.accessors.push({...rest, bufferView: J.bufferViews.length-1}); return J.accessors.length-1;
  };
  for (const {f, node, i} of nodes) {
    const n = {...node, extras: {...node.extras, i}};
    if (node.mesh !== undefined) {
      n.mesh = J.meshes.length;
      J.meshes.push({primitives: f.doc.meshes[node.mesh].primitives.map(p => { const m = f.doc.materials[p.material], k = JSON.stringify(m); if (!mats.has(k)) { mats.set(k, J.materials.length); J.materials.push(m); } return {attributes: {POSITION: put(f.data(p.attributes.POSITION)), NORMAL: put(f.data(p.attributes.NORMAL))}, indices: put(f.data(p.indices)), material: mats.get(k)}; })});
    }
    J.nodes.push(n);
  }
  const end = (4-at%4)%4; bin.push(Buffer.alloc(end)); at += end; J.buffers = [{byteLength: at}];
  let j = Buffer.from(JSON.stringify(J)); j = Buffer.concat([j, Buffer.alloc((4-j.length%4)%4, 32)]);
  const h = Buffer.alloc(20), b = Buffer.alloc(8); [0x46546c67, 2, 28+j.length+at, j.length, 0x4e4f534a].forEach((q, i) => h.writeUInt32LE(q, 4*i)); b.writeUInt32LE(at); b.writeUInt32LE(0x004e4942, 4);
  fs.writeFileSync(file, Buffer.concat([h, j, b, ...bin]));
}

// A triangle list as vertex data, starting at its smallest corner, so that a new vertex order or a turned triangle still compares as equal.
function shape(f, node) {
  return f.doc.meshes[node.mesh].primitives.map(p => {
    const P = f.data(p.attributes.POSITION), N = f.data(p.attributes.NORMAL), I = f.data(p.indices), c = Buffer.from(I.u), k = BYTES[I.a.componentType], n = I.a.count, key = new Array(n), out = [];
    const v = i => { const a = Buffer.from(P.u.buffer, P.u.byteOffset+i*P.s, 6), b = Buffer.from(N.u.buffer, N.u.byteOffset+i*N.s, 3); return a.readInt16LE(0)*2**32+(a.readUInt16LE(2)*65536+a.readUInt16LE(4))+'/'+((b[0] << 16)+(b[1] << 8)+b[2]); };
    for (let i = 0; i < n; i++) key[i] = v(k === 4 ? c.readUInt32LE(i*4) : c.readUInt16LE(i*2));
    for (let i = 0; i < n; i += 3) { const [x, y, z] = [key[i], key[i+1], key[i+2]]; out.push(x <= y && x <= z ? x+y+z : y <= x && y <= z ? y+z+x : z+x+y); }
    return {t: out, m: JSON.stringify(f.doc.materials[p.material])};
  });
}

const src = ['parts.glb', 'parts2.glb'].map(n => read(V(n))), want = new Set(JSON.parse(fs.readFileSync(at('../page/outside.json'), 'utf8')));
const all = []; for (const f of src) for (const k of f.doc.scenes[0].nodes) all.push({f, node: f.doc.nodes[k], i: all.length});
assert(all.every(n => !n.node.children), 'a part has child nodes');
const cost = n => n.node.mesh === undefined ? 0 : n.f.doc.meshes[n.node.mesh].primitives.reduce((s, p) => s+n.f.data(p.attributes.POSITION).u.length+n.f.data(p.attributes.NORMAL).u.length+n.f.data(p.indices).u.length, 0);
const first = all.filter(n => want.has(n.node.name)), rest = all.filter(n => !want.has(n.node.name)), total = rest.reduce((s, n) => s+cost(n), 0);
const gone = [...want].filter(n => !all.some(q => q.node.name === n)); if (gone.length) console.log('In outside.json but not in the model:', gone.slice(0, 20).join(', '), gone.length);
let sum = 0; const cut = rest.findIndex(n => (sum += cost(n)) > total/2);
const files = [['outside.glb', first], ['inside.glb', rest.slice(0, cut)], ['inside2.glb', rest.slice(cut)]];
// The parent writes and starts one process for each file. Each process packs its file and compares it with the originals.
const only = process.argv[2];
if (!only) {
for (const [n, l] of files) write(V(n), l, n === 'outside.glb' ? src[0].doc.scenes[0].extras : null);
const run = (...a) => new Promise((ok, no) => spawn(process.execPath, a, {stdio: 'inherit'}).on('exit', c => c ? no(Error(a.join(' '))) : ok()));
assert(files.reduce((s, [, l]) => s+l.length, 0) === all.length && new Set(files.flatMap(([, l]) => l)).size === all.length, 'a part is missing or double');
await Promise.all(files.map(async ([n]) => { await run(at('pack_view.mjs'), V(n)); await run(fileURLToPath(import.meta.url), n); }));
console.log('split', files.map(([n, l]) => `${n} ${l.length}`).join(', '));
} else {

let parts = 0, tris = 0;
for (const [n, l] of files.filter(([n]) => n === only)) {
  const g = read(V(n)); assert(fs.statSync(V(n)).size < 32*2**20, n+' is too large');
  for (const node of g.doc.nodes) {
    const o = all[node.extras.i], {i, ...ex} = node.extras; assert.deepEqual({...node, mesh: 0, extras: ex}, {...o.node, mesh: 0, extras: o.node.extras}); o.seen = (o.seen || 0)+1; if (node.mesh === undefined) continue;
    const a = shape(o.f, o.node), b = shape(g, node); parts++; assert.equal(a.length, b.length);
    a.forEach((p, k) => { assert.equal(p.m, b[k].m); assert.equal(p.t.length, b[k].t.length); for (let q = 0; q < p.t.length; q++) if (p.t[q] !== b[k].t[q]) throw Error(node.name+': triangle '+q+' is different'); tris += p.t.length; });
  }
  assert.equal(g.doc.nodes.length, l.length);
}
assert(all.every(n => !(n.seen > 1)), 'a part is double');
console.log('checked', only, parts, 'parts,', tris, 'triangles');
}
