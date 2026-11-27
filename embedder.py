from sentence_transformers import SentenceTransformer

QUERY_PREFIX = "Represent this sentence for searching relevant passages: "


class embedder:
    def __init__(self, modelName = "BAAI/bge-small-en-v1.5"):
        self.modelName = modelName
        self.model = SentenceTransformer(modelName)

    def embedChunks(self, chunks):
        vectors = self.model.encode([chunk["text"] for chunk in chunks], normalize_embeddings=True)
        for chunk, vector in zip(chunks, vectors):
            chunk["embedding"] = vector.tolist()
            chunk["model"] = self.modelName
        return chunks

    def embedQuery(self, query):
        vector = self.model.encode(QUERY_PREFIX + query, normalize_embeddings=True)
        return {"text": query, "embedding": vector.tolist(), "model": self.modelName}
