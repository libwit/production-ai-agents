# Chapter 2 facts: one run, one record

Facts about MongoDB's products that chapter 2 uses. The words are ours. Every fact was read on the official page on 28 December 2026 by two AI readers who worked separately. The page is always right; if it says something else today, it has changed.

## Fact M11

A BSON document can be at most 16 MiB; GridFS is there for larger files.

- Official page: https://www.mongodb.com/docs/manual/reference/limits
- Read on: 28 December 2026

## Fact M13

A write to one document happens completely or not at all, also when it changes several fields. If two updates at the same time filter on the expected value of a field and both change that field, only one takes effect. A filter on a field that the update does not change gives no such protection.

- Official page: https://www.mongodb.com/docs/manual/core/write-operations-atomicity
- Read on: 28 December 2026

## Fact M15

`$size` in a query matches one exact number of elements, no ranges, and cannot use an index; the other parts of the query can.

- Official page: https://www.mongodb.com/docs/manual/reference/operator/query/size
- Read on: 28 December 2026

## Fact M18

Validation rules can be set for a collection. By default MongoDB then refuses an insert or update that would give an invalid document.

- Official page: https://www.mongodb.com/docs/manual/core/schema-validation
- Read on: 28 December 2026

## Fact M19

A unique index on several fields allows each combination of their values only once.

- Official page: https://www.mongodb.com/docs/manual/core/index-unique
- Read on: 28 December 2026

## Fact M20

MongoDB advises against arrays that grow without a limit: they can reach the size limit of a document and slow down indexes. It suggests keeping a small part in the document and the rest in another collection.

- Official page: https://www.mongodb.com/docs/manual/data-modeling/design-antipatterns/unbounded-arrays
- Read on: 28 December 2026
