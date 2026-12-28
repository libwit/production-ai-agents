# Werkbank, the example in every chapter

Werkbank is a chain of bicycle repair shops. It does not exist. We invented it, with all its people, data and numbers.

- **Two shops appear in the programs:** north and south. The chain has a third one. All of them share one database.
- **The agent** works at the service desk. It answers customers, looks up repairs, orders parts and books appointments.
- **Mira** is a customer of the north shop. She rides a city bike, and its chain is worn. She is allergic to latex.
- **Jon** is another customer. He rides a race bike.
- **The supplier** is another company. Its system keeps an order even if our agent dies.

## Why a repair shop

It is small enough to hold in your head and has every hard problem of a real agent: actions that cost money, customers who tell the agent things that must be forgotten again, three shops that must not see each other's data, and long pauses in which a process is restarted.

## The six failures

The book follows Werkbank from the demo to the launch. In each part something goes wrong first:

1. After a restart the agent orders the same chain twice.
2. The record of a long run no longer fits into its document.
3. A deleted note about an allergy lives on in a summary.
4. A note that is ten seconds old is not found.
5. Nobody can say what the search costs.
6. A customer's message persuades the agent to look into another shop.

None of these is a fault of the language model. A better model would not repair one of them. Each is repaired in the way the data is stored and asked for.

## What you need to follow along

Python 3.12, Node for the cost estimator, and a MongoDB with search, which can run on your own computer. No account and no key. The language model and the embedding model are replaced by small functions that always answer the same, so nothing costs money and every test can be repeated.
