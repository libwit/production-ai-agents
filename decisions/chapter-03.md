# Chapter 3 decisions: what is memory for?

These are our opinions, not product facts.

**Three kinds of memory are enough for Werkbank.**

| Kind | Example | How long |
|---|---|---|
| the run | "I have ordered the chain and wait for the answer" | until the run is done, then as long as you need it as proof |
| something with an end | "waits for a chain" | days or weeks |
| something lasting | "rides a city bike" | until the customer or the shop deletes it |

MongoDB's Agent Engine sorts long-term memory into four kinds, and research papers have their own lists. Take the smallest list with which you can say for each entry when it must go.

**Forgetting is a feature you build first.** It is easy to add memories to an agent and hard to find them all again a year later. The trail from a summary back to its sources costs one field when you write the summary. Without it nobody can tell which summaries still contain the deleted note.

**Delete the summary, do not repair it.** We could ask the model to write it again without the allergy. That costs money, and the model can leave a hint behind. A deleted summary can be made again from the memories that are left, when somebody needs it.

**A small gap stays open.** Between the look at the sources and the saving of the summary lies a moment. If somebody deletes a source exactly then, the summary survives. A transaction around both closes it, see chapter 6. We left it out to keep the class short.

**The delay of the clean-up is not a bug, but it is your problem.** If a dead memory must never be used, the question to the database has to say so. That is one line in each question. Do not try to make the clean-up faster.

**What this does not cover.** Deleting a memory here does not delete it from the records of the runs, from your backups, from logs, from the language model provider or from a printed list. A promise to a customer covers all of these. Write them down as a list and check each one. Whether your deletion meets the law in your country is a question for someone who knows that law, not for this book.

**A memory package or your own class?** For Python, MongoDB offers a package that stores long-term memories for LangGraph. It saves you the storage, not the decisions: what to keep, for how long, and what was made from what. We show our own class because these decisions are easier to see in 60 lines.

**When you need no memory at all.** If each request stands alone, the best memory is none. Nothing to delete, nothing to leak, nothing to explain.
