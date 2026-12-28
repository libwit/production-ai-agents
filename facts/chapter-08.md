# Chapter 8 facts: three shops, one database

Facts about MongoDB's products that chapter 8 uses. The words are ours. Every fact was read on the official page on 28 December 2026 by two AI readers who worked separately. The page is always right; if it says something else today, it has changed.

## Fact M25

Roles only add rights and never take any away; if a user has two roles, the wider one counts.

- Official page: https://www.mongodb.com/docs/manual/core/authorization
- Read on: 28 December 2026

## Fact M26

A role of your own can be limited to single collections.

- Official page: https://www.mongodb.com/docs/manual/core/collection-level-access-control
- Read on: 28 December 2026

## Fact V10

One collection for all tenants with a `tenant_id` pre-filter is advised; one collection per tenant is not. This assumes that the tenants may share one private network.

- Official page: https://www.mongodb.com/docs/vector-search/deployment/multi-tenant-architecture
- Read on: 28 December 2026

## Fact V11

A flat index is advised for many small tenants, each below 10,000 documents. Every query must filter on `tenant_id`. For tenants of very different size the page advises views.

- Official page: https://www.mongodb.com/docs/vector-search/deployment/multi-tenant-architecture
- Read on: 28 December 2026

## Fact V13

A field can be used to pre-filter a vector search only if the vector index lists it with the type `filter`.

- Official page: https://www.mongodb.com/docs/vector-search/query/aggregation-stages/vector-search-stage
- Read on: 28 December 2026

## Fact A3

The connection that `agentengine atlas setup` creates gets write access to every database on the cluster; a narrower user can be set up by hand.

- Official page: https://www.mongodb.com/docs/agentengine/reference/limitations
- Read on: 28 December 2026

## Fact A5

The MongoDB MCP server allows writing unless read-only mode is switched on.

- Official page: https://www.mongodb.com/docs/mcp-server/local-mcp/security-best-practices
- Read on: 28 December 2026

## Fact A6

That MCP server has no login of its own for incoming connections. Over HTTP it listens only on the own computer by default, and a proxy with a login is advised.

- Official page: https://www.mongodb.com/docs/mcp-server/local-mcp/security-best-practices
- Read on: 28 December 2026

## Fact A8

The MCP server has a switch for read-only mode (`--readOnly`), and MongoDB advises to combine it with a database user that can only read.

- Official page: https://www.mongodb.com/docs/mcp-server/local-mcp/security-best-practices
- Read on: 28 December 2026
