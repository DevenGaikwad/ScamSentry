import assert from 'node:assert/strict'
import { createHash } from 'node:crypto'
import { once } from 'node:events'
import { readFile, writeFile } from 'node:fs/promises'
import { cpus } from 'node:os'
import { join } from 'node:path'
import { gzipSync } from 'node:zlib'
import { chromium } from 'playwright'
import { serve } from './lab-server.mjs'

const [c2Directory, v6Directory, output] = process.argv.slice(2)
assert(c2Directory && v6Directory && output, 'Usage: node scripts/benchmark-workers.mjs C2_DIST V6_DIST OUTPUT')
const evaluation = JSON.parse(await readFile(new URL('../../ml/artifacts/v6/web-release-20270101/evaluation.json', import.meta.url)))
const fixtures = [
  'Please bring your project notes to the library after class.',
  'The neighborhood repair workshop moved to Thursday. Bring the instruction sheet and take the side entrance. The evening group will meet in the library.',
  ('The library workshop meets on Thursday. Bring an instruction sheet, a pencil and the class notes. The host will open the door after the final lecture. ' +
    'The evening group will meet by the reading room. ').repeat(18).trim(),
]
assert(fixtures.every(text => Array.from(text).length <= 4000))

async function resolveRelease(directory, model) {
  const html = await readFile(join(directory, 'index.html'), 'utf8')
  const entry = html.match(/src="(\/assets\/index-[^"]+\.js)"/)?.[1]
  assert(entry, 'Expected an immutable app entry in the build')
  const code = await readFile(join(directory, entry.slice(1)), 'utf8')
  const worker = code.match(/\/assets\/analysis\.worker-[\w-]+\.js/)?.[0]
  assert(worker, 'Expected the app entry to reference the serving worker')
  const modelPath = `/model/model-${model.artifact_sha256.slice(0, 16)}.json`
  const bytes = await readFile(join(directory, modelPath.slice(1)))
  assert.equal(createHash('sha256').update(bytes).digest('hex'), model.artifact_sha256)
  const workerBytes = await readFile(join(directory, worker.slice(1)))
  return {
    directory, worker, modelPath, id: model.model_id,
    modelSha256: model.artifact_sha256, modelBytes: bytes.length,
    workerSha256: createHash('sha256').update(workerBytes).digest('hex'),
    modelGzipBytes: gzipSync(bytes).length,
  }
}

function stats(values) {
  const ordered = [...values].sort((a, b) => a - b)
  const at = q => +(ordered[Math.ceil(q * ordered.length) - 1]).toFixed(3)
  return { samples: ordered.length, p50: at(.50), p95: at(.95), p99: at(.99) }
}

async function sample(browser, release, origin) {
  const context = await browser.newContext()
  try {
    const requests = []
    const transfer = []
    context.on('request', r => requests.push({ url: r.url(), method: r.method(), body: r.postData() }))
    context.on('requestfinished', r => {
      if (new URL(r.url()).pathname === release.modelPath) {
        const timing = r.timing()
        if (timing.responseEnd > 0) transfer.push(timing.responseEnd)
      }
    })
    const page = await context.newPage()
    await page.goto(origin + '/analyze')
    const values = await page.evaluate(async ({ path, modelId, fixtures }) => {
      const worker = new Worker(path, { type: 'module' })
      const result = []
      try {
        for (let i = 0; i < 31; i++) {
          const { timings } = await new Promise((resolve, reject) => {
            worker.onerror = () => reject(new Error('Worker could not load'))
            worker.onmessage = ({ data }) => {
              if (data.id !== i) return
              if (data.type === 'error') reject(new Error('Worker did not complete'))
              if (data.type === 'result') {
                if (data.model_error || data.result.model_id !== modelId || !data.result.estimate) {
                  reject(new Error('Worker did not score with the expected model'))
                } else resolve(data)
              }
            }
            worker.postMessage({ id: i, text: fixtures[i % fixtures.length], source: 'text' })
          })
          result.push(timings)
        }
        return result
      } finally {
        worker.terminate()
      }
    }, { path: release.worker, modelId: release.id, fixtures })
    assert(requests.every(r => r.method === 'GET' && !r.body && new URL(r.url).origin === origin))
    assert.equal(requests.filter(r => new URL(r.url).pathname === release.modelPath).length, 1)
    return { cold: values[0], warm: values.slice(1), transfer }
  } finally {
    await context.close()
  }
}

const releases = await Promise.all([
  resolveRelease(c2Directory, evaluation.c2), resolveRelease(v6Directory, evaluation.released_model),
])
const servers = releases.map(r => serve(r.directory, 0))
try {
  await Promise.all(servers.map(server => once(server, 'listening')))
  const browser = await chromium.launch({
    executablePath: process.env.CHROMIUM_PATH, args: ['--no-sandbox', '--disable-dev-shm-usage'],
  })
  try {
    const observations = [[], []]
    for (let i = 0; i < 10; i++) {
      for (const index of (i % 2 === 0 ? [0, 1] : [1, 0])) {
        const origin = `http://127.0.0.1:${servers[index].address().port}`
        observations[index].push(await sample(browser, releases[index], origin))
      }
    }
    const report = {
      browser: await browser.version(), platform: process.platform, architecture: process.arch, cpu: cpus()[0].model,
      scope: 'Single host, alternated release order, fresh browser context per cold run, exact compiled workers, fictional English inputs.',
      fixtureCodePoints: fixtures.map(text => Array.from(text).length), sameOriginGetsOnly: true,
      releases: releases.map(({ directory, ...asset }, index) => {
        const runs = observations[index]
        const transfer = runs.flatMap(run => run.transfer)
        return {
          ...asset, coldWorkerTotalMs: stats(runs.map(x => x.cold.total_ms)),
          coldModelRequestMs: transfer.length ? stats(transfer) : null,
          coldNonScoringMs: stats(runs.map(x => x.cold.total_ms - x.cold.analysis_ms)),
          warmAnalysisMs: fixtures.map((_, fixture) => stats(runs.flatMap(x =>
            x.warm.filter((_, i) => (i + 1) % fixtures.length === fixture).map(m => m.analysis_ms)))),
          warmWorkerTotalMs: stats(runs.flatMap(x => x.warm.map(m => m.total_ms))),
        }
      }),
    }
    await writeFile(output, JSON.stringify(report, null, 2) + '\n')
  } finally {
    await browser.close()
  }
} finally {
  servers.forEach(server => server.close())
}
