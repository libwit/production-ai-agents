# Chapter 5 facts: what embeddings really cost

Facts about MongoDB's products that chapter 5 uses. The words are ours. Every fact was read on the official page on 28 December 2026 by two AI readers who worked separately. The page is always right; if it says something else today, it has changed.

## Fact V7

Without quantization the whole index of full vectors sits in memory.

- Official page: https://www.mongodb.com/docs/vector-search/deployment/deployment-options
- Read on: 28 December 2026

## Fact V8

Quantization cuts the memory for vectors in the search process by 3.75 times (scalar) or 24 times (binary). With automatic quantization of your own vectors the full ones stay on disk, so the disk does not get smaller.

- Official page: https://www.mongodb.com/docs/vector-search/deployment/deployment-options
- Read on: 28 December 2026

## Fact P1

Automated Embedding per million tokens: voyage-4-lite $0.02, voyage-4 $0.06, voyage-4-large $0.12, voyage-code-4 $0.12, voyage-code-3 $0.18.

- Official page: https://www.mongodb.com/docs/vector-search/crud-embeddings/automated-embedding/billing
- Read on: 28 December 2026

## Fact P2

200 million free tokens per model, once per organisation, not renewed.

- Official page: https://www.mongodb.com/docs/vector-search/crud-embeddings/automated-embedding/billing
- Read on: 28 December 2026

## Fact P3

Restricted to one cloud provider or geography, each token costs 1.1 times the price.

- Official page: https://www.mongodb.com/docs/vector-search/crud-embeddings/automated-embedding/billing
- Read on: 28 December 2026

## Fact P4

You pay for the first index build, for every insert and update of the text, and for every query. Only fields indexed as `autoEmbed` count.

- Official page: https://www.mongodb.com/docs/vector-search/crud-embeddings/automated-embedding/billing
- Read on: 28 December 2026

## Fact P5

Automated Embedding works on all Atlas tiers, also the free one.

- Official page: https://www.mongodb.com/docs/vector-search/crud-embeddings/automated-embedding
- Read on: 28 December 2026

## Fact P6

Text above 32,000 tokens is cut off automatically at indexing, but a query above it fails.

- Official page: https://www.mongodb.com/docs/vector-search/crud-embeddings/automated-embedding/models
- Read on: 28 December 2026

## Fact P7

On M10 and larger, storage auto-scaling must be on. If the disk is full, embedding pauses and the index becomes stale.

- Official page: https://www.mongodb.com/docs/vector-search/crud-embeddings/automated-embedding
- Read on: 28 December 2026

## Fact P8

Calling Voyage directly: batch jobs cost 33 percent less, within 12 hours, without free tokens.

- Official page: https://docs.voyageai.com/docs/pricing
- Read on: 28 December 2026

## Fact P9

Automated Embedding makes a new vector only when the indexed text field changes; a change to another field does not trigger one.

- Official page: https://www.mongodb.com/docs/vector-search/crud-embeddings/automated-embedding/overview
- Read on: 28 December 2026

## Fact P10

Automated Embedding stores vectors as `scalar` with 1,024 dimensions unless told otherwise; an index on your own vectors uses no quantization unless told otherwise.

- Official page: https://www.mongodb.com/docs/vector-search/indexes/vector-search-type
- Read on: 28 December 2026

## Fact P11

For Automated Embedding, compared with full precision (`float`), `scalar` lowers memory and storage for the vectors to about a quarter. `binary` lowers memory to 1/24 but stores the full vectors as well. `scalar` is already the default.

- Official page: https://www.mongodb.com/docs/vector-search/indexes/vector-search-type
- Read on: 28 December 2026

## Fact P12

Voyage says that the vectors of its voyage-4 models (large, normal, lite and nano) are compatible with each other.

- Official page: https://docs.voyageai.com/docs/embeddings
- Read on: 28 December 2026

## Fact P13

Automated Embedding has been generally available on Atlas since 12 August 2026. On the self-managed Community Edition MongoDB calls it a public preview.

- Official page: https://www.mongodb.com/company/blog/product-release-announcements/ai-search-for-agents-announcing-automated-embedding-atlas
- Official page: https://www.mongodb.com/products/self-managed/community-edition
- Read on: 28 December 2026

## Fact A7

MongoDB's documentation page on agent skills lists none for embedding cost. The code repository was not checked.

- Official page: https://www.mongodb.com/docs/agent-skills
- Read on: 28 December 2026
