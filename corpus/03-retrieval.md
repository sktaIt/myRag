# Retrieval, Hybrid Search, and Reranking

## Dense retrieval

Dense retrieval embeds the query with the same model used at index time and
returns the nearest chunk vectors by cosine similarity. It is fast, scales to
millions of chunks with an approximate nearest neighbour index, and handles
paraphrase well.

## BM25 and keyword retrieval

BM25 is a lexical ranking function from classical information retrieval that
scores documents on exact term overlap with the query. A term contributes more
when it is rare across the corpus, more when it appears often in this document
but with sharply diminishing returns, and less when the document is simply
long. BM25 remains excellent at exactly what dense retrieval is worst at: exact
identifiers, error codes, rare proper nouns, internal acronyms, and jargon
absent from the embedding model's training data.

## Hybrid search

Because dense and BM25 fail in complementary ways, running both and merging
their results is close to a free accuracy improvement. This is what hybrid
search means in practice.

Merging is the difficult part, because a cosine similarity of 0.82 and a BM25
score of 14.3 are not comparable: different scales, different distributions,
and BM25 scores are unbounded. Normalising them is fragile because a single
outlier rescales everything.

Reciprocal Rank Fusion avoids the problem by discarding the raw scores and
using only the ranks. Each chunk's fused score is the sum over retrievers of
one divided by (k plus its rank), where k is conventionally 60. The constant
damps the influence of the top position so no single retriever dominates. A
chunk ranked second by both retrievers beats one ranked first by one and
fortieth by the other, because agreement between independent retrievers is
itself evidence of relevance.

## Reranking

Retrieval uses a bi-encoder: the query and each chunk are embedded separately
and then compared, so the model never examines the pair together. That is what
makes searching a million chunks fast, and it is also the accuracy ceiling.

A reranker is a cross-encoder that reads the query and a candidate chunk
jointly and scores their relevance directly. It is far more accurate and far
too slow to run over an entire corpus, which gives the standard two-stage
pattern: retrieve a generous candidate set of perhaps 12 to 50 chunks quickly,
then rerank them and keep the best 3 to 5 for the prompt. Reranking mainly
improves precision — the chunk that truly answers the question moves into the
prompt, and near-miss chunks stop consuming context and confusing the model.

Keeping fetch_k larger than top_k is what gives a reranker anything to do.

## Query transformation

Naive RAG assumes the user's question, embedded as typed, lands near the
answer. Often it does not. Query rewriting resolves pronouns and references
against conversation history into a standalone question, and becomes mandatory
as soon as the application is multi-turn. Multi-query generates several
paraphrases and fuses their results. Decomposition splits compound questions
into sub-questions. HyDE has the model hallucinate a hypothetical answer and
embeds that instead of the question, which works because a fake answer is
structurally closer to a real answer than a question is.
