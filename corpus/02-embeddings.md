# Embeddings and Vector Search

An embedding is a fixed-length list of numbers representing a piece of text,
produced by a model trained so that texts with similar meaning land near each
other in the vector space. Retrieval is then a geometry problem: embed the
question, find the nearest chunk vectors.

## Similarity

Cosine similarity is the standard measure. It compares the angle between two
vectors and ignores their magnitude, which matters because a long document and
a short one about the same topic should score as similar. When vectors are
normalised to unit length, cosine similarity and dot product are identical, so
most systems normalise at index time and use the cheaper dot product.

## Dense versus sparse

Dense embeddings come from neural models and capture meaning: they can match
"how do I cancel my plan" to a passage about "subscription termination" with no
shared words at all. Sparse or lexical representations such as BM25 score on
exact term overlap. Dense retrieval fails on rare tokens it has never seen —
internal product codes, error identifiers, unusual proper nouns — because the
model has no meaningful representation for them.

## Document and query asymmetry

Many modern embedding models embed a query differently from a document, using a
different instruction prefix or a separate head. Keeping separate
embed_documents and embed_query methods in your interface preserves the ability
to adopt such a model later without touching every call site.

## The re-indexing rule

Vectors from two different embedding models occupy unrelated spaces and are not
comparable. Querying an index built with model A using a vector from model B
returns confident but meaningless results, and no error is raised anywhere.
Changing your embedding model therefore requires a full re-index of the corpus.
Record the embedder name alongside the index so this mistake is detectable.

## Determinism

Embeddings must be reproducible across processes and deployments. A classic bug
is building a lexical embedding on Python's built-in hash function, which is
randomly salted per process, so the index silently stops matching after a
restart. Use a stable hash such as blake2b.
