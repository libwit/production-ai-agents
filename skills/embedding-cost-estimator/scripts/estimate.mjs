#!/usr/bin/env node
// Estimates what embeddings cost. No network, no key, no packages: it only multiplies the numbers in references/prices.json.
import { readFileSync } from 'node:fs';
import { pathToFileURL } from 'node:url';

export const PRICES = JSON.parse(readFileSync(new URL('../references/prices.json', import.meta.url), 'utf8'));
const MILLION = 1_000_000;
const GIB = 1024 ** 3;
const DAY = 86_400_000;

const REQUIRED = ['documents', 'tokens_per_document', 'queries_per_month', 'tokens_per_query'];
const OPTIONAL = {
  new_documents_per_month: 0,
  rewritten_documents_per_month: 0, // counts every write, so it can be more than the number of documents
  free_tokens_left: null, // null = nothing used yet, the full allowance of the route
  dimensions: 1024,
  months_ahead: 12, // for the memory: new documents pile up
  fixed_region: false,
};

function check(input) {
  for (const key of Object.keys(input)) {
    if (!REQUIRED.includes(key) && !(key in OPTIONAL)) throw new Error(`unknown input "${key}"`);
  }
  for (const key of REQUIRED) {
    if (input[key] === undefined) throw new Error(`missing input "${key}"`);
  }
  const all = { ...OPTIONAL, ...input };
  for (const [key, value] of Object.entries(all)) {
    if (key === 'fixed_region') {
      if (typeof value !== 'boolean') throw new Error('"fixed_region" must be true or false');
    } else if (!(key === 'free_tokens_left' && value === null) && !(Number.isFinite(value) && value >= 0)) {
      throw new Error(`"${key}" must be a number of 0 or more`);
    }
  }
  // Text above the limit is cut off, so a price for it would look right and be far too low.
  for (const key of ['tokens_per_document', 'tokens_per_query']) {
    if (all[key] > PRICES.context_window_tokens) throw new Error(`"${key}" is above the limit of ${PRICES.context_window_tokens} tokens. Split the text and count the pieces`);
  }
  if (!PRICES.dimensions.includes(all.dimensions)) throw new Error(`"dimensions" must be one of ${PRICES.dimensions.join(', ')}`);
  return all;
}

export function estimate(raw) {
  const input = check(raw);
  const build = input.documents * input.tokens_per_document;
  const changes = (input.new_documents_per_month + input.rewritten_documents_per_month) * input.tokens_per_document;
  const queries = input.queries_per_month * input.tokens_per_query;
  const monthly = changes + queries;

  const rows = Object.entries(PRICES.routes).flatMap(([route, { models, free_tokens_once_per_model, fixed_region_factor, batch_factor }]) =>
    Object.entries(models).map(([model, list]) => {
      // A fixed region is only priced for Atlas. On the other route the question does not arise.
      const price = list * (input.fixed_region && fixed_region_factor ? fixed_region_factor : 1);
      const free = input.free_tokens_left ?? free_tokens_once_per_model;
      const paidBuild = Math.max(0, build - free);
      const left = Math.max(0, free - build);
      const row = {
        route,
        model,
        build_usd: (paidBuild * price) / MILLION,
        first_month_usd: ((paidBuild + Math.max(0, monthly - left)) * price) / MILLION,
        later_month_usd: (monthly * price) / MILLION,
        // null = no end, because nothing is used after the build.
        months_at_zero: build > free ? 0 : monthly > 0 ? Math.floor(left / monthly) : null,
      };
      if (batch_factor) {
        // Batch jobs get no free tokens. So the free ones are used up first in normal calls, and only the rest goes into a batch.
        row.build_all_in_batch_usd = (build * price * batch_factor) / MILLION;
        row.build_free_first_then_batch_usd = (paidBuild * price * batch_factor) / MILLION;
      }
      return row;
    }),
  );

  const gib = (vectors, divisor) => (vectors * input.dimensions * 4) / divisor / GIB;
  const later = input.documents + input.new_documents_per_month * input.months_ahead;
  const memory = Object.fromEntries(
    Object.entries(PRICES.memory_divisor).map(([kind, divisor]) => [kind, {
      vectors_gib: gib(input.documents, divisor),
      vectors_later_gib: gib(later, divisor),
      plan_for_gib: gib(later, divisor) * PRICES.memory_headroom_factor,
    }]),
  );

  const warnings = [];
  const age = Math.floor((Date.now() - Date.parse(PRICES.read_on)) / DAY);
  if (age > 60) warnings.push(`The prices were read ${age} days ago. Read the source pages again before you rely on this.`);

  return { prices_read_on: PRICES.read_on, input, tokens: { build, changes_per_month: changes, queries_per_month: queries }, rows, memory, warnings };
}

const usd = (value) => (value === undefined ? 'not listed' : `$${value.toFixed(2)}`);

export function asMarkdown({ prices_read_on, input, tokens, rows, memory, warnings }) {
  const count = (value) => Math.round(value).toLocaleString('en-US');
  return [
    `Prices read on ${prices_read_on}. List prices, without tax, without the cost of the cluster.`,
    '',
    `Tokens: first build ${count(tokens.build)}, changes per month ${count(tokens.changes_per_month)}, queries per month ${count(tokens.queries_per_month)}.`,
    `Free tokens counted: ${input.free_tokens_left === null ? 'the full one-time allowance per model' : count(input.free_tokens_left)}.`,
    '',
    '| Route | Model | First build | Build as one batch | Build: free tokens first, rest as batch | First month, with the build in normal calls | Months at $0 from the start | Each month after the free tokens |',
    '|---|---|---|---|---|---|---|---|',
    ...rows.map((row) => `| ${row.route} | ${row.model} | ${usd(row.build_usd)} | ${usd(row.build_all_in_batch_usd)} | ${usd(row.build_free_first_then_batch_usd)} | ${usd(row.first_month_usd)} | ${row.months_at_zero ?? 'all'} | ${usd(row.later_month_usd)} |`),
    '',
    `Memory for the vectors at ${input.dimensions} dimensions, without index metadata:`,
    '',
    `| Stored as | Today | In ${input.months_ahead} months | Memory to plan for |`,
    '|---|---|---|---|',
    ...Object.entries(memory).map(([kind, { vectors_gib, vectors_later_gib, plan_for_gib }]) => `| ${kind}${PRICES.memory_default[kind] ? ` (${PRICES.memory_default[kind]})` : ''} | ${vectors_gib.toFixed(2)} GiB | ${vectors_later_gib.toFixed(2)} GiB | ${plan_for_gib.toFixed(2)} GiB |`),
    ...warnings.map((warning) => `\n**Warning:** ${warning}`),
  ].join('\n');
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  try {
    const [file, format = '--markdown', ...rest] = process.argv.slice(2);
    if (!file || rest.length > 0 || !['--markdown', '--json'].includes(format)) throw new Error('usage: node estimate.mjs <input.json> [--json]');
    const result = estimate(JSON.parse(readFileSync(file, 'utf8')));
    process.stdout.write(`${format === '--json' ? JSON.stringify(result, null, 2) : asMarkdown(result)}\n`);
  } catch (error) {
    process.stderr.write(`embedding-cost-estimator: ${error.message}\n`);
    process.exitCode = 1;
  }
}
