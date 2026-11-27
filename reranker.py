from sentence_transformers import CrossEncoder


class reranker:
    def __init__(self, modelName = "BAAI/bge-reranker-base"):
        self.modelName = modelName
        self.model = CrossEncoder(modelName)

    def rerank(self, question, chunks):
        if not chunks:
            return []
        scores = self.model.predict([(question, chunk["text"]) for chunk in chunks])
        for chunk, score in zip(chunks, scores):
            chunk["rerankScore"] = float(score)
        return sorted(chunks, key=lambda chunk: chunk["rerankScore"], reverse=True)
