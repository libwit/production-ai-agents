# Chapter 3 facts: what to keep, what to forget

Facts about MongoDB's products that chapter 3 uses. The words are ours. Every fact was read on the official page on 28 December 2026 by two AI readers who worked separately. The page is always right; if it says something else today, it has changed.

## Fact M3

The task that deletes expired documents runs every 60 seconds, and deletion can take longer under load.

- Official page: https://www.mongodb.com/docs/manual/core/index-ttl
- Read on: 28 December 2026

## Fact M4

A TTL index covers one field only and not `_id`.

- Official page: https://www.mongodb.com/docs/manual/core/index-ttl
- Read on: 28 December 2026

## Fact M21

A document without a date in the indexed field never expires.

- Official page: https://www.mongodb.com/docs/manual/core/index-ttl
- Read on: 28 December 2026

## Fact A4

Its memory has four long-term types: semantic, episodic, procedural, taxonomic, and a short-term one. By default only semantic and episodic ones reach the context. Taxonomic memory is visible to all users of the project.

- Official page: https://www.mongodb.com/docs/agentengine/add-features/memory-types
- Read on: 28 December 2026

## Fact A9

For Python, MongoDB offers two packages for LangGraph: one saves the state of an agent (short-term memory), the other stores memories (long-term memory). The page for JavaScript lists the first one but no memory store.

- Official page: https://www.mongodb.com/docs/atlas/ai-integrations/langgraph
- Official page: https://www.mongodb.com/docs/atlas/ai-integrations/langgraph-js
- Read on: 28 December 2026
