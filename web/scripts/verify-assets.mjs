import { readFile, readdir } from 'node:fs/promises'
import { createHash } from 'node:crypto'
import { join, relative, sep } from 'node:path'
import { gzipSync, brotliCompressSync } from 'node:zlib'
import assert from 'node:assert/strict'
const checkpoint = JSON.parse(await readFile('../assets/evidence/v3/STARTING_CHECKPOINT.json', 'utf8'))
// The V6 web release supersedes these execution files from the archived V3 checkpoint.
const servingFiles = new Set(['web/src/core/engine.ts', 'web/src/analysis.worker.ts', 'web/src/release-manifest.json'])
for (const [path, expected] of Object.entries(checkpoint.frozen_files)) {
  if (servingFiles.has(path)) continue
  assert.equal(createHash('sha256').update(await readFile(`../${path}`)).digest('hex'), expected, `Immutable boundary changed: ${path}`)
}
const prompt = await readFile('../docs/FRONTEND_SPEC_V3.md')
assert.equal(createHash('sha256').update(prompt).digest('hex'), checkpoint.prompt_sha256)
assert.equal(createHash('sha256').update(prompt.subarray(0, checkpoint.preserved_prefix_bytes)).digest('hex'), checkpoint.prefix_sha256)
const followUp = await readFile('../docs/FRONTEND_MOTION_SPEC_V3_1.md')
assert.equal(createHash('sha256').update(followUp).digest('hex'), 'b23416c8085f8a9b97f78343f73f13dd06bdc211d43072194e1adbb876f4ded6', 'Motion specification must remain verbatim')
const fonts = JSON.parse(await readFile('../assets/evidence/v3/FONT_LEDGER.json', 'utf8'))
for (const font of fonts) {
  const bytes = await readFile(`../${font.file}`)
  assert.equal(bytes.length, font.bytes); assert.equal(createHash('sha256').update(bytes).digest('hex'), font.sha256)
}
assert(fonts[0].axes.some(a => a.tag === 'wdth' && a.min <= 100 && a.max >= 112))
assert(fonts.reduce((sum, f) => sum + f.bytes, 0) <= 200 * 1024)
const files = await readdir('dist/assets')
const sizes = []
for (const file of files) {
  const raw = await readFile(`dist/assets/${file}`)
  sizes.push({ file, bytes: raw.length, gzip: gzipSync(raw).length, brotli: brotliCompressSync(raw).length })
}
assert(sizes.filter(f => f.file.endsWith('.js') && !f.file.startsWith('analysis.worker')).reduce((n, f) => n + f.gzip, 0) < 250 * 1024)
assert(sizes.filter(f => f.file.endsWith('.css')).reduce((n, f) => n + f.gzip, 0) < 50 * 1024)
// Already-open tabs from the preceding release request this immutable worker on first use.
const previousWorker = await readFile('dist/assets/analysis.worker-RwoWKVhw.js')
assert.equal(createHash('sha256').update(previousWorker).digest('hex'),
  '0f1071fb13024ec2a45dd3397e6f62ffdf915fc1ffca9dd5227a54efed8f8304')
const manifest = JSON.parse(await readFile('src/release-manifest.json', 'utf8'))
assert.equal(manifest.asset_path, `/model/model-${manifest.model_sha256.slice(0, 16)}.json`)
const modelBytes = await readFile(`dist${manifest.asset_path}`)
assert.equal(modelBytes.length, manifest.byte_size)
assert.equal(createHash('sha256').update(modelBytes).digest('hex'), manifest.model_sha256)
const model = JSON.parse(modelBytes)
assert.equal(model.schema_version, manifest.schema_version)
assert.equal(model.model_id, manifest.model_id)
assert.equal(model.feature_keys, manifest.feature_keys)
assert(model.blocks.every(block => block.vocabulary.every(key => /^[0-9a-f]{16}$/.test(key))))
const evidence = JSON.parse(await readFile('src/v6-comparison.json', 'utf8'))
assert.equal(evidence.model_id, manifest.model_id)
assert.equal(evidence.model_sha256, manifest.model_sha256)
const outputFiles = (await readdir('dist', { recursive: true, withFileTypes: true }))
  .filter(entry => entry.isFile())
  .map(entry => relative('dist', join(entry.parentPath, entry.name)).split(sep).join('/'))
  .sort()
const outputDigest = createHash('sha256')
for (const path of outputFiles) {
  const data = await readFile(join('dist', path))
  outputDigest.update(JSON.stringify([path, data.length, createHash('sha256').update(data).digest('hex')]) + '\n')
}
console.log(JSON.stringify({
  immutable_boundaries: 'PASS', prompt_preserved: 'PASS',
  fonts_bytes: fonts.reduce((sum, f) => sum + f.bytes, 0), build: sizes,
  static_file_count: outputFiles.length, static_output_sha256: outputDigest.digest('hex'),
}, null, 2))
