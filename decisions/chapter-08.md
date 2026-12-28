# Chapter 8 decisions: where the wall belongs

These are our opinions, not product facts.

**Assume that the agent will be tricked.** Every text it reads can contain instructions: a message, a repair note, a web page, an old memory. Filters and good prompts lower the number of successful tricks. They do not bring it to zero. So the wall must stand where words do not count.

**Three walls, from the inside out:**

1. The door in this chapter: tools cannot name a shop or a customer.
2. A database user for the agent that has rights only on the collections it needs. This limits what a tool can reach that somebody writes around the door. It does not keep shops or customers apart, because their data lies in the same collections.
3. No free query tool. A pipeline of the model's choice can read other collections, and then the filter on one collection does not help.

**The tests are the product.** The file has 50 lines. What makes it trustworthy is the list of queries that try to break it. When somebody finds a new trick, it goes into that list first.

**One database for all shops, or one for each?** For three shops of one chain we take one database and a shop field: one index, one update, one backup. We would separate them if a customer's contract demands it, if one customer must be restored or deleted alone, or if a mistake would end the company. Then more work is the right price.

**Memories need the same wall.** An attacker can also write something into the memory today that is read next week. So a memory carries the shop, the customer and the place it came from, and text from customers is never saved as a rule for the agent.

**What this does not cover.** The people with access to the database itself, the language model provider that sees the texts, and your logs. Each of them needs its own answer.
