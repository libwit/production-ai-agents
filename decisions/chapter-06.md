# Chapter 6 decisions: how to act only once

These are our opinions, not product facts.

**"Exactly once" is made of two halves.** Try again until it worked, and make trying again harmless. The first half is easy. The second half needs a key, and the other side has to keep it.

**Take the key from the place in the record, not from the content, and save it before you act.** A key made of customer and part would stop Mira from ordering a second chain next week. A key made at the moment of the call can be another one the next time. We made this mistake ourselves, and only a reader who did not know our reasons found it.

**If the other side takes no key,** keep the person from chapter 1. Or look for something you can ask: many systems let you search orders by your own reference. Asking first is better than guessing, but it still leaves a small gap between the question and the order.

**No model call inside a transaction.** A language model answers in seconds, sometimes in a minute. A transaction holds other work back while it is open, and it has a time limit. Let the model decide first, save the decision, and then change the documents in one short step.

**Often you need no transaction.** If everything that must change together fits into one document, one update does it. We need the transaction here because the stock belongs to the shop and the booking to the customer.

**Tools from an MCP server.** MongoDB offers a server that gives an agent tools for the database. It is quick to set up and good for questions during development. For actions that cost money we prefer a few tools of our own with narrow names such as `order_part`. A tool that can run any command on any collection cannot say about itself whether it is safe to repeat. If you do connect it to an agent, start with its read-only mode and a database user that can only read.
