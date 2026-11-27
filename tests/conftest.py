import json
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from ragLogger import ragLogger
from retriever import retriever

GOLDEN_SET = json.load(open(os.path.join(ROOT, "tests", "goldenSet.json"), encoding="utf-8"))


@pytest.fixture(scope="session")
def rag():
    os.chdir(ROOT)
    instance = retriever(logger=ragLogger("logs/tests.jsonl"))
    if instance.db.count() == 0:
        pytest.skip("database is empty; run: .venv/bin/python indexer.py corpus")
    return instance


@pytest.fixture(scope="session")
def results(rag):
    return {case["question"]: rag.retrieve(case["question"]) for case in GOLDEN_SET}
