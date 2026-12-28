# Chapter 9 decisions: how to measure an agent

These are our opinions, not product facts.

**Write the questions before you change anything.** Take them from real messages, thirty to start with. If you write them after the change, you will choose the ones that work.

**Three numbers, and no more:** how often the right memory is found, how often the task is really done, and what a run costs. Add the time a customer waits, if somebody waits. A dashboard with twenty numbers hides the one that got worse.

**Measure the search and the agent apart.** If the answer is wrong, either the right memory was not found, or it was found and not used. These are two different repairs. `hit_rate` sees only the first one.

**Do not let the agent grade itself without a check.** A language model can judge answers cheaply, and we use this too. But grade fifty answers by hand first, and see how often the model agrees with you.

**Average costs hide the bad runs.** One run that goes round in circles can cost more than many normal ones together. Look at the most expensive run of each day, and give every run a limit at which it stops.

**Keep traces short.** They contain what customers wrote. Store numbers and ids for long, and texts for a short time. Whatever you keep, the promise from chapter 3 covers it too.
