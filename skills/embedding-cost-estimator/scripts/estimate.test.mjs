// node --test scripts/estimate.test.mjs
// Every expected number was worked out by hand first; the sum stands beside it.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { execFileSync, spawnSync } from 'node:child_process';
import { mkdtempSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { estimate } from './estimate.mjs';

const SCRIPT = fileURLToPath(new URL('./estimate.mjs', import.meta.url));
const near = (actual, expected, slack = 1e-9) => assert.ok(Math.abs(actual - expected) <= slack, `${actual} is not ${expected}`);
const row = (result, route, model) => result.rows.find((one) => one.route === route && one.model === model);

// 1M documents x 500 = 500M tokens. 100,000 rewritten = 50M. 300,000 queries x 30 = 9M.
const base = { documents: 1_000_000, tokens_per_document: 500, rewritten_documents_per_month: 100_000, queries_per_month: 300_000, tokens_per_query: 30 };

test('first build, first month and later month', () => {
  const one = row(estimate(base), 'atlas', 'voyage-4');
  near(one.build_usd, 18); // (500 - 200) x 0.06
  near(one.first_month_usd, 21.54); // (500 + 50 + 9 - 200) x 0.06
  near(one.later_month_usd, 3.54); // (50 + 9) x 0.06
});

test('free tokens left over from the build pay for the rest of the month', () => {
  const small = row(estimate({ ...base, documents: 100_000, rewritten_documents_per_month: 20_000 }), 'atlas', 'voyage-4'); // build 50M, then 10M + 9M a month
  near(small.first_month_usd, 0);
  assert.equal(small.months_at_zero, 7); // 150M left / 19M = 7.9
  near(small.later_month_usd, 1.14); // 19 x 0.06
});

test('months at $0: none after a large build, no end without monthly use', () => {
  assert.equal(row(estimate(base), 'atlas', 'voyage-4').months_at_zero, 0);
  const once = estimate({ documents: 1_000, tokens_per_document: 500, queries_per_month: 0, tokens_per_query: 0 });
  assert.equal(row(once, 'atlas', 'voyage-4').months_at_zero, null);
});

test('a text can be written again more than once a month', () => {
  const often = estimate({ ...base, documents: 1_000, rewritten_documents_per_month: 3_000 });
  assert.equal(often.tokens.changes_per_month, 1_500_000); // 3,000 x 500
});

test('no free tokens left', () => {
  near(row(estimate({ ...base, free_tokens_left: 0 }), 'atlas', 'voyage-4').build_usd, 30); // 500 x 0.06
});

test('a fixed region costs 1.1 times on Atlas and changes nothing on the other route', () => {
  const fixed = estimate({ ...base, fixed_region: true });
  near(row(fixed, 'atlas', 'voyage-4').build_usd, 19.8); // 18 x 1.1
  near(row(fixed, 'voyage', 'voyage-4').build_usd, 18);
});

test('all in batch can cost more than normal calls, because batch gets no free tokens', () => {
  const one = row(estimate(base), 'voyage', 'voyage-4');
  near(one.build_all_in_batch_usd, 20.1); // 500 x 0.06 x 0.67, more than 18
  near(one.build_free_first_then_batch_usd, 12.06); // 300 x 0.06 x 0.67
});

test('memory agrees with the table on the MongoDB page: 2048 dimensions = 8, 2.14 and 0.334 KB', () => {
  const { memory } = estimate({ ...base, documents: 1, dimensions: 2048 });
  const kb = (kind) => memory[kind].vectors_gib * 1024 * 1024;
  near(kb('float'), 8, 0.001);
  near(kb('scalar'), 2.14, 0.01);
  near(kb('binary'), 0.334, 0.001);
});

test('memory grows with the new documents', () => {
  const grown = estimate({ ...base, new_documents_per_month: 100_000, months_ahead: 10 }); // 1M today, 2M in ten months
  near(grown.memory.float.vectors_later_gib, 2 * grown.memory.float.vectors_gib);
  near(grown.memory.float.plan_for_gib, 2.2 * grown.memory.float.vectors_gib);
});

test('texts above the limit are refused, because a price for the part that fits would be far too low', () => {
  assert.throws(() => estimate({ ...base, tokens_per_document: 90_000 }), /"tokens_per_document" is above the limit of 32000 tokens/);
  assert.throws(() => estimate({ ...base, tokens_per_query: 32_001 }), /"tokens_per_query" is above the limit/);
  estimate({ ...base, tokens_per_document: 32_000 });
});

test('it refuses instead of guessing', () => {
  assert.throws(() => estimate({ documents: 1 }), /missing input "tokens_per_document"/);
  assert.throws(() => estimate({ ...base, dimension: 1024 }), /unknown input "dimension"/);
  assert.throws(() => estimate({ ...base, new_documents_per_month: -1 }), /number of 0 or more/);
  assert.throws(() => estimate({ ...base, dimensions: 1000 }), /must be one of/);
  assert.throws(() => estimate({ ...base, documents: '5' }), /number of 0 or more/);
});

test('from the command line: a table, JSON, and a clear error with exit code 1', () => {
  const file = join(mkdtempSync(join(tmpdir(), 'estimator-')), 'input.json');
  writeFileSync(file, JSON.stringify(base));
  assert.match(execFileSync('node', [SCRIPT, file], { encoding: 'utf8' }), /\| voyage \| voyage-4 \| \$18\.00 \| \$20\.10 \| \$12\.06 \| \$21\.54 \| 0 \| \$3\.54 \|/);
  assert.match(execFileSync('node', [SCRIPT, file], { encoding: 'utf8' }), /\| scalar \(default of Automated Embedding\) \| 1\.02 GiB \|/); // 1M x 1024 x 4 bytes / 3.75
  near(JSON.parse(execFileSync('node', [SCRIPT, file, '--json'], { encoding: 'utf8' })).tokens.build, 500_000_000);
  writeFileSync(file, '{}');
  const bad = spawnSync('node', [SCRIPT, file], { encoding: 'utf8' });
  assert.equal(bad.status, 1);
  assert.match(bad.stderr, /missing input "documents"/);
});
