# Chapter 1 decisions: when to write everything down

These are our opinions, not product facts.

**Write the intention before the action.** A record that holds only results cannot answer the one question that matters after a crash: did we already try? We accept one more write for each step to get that answer.

**Do not try to be clever about the open order.** The agent could ask the supplier, compare times or let the language model guess. All three can be wrong, and a wrong guess costs money. In this chapter a person decides. Chapter 6 gives the supplier a key with each order, and then nobody has to decide any more.

**One document for the whole run is right to start with.** One read gives the full story, and one update changes the story and its state together. It stops being right when results are large or runs are long. Chapter 2 calculates where the limit is.

**The run needs an id that comes from outside.** The id of the customer's message is good. A number made up by the agent is not, because after a restart it makes up another one.

**What this design costs.** The example needs six small writes for one answer: one for the start and one for each of the five steps. A language model needs seconds to decide. Next to that, a small write does not matter to the customer. We have not measured it, and you should, if your steps are very short.

**When you do not need this.** If every tool of your agent only reads, and a lost answer can simply be asked again, keep the list in memory. The demo agent is then the better agent, because it is shorter. The effort pays off as soon as one tool orders, pays, sends or deletes.

**What it does not solve.** Two things are open at the end of this chapter, and the reader should know both:

1. A second process that starts while the first one is still working sees the same open order and asks a person too early. The lease in chapter 7 makes this rare.
2. A person must decide in 4 of the 20 moments. The order key in chapter 6 brings this down to none.

**A ready-made framework or your own few lines?** MongoDB offers a package that saves the state of a LangGraph agent. If you already use LangGraph, look at it first. Even then you must answer the question of this chapter yourself: which of your tools may be repeated? No package knows that about your supplier.
