import os

from chuncker import Chunker


class txtChunker(Chunker):
    def __init__(self, chunkSize = 800, chunkOverlapPercentage = 10, linesPerPage = 50):
        self.chunkSize = chunkSize
        self.chunkOverlapPercentage = chunkOverlapPercentage
        self.linesPerPage = linesPerPage

    def chunk(self, documentPath, pagesRange):
        with open(documentPath, encoding="utf-8") as f:
            lines = f.readlines()

        title = next((line.strip() for line in lines if line.strip()), os.path.basename(documentPath))
        pages = ["".join(lines[i:i + self.linesPerPage]) for i in range(0, len(lines), self.linesPerPage)]
        startPage, endPage = pagesRange
        return self.splitPages(pages[startPage - 1:endPage], startPage, documentPath, title)
