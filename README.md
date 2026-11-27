## myRag 
 - simple rag app that uses chroma DB as vector database
 - few file formats here were chunked and stored in vector db
 - using hybrid search of vector search and BM25 keyword search, the top 10 chunks are retreived from each search then combined via RRF
 - then reranking applied for a more accurate retreival (and since its a hot word in RAG LOL)
 - finally a log is there to log questions and chunks for future enhancements
 - small test suite added to rate the current accuracy too