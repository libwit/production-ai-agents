# Chapter 10 facts: going live, or letting them run it

Facts about MongoDB's products that chapter 10 uses. The words are ours. Every fact was read on the official page on 28 December 2026 by two AI readers who worked separately. The page is always right; if it says something else today, it has changed.

## Fact M17

On replica sets and sharded clusters a write is normally confirmed by the majority of the voting members that hold data. In some setups with arbiters the default is one member. The default can be changed.

- Official page: https://www.mongodb.com/docs/manual/reference/write-concern
- Read on: 28 December 2026

## Fact M28

Atlas Cloud Backups are for clusters of tier M10 and larger. Flex clusters get their own daily snapshots automatically. For Free clusters backups are a private preview, are not switched on by themselves and cost money.

- Official page: https://www.mongodb.com/docs/atlas/backup/cloud-backup/overview
- Official page: https://www.mongodb.com/docs/atlas/backup/cloud-backup/flex-cluster-backup
- Official page: https://www.mongodb.com/docs/atlas/backup/cloud-backup/free-cluster-backup
- Read on: 28 December 2026

## Fact V6

At most 3 search indexes on a Free cluster and 10 on Flex, full-text and vector indexes counted together.

- Official page: https://www.mongodb.com/docs/vector-search/deployment/compatibility-limitations
- Read on: 28 December 2026

## Fact V7

Without quantization the whole index of full vectors sits in memory.

- Official page: https://www.mongodb.com/docs/vector-search/deployment/deployment-options
- Read on: 28 December 2026

## Fact V9

For production, MongoDB advises separate Search Nodes, with memory at least 10 percent above the total index size.

- Official page: https://www.mongodb.com/docs/vector-search/deployment/deployment-options
- Read on: 28 December 2026

## Fact P10

Automated Embedding stores vectors as `scalar` with 1,024 dimensions unless told otherwise; an index on your own vectors uses no quantization unless told otherwise.

- Official page: https://www.mongodb.com/docs/vector-search/indexes/vector-search-type
- Read on: 28 December 2026

## Fact A1

Atlas Agent Engine is in public preview; MongoDB does not advise it for production and gives no service level.

- Official page: https://www.mongodb.com/docs/agentengine/reference/limitations
- Read on: 28 December 2026

## Fact A2

Agent Engine does not scale agents by itself; it uses a fixed number of sandboxes, 1 to 512, default 4. The 512 are shared by the whole project, one session takes two of them (agent and tools), and there is a limit of 50 requests a second.

- Official page: https://www.mongodb.com/docs/agentengine/reference/limitations
- Read on: 28 December 2026

## Fact A3

The connection that `agentengine atlas setup` creates gets write access to every database on the cluster; a narrower user can be set up by hand.

- Official page: https://www.mongodb.com/docs/agentengine/reference/limitations
- Read on: 28 December 2026

## Fact A4

Its memory has four long-term types: semantic, episodic, procedural, taxonomic, and a short-term one. By default only semantic and episodic ones reach the context. Taxonomic memory is visible to all users of the project.

- Official page: https://www.mongodb.com/docs/agentengine/add-features/memory-types
- Read on: 28 December 2026
