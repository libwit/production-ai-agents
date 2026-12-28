# Chapter 10 decisions: run it yourself, or let MongoDB run it?

These are our opinions, not product facts. The facts behind them are in `facts/chapter-10.md` with their dates.

**As of 28 December 2026 our answer for production is: build it yourself, and try out Agent Engine beside it.** MongoDB itself says that the preview is not meant for production. That settles it for a system with customers. It does not settle it for a prototype, or for next year.

| Your situation | Our choice today |
|---|---|
| an agent for customers, launch in the next months | your own programs, as in chapters 1 to 9 |
| an experiment for your own team | try Agent Engine, with invented data |
| a strict contract about where data lives and who can read it | your own programs, and a lawyer's look at the contract |
| nobody in the team can run a worker day and night | wait for the end of the preview, or buy something else that promises a service level |

**What would change our mind:** the end of the preview with a promised service level, a way to give an agent rights on single collections by default, and scaling that follows the load. The watch list says where to look and how often we do.

**Launch list. Each line has a way to check it:**

1. The launch check returns an empty list on the real database.
2. A process killed on the real system goes on after a restart. Do it on purpose, during the day.
3. The test queries of chapter 8 run against the real rights of the agent's database user.
4. A backup has been restored once, by the person who will have to do it at night.
5. Every run has a limit for money and for steps.
6. Somebody gets a message when a job has failed three times.
7. The memory for the vectors was calculated for in 12 months, not for today.
8. The list of questions from chapter 9 ran with the final version, and its result is written down.

**What we would leave out on day one:** automatic learning from conversations, more than one agent, and any tool that can change money without a limit. All three can come later. None of them can easily be taken back.
