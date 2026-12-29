import { test } from 'node:test';
import assert from 'node:assert/strict';
import { mkdtemp, writeFile, readFile, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { inspect, inspectFile } from './glb-inspect.mjs';
function glb(doc, values) {
  const text = Buffer.from(JSON.stringify({asset:{version:'2.0'}, ...doc}));
  const j = Buffer.alloc(Math.ceil(text.length / 4) * 4, 32); text.copy(j);
  const bin = values && Buffer.from(new Float32Array(values).buffer);
  const out = Buffer.alloc(12 + 8 + j.length + (bin ? 8 + bin.length : 0));
  out.write('glTF'); out.writeUInt32LE(2,4); out.writeUInt32LE(out.length,8); out.writeUInt32LE(j.length,12); out.writeUInt32LE(0x4e4f534a,16); j.copy(out,20);
  if(bin){const p=20+j.length;out.writeUInt32LE(bin.length,p);out.writeUInt32LE(0x004e4942,p+4);bin.copy(out,p+8);} return out;
}
test('structure does not claim world grounding',()=>{const r=inspect(glb({meshes:[{primitives:[{attributes:{POSITION:0}}]}],accessors:[{type:'VEC3',count:3,min:[-1,0,0],max:[1,2,1]}],nodes:[{translation:[0,50,0]}],scenes:[{nodes:[0]}]}));assert.equal(r.structure.triangleCount,1);assert.equal(r.mesh_space_bounds.minY,0);assert.equal(r.scope.grounding_verified,false);});
test('bad header and chunks rejected',()=>{assert.throws(()=>inspect(Buffer.from('bad')));const b=glb({});b.writeUInt32LE(100000,12);assert.throws(()=>inspect(b),/chunk/);});
test('external/sparse reported partial and never fetched',()=>{const r=inspect(glb({buffers:[{uri:'https://invalid.example/a.bin'}],accessors:[{count:0,sparse:{count:0}}]}));assert.equal(r.status,'partial');assert.equal(r.scope.network,false);});
test('invalid animation time rejects rather than claiming duration',()=>{const doc={buffers:[{byteLength:8}],bufferViews:[{buffer:0,byteLength:8}],accessors:[{bufferView:0,type:'SCALAR',componentType:5126,count:2}],animations:[{samplers:[{input:0}]}]};assert.throws(()=>inspect(glb(doc,[0,NaN])),/finite/);assert.throws(()=>inspect(glb(doc,[1,0])),/increasing/);assert.equal(inspect(glb(doc,[0,1])).structure.animations[0].duration,1);});
test('file bytes unchanged',async()=>{const d=await mkdtemp(join(tmpdir(),'glb-readonly-'));try{const b=glb({});const f=join(d,'model.glb');await writeFile(f,b);assert.equal((await inspectFile(f)).input_unchanged,true);assert.deepEqual(await readFile(f),b);}finally{await rm(d,{recursive:true});}});

function sweep() {
  return {
    buffers: [{byteLength: 8}], bufferViews: [{buffer: 0, byteLength: 8}],
    accessors: [{bufferView: 0, type: 'SCALAR', componentType: 5126, count: 2, min: [0], max: [2]}],
    animations: [{name: 'Sweep', samplers: [{input: 0}]}]
  };
}

test('equal legacy durations can start at different seconds despite identical accessor bounds', () => {
  for (const offset of [0, 1 / 24]) {
    const r = inspect(glb(sweep(), [offset, 2 + offset]));
    const start = Math.fround(offset), end = Math.fround(2 + offset);
    assert.equal(r.schema, 'game-glb-inspection-v1');
    assert.equal(r.status, 'inspected');
    assert.deepEqual(r.structure.animations, [{name: 'Sweep', duration: 2}]);
    assert.deepEqual(r.animation_time_ranges, [
      {index: 0, name: 'Sweep', start_seconds: start, end_seconds: end, span_seconds: end - start}
    ]);
  }
});

test('aggregate sampler bounds per clip, including offsets, stride, repeated names and a single key', () => {
  const d = sweep();
  d.buffers[0].byteLength = 32;
  d.bufferViews = [{buffer: 0, byteOffset: 4, byteLength: 16, byteStride: 8},
                   {buffer: 0, byteOffset: 20, byteLength: 12}];
  d.accessors = [{...d.accessors[0], byteOffset: 4}, {...d.accessors[0], bufferView: 1},
                 {...d.accessors[0], bufferView: 1, count: 1, byteOffset: 8}];
  d.animations[0].samplers.push({input: 1});
  d.animations.push({name: 'Sweep', samplers: [{input: 2}]});
  const r = inspect(glb(d, [-1, -1, 2, -1, 5, 1, 4, 7]));
  assert.deepEqual(r.animation_time_ranges, [
    {index: 0, name: 'Sweep', start_seconds: 1, end_seconds: 5, span_seconds: 4},
    {index: 1, name: 'Sweep', start_seconds: 7, end_seconds: 7, span_seconds: 0}
  ]);
  assert.deepEqual(r.structure.animations.map(a => a.duration), [4, 0]);
});

test('an empty or partly unmeasured clip has unknown bounds, not a key at zero', () => {
  assert.deepEqual(inspect(glb({})).animation_time_ranges, []);
  const d = sweep();
  d.accessors.push({...d.accessors[0], count: 0});
  d.animations[0].samplers.push({input: 1});
  d.animations.push({samplers: []});
  const r = inspect(glb(d, [1, 3]));
  assert.deepEqual(r.structure.animations, [{name: 'Sweep', duration: 2}, {name: 'clip-1', duration: 0}]);
  assert.deepEqual(r.animation_time_ranges, ['Sweep', 'clip-1'].map((name, index) =>
    ({index, name, start_seconds: null, end_seconds: null, span_seconds: null})));
});

test('an unrelated partial asset does not hide measured times, a compressed time view does', () => {
  const d = sweep();
  d.images = [{uri: 'https://invalid.example/not-fetched.png'}];
  const measured = inspect(glb(d, [1, 3]));
  assert.equal(measured.status, 'partial');
  assert.equal(measured.animation_time_ranges[0].start_seconds, 1);
  for (const name of ['EXT_meshopt_compression', 'KHR_meshopt_compression']) {
    d.extensionsRequired = [name];
    d.bufferViews[0].extensions = {[name]: {}};
    const r = inspect(glb(d, [1, 3]));
    assert.deepEqual(r.animation_time_ranges[0], {
      index: 0, name: 'Sweep', start_seconds: null, end_seconds: null, span_seconds: null
    });
    assert.equal(r.status, 'partial');
    assert.equal(r.scope.network, false);
  }
});

test('reject invalid time data and invalid addressing even if metadata looks plausible', () => {
  for (const times of [[-1, 1], [1, 1], [0, Infinity]]) {
    assert.throws(() => inspect(glb(sweep(), times)), /finite, nonnegative and increasing/);
  }
  for (const change of [
    d => { d.accessors[0].sparse = {count: 1}; },
    d => { d.buffers[0].uri = 'https://invalid.example/times.bin'; },
    d => { d.bufferViews[0].byteOffset = 4; d.bufferViews[0].byteLength = 4; d.accessors[0].byteOffset = -4; },
    d => { d.bufferViews[0].byteStride = 2; },
    d => { d.bufferViews[0].byteLength = 4; },
    d => { d.buffers[0].byteLength = 7; },
    d => { d.animations[0].samplers.push({input: 999}); }
  ]) {
    const d = sweep();
    change(d);
    assert.throws(() => inspect(glb(d, [0, 2])), /animation time accessor/i);
  }
});

test('standalone input is a local GLB path', async () => {
  for (const value of ['https://invalid.example/x.glb', '//host/x.glb', '\\\\host\\x.glb', 'clock.txt']) {
    await assert.rejects(inspectFile(value), /local GLB/);
  }
});
