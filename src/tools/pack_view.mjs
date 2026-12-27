// Lossless bufferView compression of the two quantized real-time GLBs.
// Interchange GLB and Blender model stay native. The short reference
// decoder that runs here is also included in the assembled page.
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {MeshoptEncoder} from '../vendor/meshoptimizer/meshopt_encoder.mjs';
import {MeshoptDecoder} from '../vendor/meshoptimizer/meshopt_decoder_reference.mjs';

// The bundled Three.js loader and pure JS decoder support KHR v1. Keep
// the independent distribution GLB uncompressed for older authoring tools.
// Readable background at KhronosGroup/glTF, KHR_meshopt_compression.
const ext = 'KHR_meshopt_compression';
function compact(u,count,stride,mode){
  if(mode!=='ATTRIBUTES') return MeshoptEncoder.encodeGltfBuffer(u,count,stride,mode,0);
  return MeshoptEncoder.encodeVertexBufferLevel(u,count,stride,3,1);
}
// Compare the exporter order with first-use vertex order. Never change
// the order of faces, which can affect transparency and part picking.
// Triangle mode may rotate the starting corner, preserving winding.
const aligned=n=>Math.ceil(n/4)*4;
function encodeViews(doc,data){
  const packed=new Map();
  const buffer=j=>{
    const a=doc.accessors[j], i=a.bufferView,v=doc.bufferViews[i];
    assert.equal(v.buffer,0);
    assert.equal(a.byteOffset||0,0);
    assert(!packed.has(i),'unexpected shared view');
    const s=v.byteStride || (a.componentType===5125?4:2);
    assert.equal(v.byteLength,s*a.count);
    return {i,s,count:a.count,u:data.subarray(v.byteOffset,v.byteOffset+v.byteLength)};
  };
  function encode(row,u,mode){
    const {s,count}=row;
    const bytes=compact(u,count,s,mode);
    return {...row,u,bytes,mode};
  }
  function candidate(pos,nor,idx){
    const ind=encode(idx,idx.u,'INDICES'), tri=encode(idx,idx.u,'TRIANGLES');
    const views=[encode(pos,pos.u,'ATTRIBUTES'),encode(nor,nor.u,'ATTRIBUTES'),
      aligned(tri.bytes.length)<aligned(ind.bytes.length)?tri:ind];
    return {views,n:views.reduce((sum,v)=>sum+aligned(v.bytes.length),0)};
  }
  function indices(s,u){
    return s===4?new Uint32Array(u.buffer,u.byteOffset,u.byteLength/4):
                 new Uint16Array(u.buffer,u.byteOffset,u.byteLength/2);
  }
  for (const mesh of doc.meshes) for (const prim of mesh.primitives) {
    const p=buffer(prim.attributes.POSITION), n=buffer(prim.attributes.NORMAL), ix=buffer(prim.indices);
    assert.equal(p.count,n.count);
    assert.equal(ix.count%3,0);
    assert.equal(prim.mode??4,4);
    const src=indices(ix.s,ix.u), map=new Int32Array(p.count).fill(-1);
    const order=new Uint32Array(p.count), seq=new src.constructor(src.length);
    let next=0;
    for(let j=0;j<src.length;j++){
      const x=src[j];
      if(map[x]===-1){order[next]=x;map[x]=next++;}
      seq[j]=map[x];
    }
    assert.equal(next,p.count);
    function reorder(v){
      const u=new Uint8Array(v.u.length);
      for(let j=0;j<order.length;j++){
        const a=order[j]*v.s, b=j*v.s;
        for(let k=0;k<v.s;k++)u[b+k]=v.u[a+k];
      }
      return {...v,u};
    }
    const initial=candidate(p,n,ix);
    const alt=candidate(reorder(p),reorder(n),{...ix,u:new Uint8Array(seq.buffer)});
    const best=alt.n<initial.n?alt:initial;
    // Decode using the actual browser decoder. Verify every attribute
    // byte against the original vertex and every oriented triangle,
    // including repeated indices and material boundaries.
    for(const v of best.views){
      const out=new Uint8Array(v.u.length);
      MeshoptDecoder.decodeGltfBuffer(out,v.count,v.s,v.bytes,v.mode);
      if(v.mode==='ATTRIBUTES'){
        const original=v.i===p.i?p:n;
        if(best===initial)assert.equal(Buffer.compare(original.u,out),0);
        else for(let j=0;j<v.count;j++){
          const a=order[j]*v.s,b=j*v.s;
          for(let k=0;k<v.s;k++)if(out[b+k]!==original.u[a+k])
            throw Error('meshopt vertex mismatch at view '+v.i);
        }
      }else{
        const decoded=indices(v.s,out);
        const old=k=>best===initial?decoded[k]:order[decoded[k]];
        for(let j=0;j<src.length;j+=3){
          const a=old(j),b=old(j+1),c=old(j+2);
          const x=src[j],y=src[j+1],z=src[j+2];
          if(!(a===x&&b===y&&c===z || a===y&&b===z&&c===x || a===z&&b===x&&c===y))
            throw Error('meshopt face mismatch at view '+v.i+' index '+j);
        }
      }
      packed.set(v.i,v);
    }
  }
  assert.equal(packed.size,doc.bufferViews.length);
  return packed;
}
// glTF permits accessors of the same kind to share a view. Pack short
// position, normal and index streams separately, keeping byteStride on
// vertex attributes and never on the parent index view. Limit batch sizes
// so a small accessory does not have to decode a whole vehicle. Each
// accessor keeps its own local vertex indices, bounds and node transform.
function combineViews(doc,encoded){
  const groups=[], pending=new Map();
  const original=doc.bufferViews;
  const views=[], batches=[];
  let fallback=0;
  for(const a of doc.accessors){
    const v=original[a.bufferView], entry=encoded.get(a.bufferView);
    const {s,mode}=entry;
    const key=[v.target,a.componentType,s,mode].join('/');
    let group=pending.get(key);
    if(!group || group.size+v.byteLength>262144){
      group={size:0,s,mode,target:v.target,records:[]};
      groups.push(group);
      pending.set(key,group);
    }
    group.records.push({a,entry});
    group.size+=entry.u.byteLength;
  }
  for(const {s,mode,target,size,records} of groups){
    const count=size/s;
    const combined=new Uint8Array(size);
    let offset=0;
    for(const {a,entry} of records){
      assert.equal(a.count*s,entry.u.byteLength);
      assert.equal(offset%s,0);
      assert.equal(entry.mode,mode);
      a.bufferView=views.length;
      if(offset)a.byteOffset=offset;
      combined.set(entry.u,offset);
      offset+=entry.u.byteLength;
    }
    const view={buffer:1,byteOffset:fallback,byteLength:size,target};
    if(target===34962)view.byteStride=s;
    else assert.equal(target,34963);
    const bytes=records.length===1?records[0].entry.bytes:
      compact(combined,count,s,mode);
    const out=new Uint8Array(size);
    MeshoptDecoder.decodeGltfBuffer(out,count,s,bytes,mode);
    // Check the final offsets and the bytes actually sent to the viewer.
    // For TRIANGLES, comparing oriented triples allows only cyclic rotation.
    for(const {a,entry} of records){
      const start=a.byteOffset||0, u=entry.u;
      if(mode==='TRIANGLES'){
        const Type=s===2?Uint16Array:Uint32Array;
        const x=new Type(u.buffer,u.byteOffset,a.count), y=new Type(out.buffer,start,a.count);
        for(let j=0;j<a.count;j+=3){
          const i=x[j], k=x[j+1], l=x[j+2], p=y[j], q=y[j+1], r=y[j+2];
          if(!(p===i&&q===k&&r===l || p===k&&q===l&&r===i || p===l&&q===i&&r===k))
            throw Error('Batched triangle mismatch at view '+views.length+' index '+j);
        }
      }else assert.equal(Buffer.compare(u,out.subarray(start,start+u.length)),0);
    }
    batches.push({s,mode,count,bytes});
    views.push(view);
    fallback+=aligned(size);
  }
  doc.bufferViews=views;
  return {batches,fallback};
}
function pack(file) {
  const raw = fs.readFileSync(file);
  assert.equal(raw.readUInt32LE(0), 0x46546c67);
  assert.equal(raw.readUInt32LE(4), 2);
  assert.equal(raw.readUInt32LE(8), raw.length);
  const end = 20 + raw.readUInt32LE(12);
  const doc = JSON.parse(raw.toString('utf8',20,end));
  if (doc.extensionsRequired.some(k=>k===ext||k==='EXT_meshopt_compression')) return;
  assert.equal(doc.buffers.length, 1);
  assert.equal(raw.readUInt32LE(end+4), 0x004e4942);
  const data = raw.subarray(end+8);
  const encoded=encodeViews(doc,data);
  const {batches,fallback}=combineViews(doc,encoded);
  let cursor=0,checked=0;
  const out=[];
  for (const [i,v] of doc.bufferViews.entries()) {
    const {s:stride,count,mode,bytes}=batches[i];
    checked+=v.byteLength;
    v.buffer=1;
    v.extensions={[ext]:{buffer:0,byteOffset:cursor,byteLength:bytes.byteLength,
                         byteStride:stride,count,mode}};
    const pad=(4-(bytes.byteLength%4))%4;
    out.push(bytes,Buffer.alloc(pad));
    cursor+=bytes.byteLength+pad;
  }
  doc.buffers=[{byteLength:cursor},{byteLength:fallback,extensions:{[ext]:{fallback:true}}}];
  doc.extensionsUsed.push(ext);
  doc.extensionsRequired.push(ext);
  const json=Buffer.from(JSON.stringify(doc));
  const pad=(4-json.length%4)%4;
  const length=28+json.length+pad+cursor;
  const head=Buffer.alloc(20);
  const bin=Buffer.alloc(8);
  [0x46546c67,2,length,json.length+pad,0x4e4f534a].forEach((q,i)=>head.writeUInt32LE(q,4*i));
  bin.writeUInt32LE(cursor);
  bin.writeUInt32LE(0x004e4942,4);
  const result=Buffer.concat([head,json,Buffer.alloc(pad,32),bin,...out]);
  assert.equal(result.length,length);
  assert(result.length<raw.length,'Unexpected compressor expansion');
  const temp=file+'.packing';
  fs.writeFileSync(temp,result);
  fs.renameSync(temp,file);
  console.log('meshopt',file,raw.length,'->',length,'verified',encoded.size,'accessors,',doc.bufferViews.length,'views,',checked,'bytes');
}
await MeshoptEncoder.ready;
assert(process.argv.length>2);
for (const file of process.argv.slice(2)) pack(file);
