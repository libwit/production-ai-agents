# Chapter 1 facts: the agent that forgot

Facts about MongoDB's products that chapter 1 uses. The words are ours. Every fact was read on the official page on 28 December 2026 by two AI readers who worked separately. The page is always right; if it says something else today, it has changed.

## Fact M13

A write to one document happens completely or not at all, also when it changes several fields. If two updates at the same time filter on the expected value of a field and both change that field, only one takes effect. A filter on a field that the update does not change gives no such protection.

- Official page: https://www.mongodb.com/docs/manual/core/write-operations-atomicity
- Read on: 28 December 2026

## Fact M14

Drivers made for MongoDB 4.2 or later repeat certain writes once after a network error, by default; with `timeoutMS` set, it can be more than once. This needs a replica set or a sharded cluster. Updates of many documents at once are not repeated.

- Official page: https://www.mongodb.com/docs/manual/core/retryable-writes
- Read on: 28 December 2026

## Fact M15

`$size` in a query matches one exact number of elements, no ranges, and cannot use an index; the other parts of the query can.

- Official page: https://www.mongodb.com/docs/manual/reference/operator/query/size
- Read on: 28 December 2026

## Fact M16

`$setOnInsert` sets its fields only when an upsert creates the document.

- Official page: https://www.mongodb.com/docs/manual/reference/operator/update/setoninsert
- Read on: 28 December 2026

## Fact M17

On replica sets and sharded clusters a write is normally confirmed by the majority of the voting members that hold data. In some setups with arbiters the default is one member. The default can be changed.

- Official page: https://www.mongodb.com/docs/manual/reference/write-concern
- Read on: 28 December 2026
