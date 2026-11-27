import csv
import os

from chuncker import Chunker


class csvChunker(Chunker):
    def __init__(self, chunkSize = 800, chunkOverlapPercentage = 10, rowsPerPage = 50):
        self.chunkSize = chunkSize
        self.chunkOverlapPercentage = chunkOverlapPercentage
        self.rowsPerPage = rowsPerPage

    def chunk(self, documentPath, pagesRange):
        with open(documentPath, encoding="utf-8", newline="") as f:
            rows = list(csv.reader(f))

        header, rows = rows[0], rows[1:]
        lines = [", ".join(f"{name}: {value}" for name, value in zip(header, row)) + "\n" for row in rows]
        pages = ["".join(lines[i:i + self.rowsPerPage]) for i in range(0, len(lines), self.rowsPerPage)]
        startPage, endPage = pagesRange
        return self.splitPages(pages[startPage - 1:endPage], startPage, documentPath, os.path.basename(documentPath))
