import bisect
import os

SEPARATORS = ["\n\n", "\n", ". ", " "]


class Chunker:
    def chunk(self, documentPath, pagesRange, **settings):
        if type(self) is not Chunker:
            raise NotImplementedError(f"{type(self).__name__} has no chunk method yet")

        chunker = self.chunkerFor(documentPath, **settings)
        return chunker.chunk(documentPath, pagesRange)

    def chunkerFor(self, documentPath, **settings):
        extension = os.path.splitext(documentPath)[1].lower()
        match extension:
            case ".pdf":
                from chunkers.pdfChunker import pdfChunker as chunkerClass
            case ".csv":
                from chunkers.csvChunker import csvChunker as chunkerClass
            case ".md" | ".markdown":
                from chunkers.markdownChunker import markdownChunker as chunkerClass
            case ".docx":
                from chunkers.docxChunker import docxChunker as chunkerClass
            case ".epub":
                from chunkers.epubChunker import epubChunker as chunkerClass
            case ".json":
                from chunkers.jsonChunker import jsonChunker as chunkerClass
            case ".html" | ".htm":
                from chunkers.htmlChunker import htmlChunker as chunkerClass
            case ".txt":
                from chunkers.txtChunker import txtChunker as chunkerClass
            case _:
                raise ValueError(f"Unsupported document type: {extension}")

        return chunkerClass(**settings)

    def splitPages(self, pages, startPage, documentPath, title):
        pageStarts = []
        text = ""
        for page in pages:
            pageStarts.append(len(text))
            text += page if page.endswith("\n") else page + "\n"

        overlap = int(self.chunkSize * self.chunkOverlapPercentage / 100)
        step = max(self.chunkSize - overlap, 1)

        chunks = []
        for start in range(0, len(text), step):
            pageNumber = startPage + bisect.bisect_right(pageStarts, start) - 1
            chunks.append({
                "text": text[start:start + self.chunkSize],
                "metadata": {"source": documentPath, "page": pageNumber, "title": title},
            })
            if start + self.chunkSize >= len(text):
                break
        return chunks

    def sectionsToChunks(self, sections, documentPath, title):
        chunks = []
        for pageNumber, text in sections:
            text = text.strip()
            if not text:
                continue
            for piece in self.recursiveSplit(text, SEPARATORS):
                chunks.append({
                    "text": piece,
                    "metadata": {"source": documentPath, "page": pageNumber, "title": title},
                })
        return chunks

    def recursiveSplit(self, text, separators):
        if len(text) <= self.chunkSize:
            return [text]

        if not separators:
            overlap = int(self.chunkSize * self.chunkOverlapPercentage / 100)
            step = max(self.chunkSize - overlap, 1)
            return [text[i:i + self.chunkSize] for i in range(0, len(text) - overlap, step)]

        separator, rest = separators[0], separators[1:]
        if separator not in text:
            return self.recursiveSplit(text, rest)

        pieces = []
        current = ""
        for part in text.split(separator):
            candidate = current + separator + part if current else part
            if len(candidate) <= self.chunkSize:
                current = candidate
                continue
            if current:
                pieces.append(current)
            if len(part) <= self.chunkSize:
                current = part
            else:
                pieces.extend(self.recursiveSplit(part, rest))
                current = ""
        if current:
            pieces.append(current)
        return pieces
