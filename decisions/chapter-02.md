# Chapter 2 decisions: inside the document or beside it?

These are our opinions, not product facts.

**Start inside, and calculate when you must move.** One document for each run is the simplest thing that works. Run `steps_until_full` with one of your own steps on the first day. If the answer is far above the longest run you can imagine, stay with chapter 1.

**Move when results are large, not when runs are many.** The number of runs does not matter for the limit; each has its own document. What fills a document is the text that tools bring home.

**Before you split, ask whether the text belongs there at all.** A web page that the agent read once does not have to be in the record in full. Often the address, the date and the two sentences that were used are enough. That is cheaper for the next call of the language model too, because it reads the whole record again.

**Give up the single update only with a repair in hand.** Splitting means that two writes belong together and can be torn apart. There are three answers: a transaction around both, a repair that can run at any time, or living with the gap. We took the repair, because the gap is harmless and easy to see. For money we would take the transaction.

**Let the database check the few rules that must never break.** We check only the run, the number and the kind of a step. The content of a result changes with every new tool, so a strict rule there would stop the work each week. A rule that is always in the way gets switched off, and then it protects nothing.

**The unique index is not there for speed.** It is the lock. If someone removes it because it "is not used by any query", the program still runs, and two workers can write the same step. Chapter 10 therefore checks on launch day that this index exists.

**What we did not measure.** We did not compare the speed of the two designs. With one document, each new step is added to a document that keeps growing. With many small documents each write stays small. That speaks for the second design in long runs, but it is a reason, not a measurement.
