# Chapter 7 facts: agents that wake up

Facts about MongoDB's products that chapter 7 uses. The words are ours. Every fact was read on the official page on 28 December 2026 by two AI readers who worked separately. The page is always right; if it says something else today, it has changed.

## Fact M7

Change streams need a replica set or a sharded cluster.

- Official page: https://www.mongodb.com/docs/manual/changeStreams
- Read on: 28 December 2026

## Fact M8

Resuming works only while the oplog still holds the entry.

- Official page: https://www.mongodb.com/docs/manual/changeStreams
- Read on: 28 December 2026

## Fact M9

After an `invalidate` event only `startAfter` can continue, not `resumeAfter`.

- Official page: https://www.mongodb.com/docs/manual/changeStreams
- Read on: 28 December 2026

## Fact M10

A change event above 16 MiB raises an error, unless the stream splits it with `$changeStreamSplitLargeEvent` (from 7.0, and 6.0.9).

- Official page: https://www.mongodb.com/docs/manual/changeStreams
- Read on: 28 December 2026

## Fact M23

`findOneAndUpdate` changes one document and returns it, before the change by default, or after it if asked; with a sort order it takes the first match.

- Official page: https://www.mongodb.com/docs/manual/reference/method/db.collection.findOneAndUpdate
- Read on: 28 December 2026

## Fact M24

The `_id` of a change event is the token with which a change stream can go on after a stop.

- Official page: https://www.mongodb.com/docs/manual/changeStreams
- Read on: 28 December 2026
