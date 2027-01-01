## myRag 
 - simple rag app that uses chroma DB as vector database
 - few file formats here were chunked and stored in vector db
 - using hybrid search of vector search and BM25 keyword search, the top 10 chunks are retreived from each search then combined via RRF
 - then reranking applied for a more accurate retreival (and since its a hot word in RAG LOL)
 - finally a log is there to log questions and chunks for future enhancements
 - small test suite added to rate the current accuracy too

## Benchmark

![Retrieval quality before and after on 51 test questions: hit rate@5 0.90 to 1.00, recall@5 0.87 to 0.97, MRR@5 0.73 to 0.90, nDCG@5 0.67 to 0.86](docs/retrieval-benchmark.png)

AI token cost per question:
 - before: $0 (no AI calls per question)
 - after: about $0.007 (about 170 input + 320 output tokens, measured on one question)

> [!IMPORTANT]
> ### The code used to reach these benchmark results and this cost is private.
> **If you want the code, DM me.**