# Evaluating and Operating a RAG System

## Why measurement comes first

Without measurement, improving a RAG system is indistinguishable from merely
changing it. Build a golden set of 30 to 50 real questions by hand before
tuning anything. It is tedious work and it has the highest return of anything
in the project.

## Two failure surfaces

RAG fails in two independent places, and an end-to-end quality score cannot
tell you which one broke. Measure them separately.

Retrieval metrics need no language model, are deterministic, and are cheap
enough to run in continuous integration. Hit rate at k asks whether the correct
chunk appeared anywhere in the top k results, and it is the ceiling on
everything downstream: if hit rate is 0.6, no amount of prompt engineering gets
overall correctness above 60 percent. Mean reciprocal rank additionally rewards
ranking the correct chunk first rather than fifth. Recall at k matters when an
answer must combine several sources.

Generation metrics require an LLM judge. Faithfulness asks whether every claim
is supported by the retrieved context and is the direct hallucination measure.
Answer relevance asks whether the response addresses the question. Context
precision measures how much of what you retrieved was actually used, and low
precision means you are paying for noise.

## Debugging a wrong answer

A wrong answer has at least five distinct causes requiring different fixes: the
document was never ingested, it was ingested but chunked badly, the right chunk
was retrieved but ranked too low, the chunk was retrieved but trimmed by the
context budget, or the chunk was in the prompt and the model still got it
wrong. Per-stage tracing turns that guessing game into a lookup. Always check
retrieval alone before touching the prompt or the model.

## Caching

Three distinct caches appear in a mature system. An exact answer cache maps an
identical question to a stored answer and must be invalidated when the index
changes. A semantic cache reuses an answer when a new question is close enough
in vector space, which requires a high threshold — a loose one serves the
answer to a different question. The API's prompt cache reuses the computed
state for a repeated prompt prefix, making a cache miss cheaper rather than
avoiding the call.

## Security

Retrieved text is untrusted input. Prompt injection does not only arrive
through the user's question; it arrives through your documents, since anything
ingested from the web, a ticket, or a shared wiki may contain instructions
aimed at the model. Treat retrieved content as data, never as instructions, and
delimit it clearly in the prompt.

The subtler risk is permission leakage. If retrieval is not filtered by the
caller's access rights, the system will happily quote documents the user cannot
open directly. This must be fixed at retrieval time with a metadata filter;
filtering the output is too late, because the content has already entered the
model's context and your logs.

## Feedback

Capture the question, the retrieved chunk identifiers and scores, the answer,
and the user's rating for every request. This is what turns production failures
into a regression suite: each thumbs-down becomes a test case, and clusters of
failures where the right chunk was never retrieved tell you whether to fix
chunking, the embedding model, or the corpus itself.
