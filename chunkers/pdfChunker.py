import os
import re

from pypdf import PdfReader

from chuncker import Chunker


class pdfChunker(Chunker):
    def __init__(self, chunkSize = 800, chunkOverlapPercentage = 10):
        self.chunkSize = chunkSize
        self.chunkOverlapPercentage = chunkOverlapPercentage

    def chunk(self, documentPath, pagesRange):
        reader = PdfReader(documentPath)
        startPage, endPage = pagesRange
        title = (reader.metadata and reader.metadata.title) or os.path.basename(documentPath)

        sections = []
        for pageNumber in range(startPage, min(endPage, len(reader.pages)) + 1):
            text = reader.pages[pageNumber - 1].extract_text() or ""
            for paragraph in re.split(r"\n\s*\n", text):
                sections.append((pageNumber, paragraph))
        return self.sectionsToChunks(sections, documentPath, title)
