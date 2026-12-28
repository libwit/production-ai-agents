# Chapter 7 decisions: queues, leases and listeners

These are our opinions, not product facts.

**The queue is the truth, the listener is only the doorbell.** If the listener stops, no work is lost, because every message is still in its collection. So we can also add a slow check, every few minutes, that turns messages without a job into jobs. We recommend it, because it closes both gaps of the listener: messages from before the first bookmark, and a bookmark that has become too old.

**How long should a lease be?** Longer than the longest normal step, and short enough that a customer can live with the wait after a crash. An agent with a language model needs minutes rather than seconds. If you cannot find a good number, let the worker renew the lease while it works.

**The attempt number protects the database, not the world.** A slow worker cannot write its result any more. But it may already have sent an e-mail. So actions still need the key from chapter 6. The two belong together.

**Do you need a separate queue system?** Not for this. If your data is already in MongoDB, a job in the same database is one thing less to run, and the job and the data can change together. Take a separate queue if you have very many short jobs, need strict order across workers, or already run one that your team knows.

**How many listeners?** One for each purpose. If two listeners share a bookmark, they move it for each other and messages are lost. If they have their own, each message comes twice, which is harmless here because the job id is the same.

**This also makes the hole from chapter 1 small.** If a run is only worked on by the holder of its job, a second process leaves it alone while the lease lasts. After that the first worker may still be there and slow. What protects you then is the check of the record from chapter 1 and the key from chapter 6.
