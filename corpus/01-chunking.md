# Chunking Strategies

Chunking is the process of splitting source documents into smaller retrievable
units before embedding them. The chunk is the atomic unit of retrieval: your
system can only ever return whole chunks, so chunking decides what it is
capable of finding.

## Why chunk at all

Two reasons. First, embedding models have an input limit, and more importantly
their quality degrades on long inputs — a single vector cannot faithfully
represent a 40-page document covering nine topics. Second, context is expensive
and noisy; returning a whole document to answer a one-line question wastes
tokens and dilutes the model's attention.

## Chunk size

Chunk size is the single most impactful parameter in a RAG system. Small chunks
of 200 to 400 characters give precise retrieval but often lack the surrounding
context needed to make sense on their own. Large chunks above 2000 characters
retain context but produce blurry embeddings, because the vector averages over
several unrelated topics and matches nothing strongly. Most prose documentation
works well between 800 and 1500 characters. Always measure rather than guess:
change the size, re-index, and re-run your retrieval metrics.

## Chunk overlap

Chunk overlap means repeating the last N characters of one chunk at the start
of the next. Overlap exists because chunk boundaries are guesses, and a
sentence or definition that straddles a boundary would otherwise be split in
half and become unretrievable in either chunk. Typical overlap is 10 to 20
percent of chunk size. The cost of overlap is a larger index and occasional
duplicate results near boundaries.

## Recursive character splitting

The standard strategy is recursive character splitting. It tries to split on
the largest natural boundary that fits the size budget, and falls back to
progressively smaller ones only when needed: paragraph breaks first, then line
breaks, then sentences, then words. The effect is that chunks tend to end where
a human would end them, rather than mid-sentence.

## Advanced strategies

Semantic chunking embeds each sentence and cuts the document where the
similarity between consecutive sentences drops, placing boundaries at real
topic changes instead of at arbitrary character counts.

Contextual chunking prepends a short LLM-generated summary to each chunk,
situating it within its parent document before embedding. This produces large
measured retrieval gains because chunks stop being anonymous fragments.

Parent document retrieval embeds small chunks for precise matching but returns
the larger surrounding section to the language model, decoupling what matches
best from what the model needs to read.
