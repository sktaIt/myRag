import json
import os

from chuncker import Chunker


class jsonChunker(Chunker):
    def __init__(self, chunkSize = 800, chunkOverlapPercentage = 10, itemsPerPage = 20):
        self.chunkSize = chunkSize
        self.chunkOverlapPercentage = chunkOverlapPercentage
        self.itemsPerPage = itemsPerPage

    def chunk(self, documentPath, pagesRange):
        with open(documentPath, encoding="utf-8") as f:
            data = json.load(f)

        title = os.path.basename(documentPath)
        if isinstance(data, dict):
            if isinstance(data.get("title"), str):
                title = data["title"]
            pages = [json.dumps({key: value}, indent=2) for key, value in data.items()]
        elif isinstance(data, list):
            items = [json.dumps(item, indent=2) for item in data]
            pages = ["\n".join(items[i:i + self.itemsPerPage]) for i in range(0, len(items), self.itemsPerPage)]
        else:
            pages = [json.dumps(data, indent=2)]

        startPage, endPage = pagesRange
        return self.splitPages(pages[startPage - 1:endPage], startPage, documentPath, title)
