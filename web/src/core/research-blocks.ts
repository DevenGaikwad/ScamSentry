/** Research-only schema 2. The production worker continues to use schema 1. */
import { minimize, normalize } from './engine'

const features = {
  char: { version: 'nfkc_ascii_ws_v1', range: [3, 5], separator: '' },
  word: { version: 'ascii_words_2plus_ngrams_v1', range: [1, 2], separator: ' ' },
} as const
const classes = ['ordinary', 'promotional-or-spam', 'smishing-like']

export interface Block {
  kind: keyof typeof features
  feature_version: string
  vocabulary: string[]
  idf: number[]
  weight: number
  ngram_range: number[]
  sublinear_tf: boolean
  l2_normalize: boolean
}

export interface BlockBundle {
  schema_version: number
  model_id: string
  classes: string[]
  normalizer: string
  privacy_transform: string
  final_l2: boolean
  blocks: Block[]
  coefficients: number[][]
  intercept: number[]
  temperature: number
  policy: { version: string; confidence: number; margin: number }
}

function finite(value: unknown): value is number {
  return typeof value === 'number' && Number.isFinite(value)
}

function positive(value: unknown): boolean {
  return finite(value) && value > 0
}

function vector(value: unknown, size: number, valid: (item: unknown) => boolean): boolean {
  return Array.isArray(value) && value.length === size && Array.from(value).every(valid)
}

function validateBundle(input: unknown): BlockBundle {
  if (!input || typeof input !== 'object') throw new Error('Invalid research contract')
  const bundle = input as BlockBundle
  if (bundle.schema_version !== 2 || bundle.final_l2 !== false ||
      bundle.normalizer !== features.char.version || bundle.privacy_transform !== 'typed_tokens_v1' ||
      typeof bundle.model_id !== 'string' || !bundle.model_id.trim() ||
      JSON.stringify(bundle.classes) !== JSON.stringify(classes) ||
      !Array.isArray(bundle.blocks) || bundle.blocks.length < 1 || bundle.blocks.length > 2) {
    throw new Error('Invalid research contract')
  }

  const kinds = new Set<Block['kind']>()
  let width = 0
  for (const block of bundle.blocks) {
    if (!block || (block.kind !== 'char' && block.kind !== 'word') || kinds.has(block.kind)) {
      throw new Error('Invalid research block kind')
    }
    const definition = features[block.kind]
    if (block.feature_version !== definition.version ||
        JSON.stringify(block.ngram_range) !== JSON.stringify(definition.range) ||
        block.sublinear_tf !== true || block.l2_normalize !== true) {
      throw new Error('Invalid research feature definition')
    }
    const terms = block.vocabulary
    if (!Array.isArray(terms) || terms.length < 1 || terms.length > 60000 ||
        Array.from(terms).some(term => typeof term !== 'string' || !term) ||
        new Set(terms).size !== terms.length ||
        !vector(block.idf, terms.length, positive) || !positive(block.weight)) {
      throw new Error('Invalid research block parameters')
    }
    kinds.add(block.kind)
    width += terms.length
  }
  if (!vector(bundle.intercept, classes.length, finite) ||
      !vector(bundle.coefficients, classes.length, row => vector(row, width, finite)) ||
      !positive(bundle.temperature)) {
    throw new Error('Invalid research score parameters')
  }
  const policy = bundle.policy
  if (!policy || policy.version !== 'ordinal_v1' ||
      ![policy.confidence, policy.margin].every(value => finite(value) && value >= 0 && value <= 1)) {
    throw new Error('Invalid research model policy')
  }
  return bundle
}

export class ResearchBlocks {
  private readonly bundle: BlockBundle
  private readonly maps: Map<string, number>[]

  constructor(input: unknown) {
    this.bundle = structuredClone(validateBundle(input))
    this.maps = this.bundle.blocks.map(block => new Map(block.vocabulary.map((term, index) => [term, index])))
  }

  predict(text: string) {
    const normalized = normalize(minimize(text))
    const weights = new Map<number, number>()
    const norms: number[] = []
    let offset = 0
    this.bundle.blocks.forEach((block, blockIndex) => {
      const definition = features[block.kind]
      const values = block.kind === 'char'
        ? Array.from(normalized)
        : (normalized.match(/[a-z]+(?:'[a-z]+)?/g) ?? []).filter(word => word.length >= 2)
      const counts = new Map<number, number>()
      for (let size = definition.range[0]; size <= definition.range[1]; size++) {
        for (let i = 0; i <= values.length - size; i++) {
          const term = values.slice(i, i + size).join(definition.separator)
          const index = this.maps[blockIndex].get(term)
          if (index !== undefined) counts.set(index, (counts.get(index) ?? 0) + 1)
        }
      }
      const raw = new Map<number, number>()
      let square = 0
      for (const [index, count] of counts) {
        const value = (1 + Math.log(count)) * block.idf[index]
        raw.set(index, value)
        square += value * value
      }
      const norm = Math.sqrt(square)
      if (!finite(norm)) throw new Error('Invalid research feature norm')
      norms.push(norm)
      if (norm) {
        for (const [index, value] of raw) weights.set(offset + index, value / norm * block.weight)
      }
      offset += block.vocabulary.length
    })
    const logits = this.bundle.coefficients.map((row, classIndex) => {
      let score = 0
      for (const [index, value] of weights) score += row[index] * value
      return this.bundle.intercept[classIndex] + score
    })
    const norm = Math.sqrt(Array.from(weights.values()).reduce((sum, value) => sum + value * value, 0))
    if (!logits.every(finite) || !finite(norm)) throw new Error('Invalid research score')
    const max = Math.max(...logits)
    const exps = logits.map(value => Math.exp((value - max) / this.bundle.temperature))
    const total = exps.reduce((sum, value) => sum + value, 0)
    return {
      normalized,
      logits,
      probabilities: exps.map(value => value / total),
      active_count: weights.size,
      norm,
      block_norms: norms,
    }
  }
}
