import sys

from chromaDbClient import chromaDbClient
from embedder import embedder as defaultEmbedder
from keywordSearch import keywordSearch
from ragLogger import ragLogger
from reranker import reranker as defaultReranker

RRF_K = 60


class retriever:
    def __init__(self, embedder = None, db = None, reranker = None, logger = None):
        self.embedder = embedder or defaultEmbedder()
        self.db = db or chromaDbClient()
        self.keywordSearch = keywordSearch(self.db)
        self.reranker = reranker or defaultReranker()
        self.logger = logger or ragLogger()

    def retrieve(self, question, count = 10):
        vectorResults = self.db.search(self.embedder.embedQuery(question), count)
        keywordResults = self.keywordSearch.search(question, count)
        beforeRerank = self.fuse(vectorResults, keywordResults)

        unique = {result["id"]: result for result in vectorResults + keywordResults}
        scores = {chunk["id"]: chunk["rerankScore"] for chunk in self.reranker.rerank(question, list(unique.values()))}
        for results in (vectorResults, keywordResults):
            for result in results:
                result["rerankScore"] = scores[result["id"]]
            results.sort(key=lambda result: result["rerankScore"], reverse=True)

        for chunk in beforeRerank:
            chunk["rerankScore"] = scores[chunk["id"]]
        results = {"beforeRerank": beforeRerank, "reranked": self.fuse(vectorResults, keywordResults)}
        self.logger.log(question, results)
        return results

    def fuse(self, vectorResults, keywordResults):
        merged = {}
        for method, results in (("vector", vectorResults), ("keyword", keywordResults)):
            for rank, result in enumerate(results):
                chunk = merged.setdefault(result["id"], {**result, "foundBy": [], "rrf": 0.0})
                chunk.update(result)
                chunk["foundBy"].append(method)
                chunk["rrf"] += 1 / (RRF_K + rank + 1)

        return sorted(merged.values(), key=lambda chunk: chunk["rrf"], reverse=True)


if __name__ == "__main__":
    for result in retriever().retrieve(" ".join(sys.argv[1:]))["reranked"]:
        print(f'{result["rrf"]:.4f}  {"+".join(result["foundBy"]):14}  {result["metadata"]["source"]} p{result["metadata"]["page"]}')
        print(f'       {result["text"][:100]!r}')
