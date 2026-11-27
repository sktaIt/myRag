import json
import os
from datetime import datetime, timezone


class ragLogger:
    def __init__(self, path = "logs/rag.jsonl"):
        self.path = path
        os.makedirs(os.path.dirname(path) or ".", exist_ok=True)

    def log(self, question, results):
        entry = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "question": question,
            **{stage: [self.describe(chunk, rank) for rank, chunk in enumerate(chunks, 1)] for stage, chunks in results.items()},
        }
        with open(self.path, "a", encoding="utf-8") as f:
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")
        return entry

    def describe(self, chunk, rank):
        return {
            "rank": rank,
            "id": chunk["id"],
            "source": chunk["metadata"]["source"],
            "page": chunk["metadata"]["page"],
            "foundBy": chunk.get("foundBy"),
            "similarity": 1 - chunk["distance"] if "distance" in chunk else None,
            "bm25": chunk.get("bm25"),
            "rerankScore": chunk.get("rerankScore"),
            "rrf": chunk.get("rrf"),
            "text": chunk["text"],
        }

    def read(self):
        if not os.path.exists(self.path):
            return []
        with open(self.path, encoding="utf-8") as f:
            return [json.loads(line) for line in f if line.strip()]
