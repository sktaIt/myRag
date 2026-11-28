import json
import os

import pytest

from conftest import GOLDEN_SET
from retrievalMetrics import hitAtK, ndcgAtK, precisionAtK, recallAtK, reciprocalRank

K = 5

METRICS_PATH = "logs/metrics.json"

STAGES = ["vector", "keyword", "beforeRerank", "reranked"]

MIN_HIT_RATE = 0.8
MIN_MRR = 0.6
MIN_RECALL = 0.75


def stageMetrics(results, stage):
    rankedLists = [results[case["question"]][stage] for case in GOLDEN_SET]
    expectedLists = [case["expected"] for case in GOLDEN_SET]

    def mean(metric):
        return sum(metric(chunks, expected, K) for chunks, expected in zip(rankedLists, expectedLists)) / len(GOLDEN_SET)

    return {
        f"recall@{K}": mean(recallAtK),
        f"precision@{K}": mean(precisionAtK),
        f"hitRate@{K}": mean(hitAtK),
        f"MRR@{K}": mean(reciprocalRank),
        f"nDCG@{K}": ndcgAtK(rankedLists, expectedLists, K),
    }


@pytest.mark.parametrize("case", GOLDEN_SET, ids=[case["question"] for case in GOLDEN_SET])
def test_correct_chunk_in_top_k(case, results):
    chunks = results[case["question"]]["reranked"]
    top = [f'{chunk["metadata"]["source"]}: {chunk["text"][:40]!r}' for chunk in chunks[:K]]
    assert hitAtK(chunks, case["expected"], K), f"no correct chunk in top {K}:\n" + "\n".join(top)


def test_metrics_report(results):
    report = {stage: stageMetrics(results, stage) for stage in STAGES}
    names = list(report[STAGES[0]])
    print(f"\n{len(GOLDEN_SET)} questions")
    print(f'{"stage":14}' + "".join(f"{name:>14}" for name in names))
    for stage, metrics in report.items():
        print(f"{stage:14}" + "".join(f"{metrics[name]:>14.2f}" for name in names))
        assert all(0.0 <= value <= 1.0 for value in metrics.values())

    os.makedirs(os.path.dirname(METRICS_PATH), exist_ok=True)
    with open(METRICS_PATH, "w", encoding="utf-8") as file:
        json.dump({"questions": len(GOLDEN_SET), "k": K, "stages": report}, file, indent=2)


@pytest.mark.parametrize("stage", ["beforeRerank", "reranked"])
def test_metrics(stage, results):
    metrics = stageMetrics(results, stage)
    assert metrics[f"hitRate@{K}"] >= MIN_HIT_RATE
    assert metrics[f"MRR@{K}"] >= MIN_MRR
    assert metrics[f"recall@{K}"] >= MIN_RECALL


def test_logger_records_every_question(rag, results):
    logged = {entry["question"] for entry in rag.logger.read()}
    assert all(case["question"] in logged for case in GOLDEN_SET)
