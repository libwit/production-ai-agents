# Chapter 4 facts: finding the right memory

Facts about MongoDB's products that chapter 4 uses. The words are ours. Every fact was read on the official page on 28 December 2026 by two AI readers who worked separately. The page is always right; if it says something else today, it has changed.

## Fact M1

By MongoDB's documentation `$rankFusion` needs MongoDB 8.0 or later. It works on one collection. In our own run local versions of 8.0 refused it, see the programs page of chapter 4.

- Official page: https://www.mongodb.com/docs/manual/reference/operator/aggregation/rankFusion
- Read on: 28 December 2026

## Fact M2

`$scoreFusion` needs 8.3 or later; it can normalise with `none`, `sigmoid` or `minMaxScaler`.

- Official page: https://www.mongodb.com/docs/manual/reference/operator/aggregation/scoreFusion
- Read on: 28 December 2026

## Fact V1

`$vectorSearch` must be the first stage of its pipeline. It is not allowed in `$lookup`, `$facet` or a view, but it is allowed as an input of `$rankFusion` and `$scoreFusion`.

- Official page: https://www.mongodb.com/docs/vector-search/query/aggregation-stages/vector-search-stage
- Read on: 28 December 2026

## Fact V2

`numCandidates` can be at most 10,000 and must not be smaller than `limit`.

- Official page: https://www.mongodb.com/docs/vector-search/query/aggregation-stages/vector-search-stage
- Read on: 28 December 2026

## Fact V3

Exact search is advised for measuring recall and for small collections, under about 10,000 documents, and when a pre-filter matches less than 5 percent of the data.

- Official page: https://www.mongodb.com/docs/vector-search/query/aggregation-stages/vector-search-stage
- Read on: 28 December 2026

## Fact V4

The index is synced from the collection in the background, so a new document can be missing from a search right after it is written.

- Official page: https://www.mongodb.com/docs/vector-search/deployment/deployment-options
- Read on: 28 December 2026

## Fact V5

A vector can have at most 8,192 dimensions.

- Official page: https://www.mongodb.com/docs/vector-search/deployment/compatibility-limitations
- Read on: 28 December 2026

## Fact V6

At most 3 search indexes on a Free cluster and 10 on Flex, full-text and vector indexes counted together.

- Official page: https://www.mongodb.com/docs/vector-search/deployment/compatibility-limitations
- Read on: 28 December 2026

## Fact V12

`$rankFusion` joins several rankings by the position of a document in each one (reciprocal rank fusion, with the constant 60) and returns each document once.

- Official page: https://www.mongodb.com/docs/manual/reference/operator/aggregation/rankFusion
- Read on: 28 December 2026

## Fact V13

A field can be used to pre-filter a vector search only if the vector index lists it with the type `filter`.

- Official page: https://www.mongodb.com/docs/vector-search/query/aggregation-stages/vector-search-stage
- Read on: 28 December 2026
