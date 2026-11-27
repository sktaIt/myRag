import os
import sys

from chuncker import Chunker
from chromaDbClient import chromaDbClient
from embedder import embedder as defaultEmbedder

ALL_PAGES = (1, sys.maxsize)


class indexer:
    def __init__(self, chunker = None, embedder = None, db = None):
        self.chunker = chunker or Chunker()
        self.embedder = embedder or defaultEmbedder()
        self.db = db or chromaDbClient()

    def index(self, folderPath, **chunkSettings):
        indexed = {}
        for root, folders, files in os.walk(folderPath):
            folders[:] = [folder for folder in folders if not folder.startswith(".")]
            for fileName in sorted(files):
                if fileName.startswith("."):
                    continue
                path = os.path.join(root, fileName)
                try:
                    chunks = self.chunker.chunk(path, ALL_PAGES, **chunkSettings)
                except (ValueError, NotImplementedError) as error:
                    print(f"skipped {path}: {error}")
                    continue

                self.db.delete(where={"source": path})
                if chunks:
                    self.db.store(self.embedder.embedChunks(chunks))
                indexed[path] = len(chunks)
                print(f"indexed {path}: {len(chunks)} chunks")
        return indexed


if __name__ == "__main__":
    indexer().index(sys.argv[1] if len(sys.argv) > 1 else "corpus")
