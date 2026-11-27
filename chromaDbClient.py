import hashlib

import chromadb


class chromaDbClient:
    def __init__(self, path = "chroma", collectionName = "documents"):
        self.client = chromadb.PersistentClient(path=path)
        self.collection = self.client.get_or_create_collection(
            collectionName, configuration={"hnsw": {"space": "cosine"}}
        )

    def store(self, chunks):
        ids = [self.chunkId(chunk) for chunk in chunks]
        self.collection.upsert(
            ids=ids,
            documents=[chunk["text"] for chunk in chunks],
            embeddings=[chunk["embedding"] for chunk in chunks],
            metadatas=[{**chunk["metadata"], "model": chunk["model"]} for chunk in chunks],
        )
        return ids

    def search(self, query, count = 5):
        result = self.collection.query(
            query_embeddings=[query["embedding"]],
            n_results=count,
            where={"model": query["model"]},
        )
        return [
            {"id": id, "text": text, "metadata": metadata, "distance": distance}
            for id, text, metadata, distance in zip(
                result["ids"][0], result["documents"][0], result["metadatas"][0], result["distances"][0]
            )
        ]

    def get(self, ids = None, where = None):
        result = self.collection.get(ids=ids, where=where)
        return [
            {"id": id, "text": text, "metadata": metadata}
            for id, text, metadata in zip(result["ids"], result["documents"], result["metadatas"])
        ]

    def count(self):
        return self.collection.count()

    def delete(self, ids = None, where = None):
        self.collection.delete(ids=ids, where=where)

    def chunkId(self, chunk):
        key = f'{chunk["model"]}|{chunk["metadata"]["source"]}|{chunk["metadata"]["page"]}|{chunk["text"]}'
        return hashlib.sha256(key.encode()).hexdigest()
