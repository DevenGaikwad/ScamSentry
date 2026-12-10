import { readFileSync } from 'node:fs'
import { expect,it } from 'vitest'
import { ResearchBlocks } from '../src/core/research-blocks'
const pack = JSON.parse(readFileSync(new URL('../../ml/artifacts/parity/research_blocks_synthetic_v2.json', import.meta.url), 'utf8'))

it('real synthetic word and hybrid exports match all intermediate estimates', () => {
  for (const item of pack.models) {
    const model = new ResearchBlocks(item.bundle)
    for (const fixture of item.fixtures) {
      const actual = model.predict(fixture.text)
      expect(actual.normalized).toBe(fixture.expected.normalized)
      expect(actual.active_count).toBe(fixture.expected.active_count)
      expect(actual.norm).toBeCloseTo(fixture.expected.norm, 8)
      for (const key of ['logits', 'probabilities', 'block_norms'] as const) {
        expect(actual[key]).toHaveLength(fixture.expected[key].length)
        actual[key].forEach((value, index) => expect(value).toBeCloseTo(fixture.expected[key][index], 8))
      }
    }
  }
})

it.each([
  ['schema', { schema_version: 3 }],
  ['model identifier', { model_id: '' }],
  ['class order', { classes: ['smishing-like', 'promotional-or-spam', 'ordinary'] }],
  ['declared normalization', { final_l2: undefined }],
  ['coefficient width', { coefficients: [[0], [0], [0]] }],
  ['intercept', { intercept: [0, 0, Number.NaN] }],
  ['temperature', { temperature: 0 }],
  ['policy', { policy: { version: 'ordinal_v1', confidence: '0.6', margin: 0.18 } }],
])('rejects an invalid research %s before scoring', (_name, change) => {
  expect(() => new ResearchBlocks({ ...pack.models[0].bundle, ...change })).toThrow()
})

it.each([
  ['feature definition', { feature_version: 'unregistered_v1' }],
  ['n-gram contract', { ngram_range: [1, 5] }],
  ['sublinear TF', { sublinear_tf: false }],
  ['L2 normalization', { l2_normalize: false }],
  ['vocabulary', { vocabulary: ['', ''] }],
  ['IDF alignment', { idf: [] }],
  ['weight', { weight: Number.POSITIVE_INFINITY }],
])('rejects an invalid block %s before scoring', (_name, change) => {
  const bundle = pack.models[0].bundle
  expect(() => new ResearchBlocks({
    ...bundle,
    blocks: [{ ...bundle.blocks[0], ...change }],
  })).toThrow()
})

it('requires unique feature block kinds', () => {
  const bundle = pack.models[0].bundle
  const block = bundle.blocks[0]
  expect(() => new ResearchBlocks({
    ...bundle,
    blocks: [block, block],
    coefficients: bundle.coefficients.map((row: number[]) => [...row, ...row]),
  })).toThrow()
})

it('retains validated parameters across later changes to the source object', () => {
  const bundle = structuredClone(pack.models[0].bundle)
  const fixture = pack.models[0].fixtures[0]
  const model = new ResearchBlocks(bundle)
  const expected = model.predict(fixture.text)
  bundle.intercept[0] += 100
  expect(model.predict(fixture.text)).toEqual(expected)
})
