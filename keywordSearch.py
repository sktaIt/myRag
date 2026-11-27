import math
import re
from collections import Counter

from chromaDbClient import chromaDbClient


def tokenize(text):
    return re.findall(r"\w+", text.lower())


class keywordSearch:
    def __init__(self, db = None, k1 = 1.5, b = 0.75):
        self.db = db or chromaDbClient()
        self.k1 = k1
        self.b = b
        self.indexedCount = None

    def buildIndex(self):
        self.chunks = self.db.get()
        self.termCounts = [Counter(tokenize(chunk["text"])) for chunk in self.chunks]
        self.lengths = [sum(counts.values()) for counts in self.termCounts]
        self.averageLength = sum(self.lengths) / len(self.lengths) if self.lengths else 0

        documentFrequency = Counter(term for counts in self.termCounts for term in counts)
        total = len(self.chunks)
        self.idf = {term: math.log(1 + (total - df + 0.5) / (df + 0.5)) for term, df in documentFrequency.items()}
        self.indexedCount = total

    def search(self, question, count = 10):
        if self.indexedCount != self.db.count():
            self.buildIndex()

        terms = [term for term in tokenize(question) if term in self.idf]
        scores = []
        for i, counts in enumerate(self.termCounts):
            score = 0.0
            for term in terms:
                frequency = counts[term]
                if frequency:
                    lengthNorm = 1 - self.b + self.b * self.lengths[i] / self.averageLength
                    score += self.idf[term] * frequency * (self.k1 + 1) / (frequency + self.k1 * lengthNorm)
            if score > 0:
                scores.append((score, i))

        scores.sort(reverse=True)
        return [{**self.chunks[i], "bm25": score} for score, i in scores[:count]]
