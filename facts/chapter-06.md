# Chapter 6 facts: tools without regret

Facts about MongoDB's products that chapter 6 uses. The words are ours. Every fact was read on the official page on 28 December 2026 by two AI readers who worked separately. The page is always right; if it says something else today, it has changed.

## Fact M5

A transaction may run for less than one minute by default; the limit can be changed.

- Official page: https://www.mongodb.com/docs/manual/core/transactions-production-consideration
- Read on: 28 December 2026

## Fact M6

A transaction waits 5 milliseconds for a lock by default, then it aborts; the limit can be changed, on Atlas only through Support.

- Official page: https://www.mongodb.com/docs/manual/core/transactions-production-consideration
- Read on: 28 December 2026

## Fact M13

A write to one document happens completely or not at all, also when it changes several fields. If two updates at the same time filter on the expected value of a field and both change that field, only one takes effect. A filter on a field that the update does not change gives no such protection.

- Official page: https://www.mongodb.com/docs/manual/core/write-operations-atomicity
- Read on: 28 December 2026

## Fact M14

Drivers made for MongoDB 4.2 or later repeat certain writes once after a network error, by default; with `timeoutMS` set, it can be more than once. This needs a replica set or a sharded cluster. Updates of many documents at once are not repeated.

- Official page: https://www.mongodb.com/docs/manual/core/retryable-writes
- Read on: 28 December 2026

## Fact M19

A unique index on several fields allows each combination of their values only once.

- Official page: https://www.mongodb.com/docs/manual/core/index-unique
- Read on: 28 December 2026

## Fact M22

The Python driver can run the function given to `with_transaction` more than once.

- Official page: https://pymongo.readthedocs.io/en/stable/api/pymongo/client_session.html
- Read on: 28 December 2026

## Fact A8

The MCP server has a switch for read-only mode (`--readOnly`), and MongoDB advises to combine it with a database user that can only read.

- Official page: https://www.mongodb.com/docs/mcp-server/local-mcp/security-best-practices
- Read on: 28 December 2026
