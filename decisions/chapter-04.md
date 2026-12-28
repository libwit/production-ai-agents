# Chapter 4 decisions: search, delay and the missing note

These are our opinions, not product facts.

**First ask whether you need a search.** One customer of a repair shop has perhaps twenty notes. Read them all, newest first, and give them to the model. That is chapter 3, it has no delay and needs no second index. Search pays off when one question can match more than fits into one call.

**Do not wait for the index. Read around it.** Some programs sleep for a second after each write and hope. The delay is not promised to anyone, so a sleep is either too short or a waste. Reading the newest entries directly costs one small query and does not depend on the delay. We read five at most. If your agent writes more than that in half a minute, raise the number.

**Choose the gap from a measurement, and be generous.** We use 30 seconds. Measure the delay on your own system under load and take several times that. A gap that is too long only means that a few memories come twice before we remove them. A gap that is too short means that the agent does not know what it just wrote.

**The limit to shop and customer goes into the search, not behind it.** If you search first and throw out the others afterwards, you can end up with nothing, because the best ten hits all belonged to someone else. And one forgotten line shows a customer the data of another.

**Join rankings by position first.** Adding up scores of two different searches sounds more exact. But the two scores have different scales, and you need to choose how to bring them together. Start with the join by position. Go to scores only if your own test questions show that it helps.

**Try the join on your own version first.** The documentation and our own run do not agree on the first version that can join two rankings, see the programs page. A small query tells you in a second. If yours cannot do it, join the two lists in your program. That is ten lines and no reason for an upgrade in a hurry.

**What the search costs.** Two indexes on one collection need memory and count towards the limit of small clusters. If your questions are always about meaning, or always about words, take one index.

**When another tool is better.** If your texts live in another system and change there, copying them into MongoDB only to search them gives you a second delay and a second thing to delete from. Search them where they live.
