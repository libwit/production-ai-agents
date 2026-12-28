# Production AI Agents: facts, programs and decisions

The working files for the book **Production AI Agents: An Independent Guide for Teams Building on MongoDB**, by Libwit. The book is being written. This is what it is made from: checked facts, programs that ran, and our reasons.

**Independent work.** It is not affiliated with, sponsored by or endorsed by MongoDB, Inc. MongoDB, Atlas and Voyage AI are trademarks of MongoDB, Inc., used here only to name the products we write about.

**Written with AI tools.** Every program here was run, and every product fact links to its source.

## What is in here

| Folder | What it holds |
|---|---|
| `facts/` | what MongoDB's products do, one page per chapter, in our own words, each fact with its official page and the day we read it |
| `programs/` | what each program shows, the program itself, and what we tested |
| `decisions/` | our opinions: when to do it this way, when not, and what it costs |
| `code/` | the programs and their tests, in Python |
| `skills/embedding-cost-estimator/` | a free skill for coding agents, also usable by hand: what embeddings cost per month, and how much memory the vectors need |
| `werkbank.md` | the invented repair shop that runs through every chapter |
| `WATCHPOINTS.md` | the facts that will go out of date first |

## The chapters

| # | Chapter | The question |
|---|---|---|
| 1 | The Agent That Forgot | Why did the demo work and the first week fail? |
| 2 | One Run, One Record | How do I store messages, steps and tool calls? |
| 3 | What to Keep, What to Forget | What is memory, and when must it go? |
| 4 | Finding the Right Memory | Why does the agent not find what it saved a second ago? |
| 5 | What Embeddings Really Cost | What will this cost per month, and what do I change first? |
| 6 | Tools Without Regret | How do I stop the agent from ordering twice? |
| 7 | Agents That Wake Up | How does work start without a person typing? |
| 8 | Three Shops, One Database | How do I keep customers apart, also from a tricked agent? |
| 9 | Proof, Not Feelings | How do I know it got better? |
| 10 | Going Live, or Letting Them Run It | What do I need on launch day, and should I use Agent Engine instead? |

## Run the programs

You need Python 3.12 and Node.

```
cd code
python -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python -m pytest -rs
```

Without `MONGODB_URI` the tests use a stand-in in memory. **The stand-in checks our logic. It proves nothing about MongoDB itself.** The tests that need the real thing are then skipped and say so.

With a MongoDB 8.2 or later that has search, all tests run. On 8.0 one test is skipped, because our local 8.0 refused `$rankFusion`; `programs/chapter-04.md` has the details. One way is MongoDB's own image for local work:

```
docker run -d -p 127.0.0.1:27017:27017 mongodb/mongodb-atlas-local:8.3.18
MONGODB_URI="mongodb://localhost:27017/?directConnection=true" .venv/bin/python -m pytest -rs
```

This database has no password, so it listens on your own computer only. The tests make a database with a random name and remove only that one. The same tests run here on GitHub after every change, against MongoDB 8.0 and 8.3.

## The cost estimator

```
node skills/embedding-cost-estimator/scripts/estimate.mjs skills/embedding-cost-estimator/examples/three-repair-shops.json
```

It runs on your computer, needs no key and sends nothing. To use it as a skill, copy the folder to where your coding agent looks for skills.

## Found a mistake?

Please open an issue with the page and what it says today. Facts go out of date, and we would rather hear it from you than from a reader in production.

## Licence

MIT, see `LICENSE`.
