# Generation, Prompting, and Citations

## The grounding instruction

The most important instruction in a RAG prompt is explicit permission to say "I
don't know". A model handed irrelevant context will still produce a confident
answer, because it has been trained to be helpful and nobody told it that
declining is the more helpful move here. State the refusal sentence you want,
verbatim, so you can detect it programmatically later.

## Formatting context

Retrieved passages should be rendered as numbered blocks with a visible source
label, not concatenated into one undifferentiated blob. Numbering is what makes
citation possible at all: the model needs a handle to refer to.

Order the prompt by volatility rather than by importance. A stable system
prompt first, then the retrieved context, then the question last. This ordering
makes prompt caching effective, because caching is a prefix match and any byte
change early in the prompt invalidates everything after it.

## Citations

Demand citations in a format you can parse back, such as bracketed numbers
matching the passage index. Unparseable citations are decorative; parseable
ones let you verify grounding automatically and let a user interface link each
claim to its source.

Parsing citations also yields a free quality signal. An answer containing zero
citations over non-empty context is almost always either a refusal or a
hallucination, and is worth alerting on.

## Context budget

Always enforce a hard character or token ceiling on retrieved text pasted into
the prompt. When the budget truncates the passage list, cite against the
passages that actually survived, not the full retrieved list — numbering
against the full list while dropping passages produces silently wrong
citations.

## Verifying grounding

Instructing a model to cite is not the same as the citations being true. Real
verification splits the answer into atomic claims and asks a cheap judge model
whether each claim is entailed by the passage it cites. Answers with
unsupported claims can then be flagged, regenerated, or blocked.
