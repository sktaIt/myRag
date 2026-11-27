import pytest

from conftest import GOLDEN_SET
from retrievalMetrics import hitAtK, recallAtK, reciprocalRank

K = 5

MIN_HIT_RATE = 0.8
MIN_MRR = 0.6
MIN_RECALL = 0.75


@pytest.mark.parametrize("case", GOLDEN_SET, ids=[case["question"] for case in GOLDEN_SET])
def test_correct_chunk_in_top_k(case, results):
    chunks = results[case["question"]]["reranked"]
    top = [f'{chunk["metadata"]["source"]}: {chunk["text"][:40]!r}' for chunk in chunks[:K]]
    assert hitAtK(chunks, case["expected"], K), f"no correct chunk in top {K}:\n" + "\n".join(top)


@pytest.mark.parametrize("stage", ["beforeRerank", "reranked"])
def test_metrics(stage, results):
    hits, ranks, recalls = [], [], []
    for case in GOLDEN_SET:
        chunks = results[case["question"]][stage]
        hits.append(hitAtK(chunks, case["expected"], K))
        ranks.append(reciprocalRank(chunks, case["expected"], K))
        recalls.append(recallAtK(chunks, case["expected"], K))

    hitRate = sum(hits) / len(hits)
    mrr = sum(ranks) / len(ranks)
    recall = sum(recalls) / len(recalls)
    print(f"\n{stage}: hit@{K} {hitRate:.2f}  MRR@{K} {mrr:.2f}  recall@{K} {recall:.2f}  ({len(GOLDEN_SET)} questions)")

    assert hitRate >= MIN_HIT_RATE
    assert mrr >= MIN_MRR
    assert recall >= MIN_RECALL


def test_logger_records_every_question(rag, results):
    logged = {entry["question"] for entry in rag.logger.read()}
    assert all(case["question"] in logged for case in GOLDEN_SET)
