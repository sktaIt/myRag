from ranx import Qrels, Run, evaluate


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


def precisionAtK(chunks, expectedList, k):
    correct = sum(1 for chunk in chunks[:k] if any(isCorrect(chunk, expected) for expected in expectedList))
    return correct / k


def ndcgAtK(rankedLists, expectedLists, k):
    qrels, run = {}, {}
    for question, (chunks, expectedList) in enumerate(zip(rankedLists, expectedLists)):
        questionId = f"q{question}"
        qrels[questionId] = {f"{questionId}e{index}": 1 for index in range(len(expectedList))}
        scores, matched = {}, set()
        for rank, chunk in enumerate(chunks[:k], 1):
            docId = chunk["id"]
            for index, expected in enumerate(expectedList):
                if index not in matched and isCorrect(chunk, expected):
                    matched.add(index)
                    docId = f"{questionId}e{index}"
                    break
            scores[docId] = 1 / rank
        run[questionId] = scores
    return float(evaluate(Qrels(qrels), Run(run), f"ndcg@{k}"))
