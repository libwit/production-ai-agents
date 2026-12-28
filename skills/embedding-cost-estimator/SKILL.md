---
name: embedding-cost-estimator
description: Estimates what text embeddings cost per month and how much memory the vectors need, for Automated Embedding in Atlas or direct calls to the Voyage API, with list prices for the Voyage 4 models. Use when someone plans vector search, semantic search, RAG or agent memory and asks what embeddings will cost, which embedding model is cheaper, whether batch jobs pay off, or how much memory a vector index needs. Not for language model costs and not for cluster prices.
---

# Embedding cost estimator

Works out embedding costs from the user's own numbers with a small script. The script never goes online, needs no key and sends nothing anywhere.

## Steps

1. **Collect four numbers.** Look in the project first, then ask for what is missing.

   | Input | Meaning | If nobody knows |
   |---|---|---|
   | `documents` | pieces of text that get a vector. If long texts are split, count the pieces | ask, there is no useful guess |
   | `tokens_per_document` | average length of one piece, at most 32,000 | see step 3 |
   | `queries_per_month` | searches, also those an agent makes by itself | 0, and say in the first sentence that searches are missing from the price |
   | `tokens_per_query` | average length of a search text | 0, together with the line above |

2. **Ask about change.** `new_documents_per_month`, and `rewritten_documents_per_month`: how often a month an existing document is embedded again. It can be more than the number of documents. With Automated Embedding in Atlas, count only the updates that change the words of the text field. With direct calls, count every call, also when the words are the same. If nobody knows, leave both inputs out and say so.

3. **Measure the length.** Best: take at least 20 real documents and count tokens with the tokenizer of the chosen model. If that is not possible:
   - English: characters divided by 4.
   - Any other language: run the script twice, with characters divided by 4 and divided by 2, and give the range.
   - Texts above 32,000 tokens must be split, the script refuses them. If no piece size is set, use pieces of 500 tokens without overlap. The size hardly changes the token cost, but smaller pieces need more memory. Overlap raises both.

   Say in the answer which way you took.

4. **Write the inputs into a JSON file** and run the script:

   ```
   node scripts/estimate.mjs input.json
   ```

   Optional inputs:

   | Input | Default | Meaning |
   |---|---|---|
   | `dimensions` | 1024 | 256, 512, 1024 or 2048 |
   | `free_tokens_left` | the full one-time allowance | 0 if it is used up. If the system already runs, or the organisation already uses the model, and nobody knows what is left: run the script twice, with the default and with 0 |
   | `months_ahead` | 12 | how far ahead the memory is planned |
   | `fixed_region` | false | true if Atlas must run the embedding with one cloud provider or in one geography |

   `--json` prints the raw numbers.

5. **Pick the row.** `atlas` = MongoDB Atlas creates the embeddings by itself. `voyage` = the program calls the Voyage API. If the user names no model, use `voyage-4` and mention the prices of `voyage-4-lite` and `voyage-4-large` beside it.

6. **Answer in this order:** first month, how many months stay at $0, each month after that, memory, one suggestion. Then list every number that was assumed, and always say whether the free allowance was counted as unused.

## Which suggestion to make

Take the first one that fits:

1. **The vectors may not fit in memory.** First find out how they are stored: Automated Embedding uses `scalar` and an index on the user's own vectors uses full precision (`float`), unless the index definition says otherwise. Take that row. Then ask which cluster it is; the script does not know, and never guess. If the row needs more than the cluster has free for search, compare it with the rows below, and measure the search quality before and after a change.
2. **The program calls the Voyage API again for texts whose words did not change:** store a fingerprint of the text beside its vector and skip the call when it is the same. Not needed with Automated Embedding: by MongoDB's description it reacts only when the text field changes.
3. **The first build is larger than the free allowance and can wait 12 hours. Only when the program calls the Voyage API:** use up the free tokens in normal calls, then send the rest as a batch job. Compare the three build columns: a batch job for everything can cost more than normal calls, because it gets no free tokens. MongoDB lists no batch price for Automated Embedding in Atlas.
4. **The first month and each later month cost only a few dollars:** change nothing. Say so.
5. **Otherwise** a smaller model, tested on real questions first.

## Rules

- If the script reports an error, fix the input. Do not calculate by hand instead.
- If it warns that the prices are old, open the two source pages named in `references/prices.json`, correct the prices and the date, and say so.
- Say that these are list prices without tax and without the cluster.
- `fixed_region` is only a price. It does not prove where data is stored or processed. Send questions about data protection to the provider's own documents.
- Do not promise a saving. Show both numbers.

## About

An independent tool by Libwit. It is not affiliated with, sponsored by or endorsed by MongoDB, Inc. MongoDB and Voyage AI are trademarks of MongoDB, Inc., used here only to name the products the prices belong to.
