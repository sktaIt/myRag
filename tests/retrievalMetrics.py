def isCorrect(chunk, expected):
    return chunk["metadata"]["source"] == expected["source"] and expected["contains"] in chunk["text"]


def firstCorrectRank(chunks, expectedList, k):
    for rank, chunk in enumerate(chunks[:k], 1):
        if any(isCorrect(chunk, expected) for expected in expectedList):
            return rank
    return None


def hitAtK(chunks, expectedList, k):
    return 1.0 if firstCorrectRank(chunks, expectedList, k) else 0.0


def reciprocalRank(chunks, expectedList, k):
    rank = firstCorrectRank(chunks, expectedList, k)
    return 1 / rank if rank else 0.0


def recallAtK(chunks, expectedList, k):
    found = sum(1 for expected in expectedList if any(isCorrect(chunk, expected) for chunk in chunks[:k]))
    return found / len(expectedList)
