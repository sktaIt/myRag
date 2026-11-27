import os

from chuncker import Chunker

LINES_PER_PAGE = 50


class markdownChunker(Chunker):
    def __init__(self, chunkSize = 800, chunkOverlapPercentage = 10):
        self.chunkSize = chunkSize
        self.chunkOverlapPercentage = chunkOverlapPercentage

    def chunk(self, documentPath, pagesRange):
        with open(documentPath, encoding="utf-8") as f:
            lines = f.readlines()

        title = os.path.basename(documentPath)
        for line in lines:
            if line.startswith("#"):
                title = line.lstrip("#").strip()
                break

        startPage, endPage = pagesRange
        sections = []
        inCodeBlock = False
        for i in range((startPage - 1) * LINES_PER_PAGE, min(endPage * LINES_PER_PAGE, len(lines))):
            line = lines[i]
            if line.startswith("```"):
                inCodeBlock = not inCodeBlock
            if not sections or (line.startswith("#") and not inCodeBlock):
                sections.append([i // LINES_PER_PAGE + 1, ""])
            sections[-1][1] += line
        return self.sectionsToChunks(sections, documentPath, title)
