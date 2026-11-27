import os
import posixpath
import zipfile
import xml.etree.ElementTree as ET

from chuncker import Chunker
from chunkers.htmlChunker import extractText


class epubChunker(Chunker):
    def __init__(self, chunkSize = 800, chunkOverlapPercentage = 10):
        self.chunkSize = chunkSize
        self.chunkOverlapPercentage = chunkOverlapPercentage

    def chunk(self, documentPath, pagesRange):
        ns = {"c": "urn:oasis:names:tc:opendocument:xmlns:container",
              "opf": "http://www.idpf.org/2007/opf",
              "dc": "http://purl.org/dc/elements/1.1/"}
        with zipfile.ZipFile(documentPath) as book:
            container = ET.fromstring(book.read("META-INF/container.xml"))
            opfPath = container.find(".//c:rootfile", ns).get("full-path")
            opf = ET.fromstring(book.read(opfPath))
            opfDir = posixpath.dirname(opfPath)

            manifest = {item.get("id"): item.get("href") for item in opf.findall(".//opf:manifest/opf:item", ns)}
            spine = [manifest[ref.get("idref")] for ref in opf.findall(".//opf:spine/opf:itemref", ns)]

            startPage, endPage = pagesRange
            pages = []
            for href in spine[startPage - 1:endPage]:
                html = book.read(posixpath.join(opfDir, href)).decode("utf-8")
                lines = [line.strip() for line in extractText(html).text().splitlines() if line.strip()]
                pages.append("\n".join(lines))

        titleElement = opf.find(".//dc:title", ns)
        title = (titleElement is not None and (titleElement.text or "").strip()) or os.path.basename(documentPath)
        return self.splitPages(pages, startPage, documentPath, title)
