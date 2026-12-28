# Chapter 5 decisions: what to change first when the bill is too high

These are our opinions, not product facts.

**Find out which of the four parts is big before you change anything.** The bill has a first build, new texts, rewritten texts and searches. In our example the searches are almost nothing. A team that starts by saving searches there works on the wrong part for a week.

**Our order, cheapest change first:**

1. **Look at the total.** If it is a few dollars a month, stop. Your time costs more.
2. **Stop paying for unchanged texts.** If your program embeds a whole document each time somebody changes the price or the status, the fingerprint in `save_text` ends that.
3. **Embed less.** Old, empty and double notes cost the same as good ones, and they make the search worse.
4. **Use the batch price for the first build**, if you call the service yourself and can wait. Use up the free tokens first.
5. **Try a smaller model** with your own questions, and measure before and after.
6. **Fewer numbers in each vector, or a smaller way to store them.** This saves memory, not tokens.

With the voyage-4 models there is one more way: make the stored vectors with a large model and the ones for the questions with a small one, because Voyage calls them compatible. Compared with the large model for both, this makes the searches cheaper. In our example that saves almost nothing. We have not tested what it does to the quality, and we have not checked whether Automated Embedding allows two models for one index.

**Memory is the part that surprises people.** Tokens are paid once for a text that does not change. Memory is needed every hour of every month. In our example the vectors in full precision need almost four times the memory of the `scalar` ones. So the question "how are my vectors stored?" is worth more than the question "which model is two cents cheaper?".

**Automated Embedding or your own calls?** On Atlas, where it is no longer a preview, we would take Automated Embedding for most teams of the size of Werkbank: less code, no fingerprint, and no gap in which a text has an old vector because somebody forgot a call. On the Community Edition it still is a preview, so there we would call the service ourselves. We would also do that if we need the batch price for a very large first build, a model that is not offered there, or the same vectors in a second system.

**Small vectors need a test, not courage.** Decide before the measurement which recall is good enough. If you look at the number first, every number looks good enough.

**When embeddings are the wrong tool.** For order numbers, names and exact terms a search by words is better and needs no model. For twenty notes of one customer, read all twenty.

**What our numbers leave out.** The price of the cluster, tax, the language model that reads the results, and your own time. The language model is often the larger bill. Measure it too, chapter 9 shows how.
