import os
from html.parser import HTMLParser

from chuncker import Chunker

SECTION_MARKER = "\x00section\x00"


class textExtractor(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []
        self.title = ""
        self.h1 = ""
        self.stack = []
        self.sectionMarker = object()

    def handle_starttag(self, tag, attrs):
        self.stack.append(tag)
        if tag in ("section", "article", "h1", "h2", "h3", "h4", "h5", "h6"):
            self.parts.append(self.sectionMarker)
        if tag in ("p", "div", "br", "li", "tr", "h1", "h2", "h3", "h4", "h5", "h6", "section", "article"):
            self.parts.append("\n")

    def handle_endtag(self, tag):
        if tag in self.stack:
            while self.stack.pop() != tag:
                pass
        if tag in ("p", "div", "li", "tr", "h1", "h2", "h3", "h4", "h5", "h6"):
            self.parts.append("\n")

    def handle_data(self, data):
        if "script" in self.stack or "style" in self.stack:
            return
        if "title" in self.stack:
            self.title += data
            return
        if "h1" in self.stack:
            self.h1 += data
        self.parts.append(data)

    def text(self, sectionMarker = ""):
        return "".join(sectionMarker if part is self.sectionMarker else part for part in self.parts)


def extractText(html):
    parser = textExtractor()
    parser.feed(html)
    return parser


class htmlChunker(Chunker):
    def __init__(self, chunkSize = 800, chunkOverlapPercentage = 10, linesPerPage = 50):
        self.chunkSize = chunkSize
        self.chunkOverlapPercentage = chunkOverlapPercentage
        self.linesPerPage = linesPerPage

    def chunk(self, documentPath, pagesRange):
        with open(documentPath, encoding="utf-8") as f:
            parser = extractText(f.read())

        title = parser.title.strip() or parser.h1.strip() or os.path.basename(documentPath)

        startPage, endPage = pagesRange
        sections = []
        newSection = True
        lineIndex = 0
        for line in parser.text("\n" + SECTION_MARKER + "\n").splitlines():
            line = line.strip()
            if line == SECTION_MARKER:
                newSection = True
                continue
            if not line:
                continue
            pageNumber = lineIndex // self.linesPerPage + 1
            lineIndex += 1
            if pageNumber < startPage or pageNumber > endPage:
                continue
            if newSection or not sections:
                sections.append([pageNumber, ""])
                newSection = False
            sections[-1][1] += line + "\n"
        return self.sectionsToChunks(sections, documentPath, title)
