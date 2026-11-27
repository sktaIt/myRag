import os
import zipfile
import xml.etree.ElementTree as ET

from chuncker import Chunker

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


class docxChunker(Chunker):
    def __init__(self, chunkSize = 800, chunkOverlapPercentage = 10, paragraphsPerPage = 20):
        self.chunkSize = chunkSize
        self.chunkOverlapPercentage = chunkOverlapPercentage
        self.paragraphsPerPage = paragraphsPerPage

    def chunk(self, documentPath, pagesRange):
        with zipfile.ZipFile(documentPath) as doc:
            body = ET.fromstring(doc.read("word/document.xml"))
            core = ET.fromstring(doc.read("docProps/core.xml")) if "docProps/core.xml" in doc.namelist() else None

        pages = [[]]
        hasBreaks = False
        for paragraph in body.iter(W + "p"):
            text = ""
            for element in paragraph.iter():
                isBreak = (element.tag == W + "br" and element.get(W + "type") == "page") or element.tag == W + "lastRenderedPageBreak"
                if isBreak and (text or pages[-1]):
                    hasBreaks = True
                    if text:
                        pages[-1].append(text)
                        text = ""
                    pages.append([])
                elif element.tag == W + "t":
                    text += element.text or ""
            if text:
                pages[-1].append(text)

        if not hasBreaks:
            paragraphs = pages[0]
            pages = [paragraphs[i:i + self.paragraphsPerPage] for i in range(0, len(paragraphs), self.paragraphsPerPage)]
        pages = ["\n".join(page) for page in pages]

        title = os.path.basename(documentPath)
        titleElement = core.find("{http://purl.org/dc/elements/1.1/}title") if core is not None else None
        if titleElement is not None and (titleElement.text or "").strip():
            title = titleElement.text.strip()

        startPage, endPage = pagesRange
        return self.splitPages(pages[startPage - 1:endPage], startPage, documentPath, title)
