/** Read-only host adapter. Original implementation stays byte-identical in vendor/. */
import { readFile, stat } from 'node:fs/promises';
import { createHash } from 'node:crypto';
import { pathToFileURL } from 'node:url';
import { inspectGlb } from './vendor/opengame/game-glb-inspect.mjs';
import { glbContainer } from './glb-container.mjs';

export const sha256 = bytes => createHash('sha256').update(bytes).digest('hex');

// Keep the upstream sampler scope, but retain the actual time origin before rounding.
function sampleRange(clip, doc, bin) {
  const buffer = doc.buffers?.[0];
  let start = Infinity, end = -Infinity, complete = true;
  for (const { input } of clip.samplers) {
    const a = doc.accessors?.[input], view = doc.bufferViews?.[a?.bufferView];
    if (!Number.isSafeInteger(input) || !Number.isSafeInteger(a?.bufferView) ||
        a.type !== 'SCALAR' || a.componentType !== 5126 || a.sparse || view?.buffer !== 0 || buffer?.uri) {
      throw Error('Unsupported animation time accessor');
    }
    const base = view.byteOffset ?? 0, offset = a.byteOffset ?? 0, stride = view.byteStride ?? 4;
    if (!Number.isSafeInteger(offset) || offset < 0 || offset % 4 || base % 4 ||
        !Number.isSafeInteger(stride) || stride < 4 || stride % 4) {
      throw Error('Invalid animation time accessor layout');
    }
    if (!bin || !Number.isSafeInteger(buffer?.byteLength) || base + view.byteLength > buffer.byteLength ||
        (a.count && offset + (a.count - 1) * stride + 4 > view.byteLength)) {
      throw Error('Truncated animation time accessor');
    }
    // A partial range would look authoritative. Never fill missing samples from min/max.
    if (!a.count || view.extensions?.EXT_meshopt_compression || view.extensions?.KHR_meshopt_compression) complete = false;
    let last = -Infinity;
    for (let i = 0; i < a.count; i++) {
      const v = bin.readFloatLE(base + offset + i * stride);
      if (!Number.isFinite(v) || v < 0 || v <= last) throw Error('Animation times must be finite, nonnegative and increasing');
      if (i === 0) start = Math.min(start, v);
      last = v;
    }
    end = Math.max(end, last);
  }
  return complete && Number.isFinite(start)
    ? { start_seconds: start, end_seconds: end, span_seconds: end - start }
    : { start_seconds: null, end_seconds: null, span_seconds: null };
}

export function inspect(bytes) {
  if (!Buffer.isBuffer(bytes)) throw Error('Invalid GLB 2 header');
  const { document:doc, binary } = glbContainer(bytes);
  const bin=binary?Buffer.from(binary.buffer,binary.byteOffset,binary.byteLength):undefined;
  const unsupported = [];
  if ((doc.buffers || []).some(b => b.uri)) unsupported.push('external_or_data_buffers');
  if ((doc.images || []).some(b => b.uri && !b.uri.startsWith('data:'))) unsupported.push('external_images_not_fetched');
  if ((doc.extensionsRequired || []).some(x => /compression|meshopt/i.test(x))) unsupported.push('compressed_geometry_not_decoded');
  for (const view of doc.bufferViews || []) {
    if (!Number.isSafeInteger(view.byteLength) || view.byteLength < 0 || !Number.isSafeInteger(view.byteOffset ?? 0) || (view.byteOffset ?? 0) < 0) throw Error('Invalid buffer view range');
    if ((view.buffer ?? 0) === 0 && !doc.buffers?.[0]?.uri && (!bin || (view.byteOffset ?? 0) + view.byteLength > bin.length)) throw Error('Truncated embedded buffer');
  }
  for (const a of doc.accessors || []) {
    if (!Number.isSafeInteger(a.count) || a.count < 0) throw Error('Invalid accessor count');
    if (a.sparse) unsupported.push('sparse_accessors_not_decoded');
    for (const key of ['min', 'max']) if (a[key] && !a[key].every(Number.isFinite)) throw Error('Nonfinite accessor bounds');
  }
  const ranges = (doc.animations ?? []).map(clip => sampleRange(clip, doc, bin));
  const raw = inspectGlb(bytes);
  const { bounds, advisories, ...structure } = raw;
  return { schema: 'game-glb-inspection-v1', status: unsupported.length ? 'partial' : 'inspected', source_sha256: sha256(bytes),
    structure, animation_time_ranges: structure.animations.map(({ name }, index) => ({ index, name, ...ranges[index] })),
    mesh_space_bounds: bounds, unsupported: [...new Set(unsupported)], upstream_advisories: advisories || [],
    scope: { readonly: true, network: false, geometry_decoded: false, world_bounds_verified: false, grounding_verified: false, license_verified: false, renderer_verified: false },
    notes: ['Mesh-space POSITION bounds omit node transforms, skinning and animation; verify feet/scale in the target engine.', 'Upstream advisories describe its own Studio; no transcoding or CSP check is performed here.'] };
}
export async function inspectFile(file) {
  if (typeof file !== 'string' || !/\.glb$/i.test(file) || /^[\\/]{2}|:\/\//.test(file) ||
      !(await stat(file)).isFile()) throw Error('Expected a local GLB file');
  const bytes = await readFile(file), result = inspect(bytes);
  if (sha256(await readFile(file)) !== result.source_sha256) throw Error('Input changed during inspection');
  return { ...result, input_unchanged: true };
}
if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  try {
    if (process.argv.length !== 3) throw Error('Usage: node glb-inspect.mjs model.glb');
    const result = await inspectFile(process.argv[2]); console.log(JSON.stringify(result, null, 2));
    if (result.status === 'partial') process.exitCode = 2;
  } catch (e) { console.error(JSON.stringify({ status: 'invalid', error: e.message })); process.exitCode = 1; }
}
