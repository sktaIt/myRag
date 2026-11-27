import json
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer

from chromaDbClient import chromaDbClient
from retriever import retriever

PORT = 8000

PAGE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>myRag Search</title>
<style>
  :root { --bg: #f6f7f9; --card: #fff; --text: #1d2128; --muted: #687080; --line: #e1e4ea; --accent: #2f6fde; }
  @media (prefers-color-scheme: dark) {
    :root { --bg: #14161a; --card: #1d2026; --text: #e6e8ec; --muted: #9aa1ad; --line: #2c3038; --accent: #6b9cff; }
  }
  * { box-sizing: border-box; }
  body { margin: 0; background: var(--bg); color: var(--text); font: 15px/1.5 system-ui, sans-serif; }
  main { max-width: 1400px; margin: 0 auto; padding: 32px 16px; }
  #results { display: flex; gap: 16px; align-items: flex-start; }
  #results:empty { display: none; }
  details { flex: 1; min-width: 0; }
  details:not([open]) { flex: 0 0 auto; }
  summary { cursor: pointer; font-weight: 600; padding: 8px 0 12px; user-select: none; }
  summary .count { color: var(--muted); font-weight: 400; font-size: 13px; margin-left: 6px; }
  @media (max-width: 800px) { #results { flex-direction: column; } details, details:not([open]) { width: 100%; } }
  h1 { font-size: 20px; margin: 0 0 4px; }
  .sub { color: var(--muted); margin: 0 0 20px; font-size: 13px; }
  form { display: flex; gap: 8px; flex-wrap: wrap; }
  input[type=text] { flex: 1; min-width: 200px; padding: 10px 12px; border: 1px solid var(--line); border-radius: 8px; background: var(--card); color: var(--text); font: inherit; }
  input[type=number] { width: 72px; padding: 10px; border: 1px solid var(--line); border-radius: 8px; background: var(--card); color: var(--text); font: inherit; }
  button { padding: 10px 18px; border: 0; border-radius: 8px; background: var(--accent); color: #fff; font: inherit; cursor: pointer; }
  button:disabled { opacity: .6; }
  #status { color: var(--muted); font-size: 13px; margin: 16px 0 8px; }
  .chunk { background: var(--card); border: 1px solid var(--line); border-radius: 10px; padding: 14px 16px; margin-bottom: 12px; }
  .meta { display: flex; gap: 12px; flex-wrap: wrap; font-size: 12px; color: var(--muted); margin-bottom: 8px; }
  .score { color: var(--accent); font-weight: 600; }
  .text { white-space: pre-wrap; overflow-wrap: anywhere; font-size: 14px; }
</style>
</head>
<body>
<main>
  <h1>myRag search</h1>
  <p class="sub">CHUNK_COUNT chunks indexed. Top N from vector search plus top N from BM25 keyword search, merged and ranked by reciprocal rank fusion, shown before and after cross-encoder reranking.</p>
  <form id="form">
    <input type="text" id="question" placeholder="Ask a question" autofocus required>
    <input type="number" id="count" value="10" min="1" max="50" title="Chunks per method">
    <button id="button">Search</button>
  </form>
  <div id="status"></div>
  <div id="results"></div>
</main>
<script>
  const form = document.getElementById("form");
  const button = document.getElementById("button");
  const status = document.getElementById("status");
  const results = document.getElementById("results");

  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    button.disabled = true;
    status.textContent = "Searching...";
    results.innerHTML = "";
    try {
      const response = await fetch("/search", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          question: document.getElementById("question").value,
          count: Number(document.getElementById("count").value),
        }),
      });
      const data = await response.json();
      if (!response.ok) throw new Error(data.error);
      status.textContent = "";
      results.append(
        section("Before reranking", data.beforeRerank),
        section("Reranked", data.reranked),
      );
    } catch (error) {
      status.textContent = "Error: " + error.message;
    } finally {
      button.disabled = false;
    }
  });

  function section(title, chunks) {
    const details = document.createElement("details");
    details.open = true;
    const summary = document.createElement("summary");
    summary.textContent = title;
    const count = document.createElement("span");
    count.className = "count";
    count.textContent = chunks.length + " chunks";
    summary.appendChild(count);
    details.appendChild(summary);
    chunks.forEach((chunk, position) => {
        const card = document.createElement("div");
        card.className = "chunk";
        const meta = document.createElement("div");
        meta.className = "meta";
        const fields = [
          "#" + (position + 1) + " " + chunk.foundBy.join(" + "),
          chunk.distance !== undefined ? "similarity " + (1 - chunk.distance).toFixed(3) : null,
          chunk.bm25 !== undefined ? "bm25 " + chunk.bm25.toFixed(2) : null,
          "rerank " + chunk.rerankScore.toFixed(3),
          chunk.metadata.title,
          chunk.metadata.source,
          "page " + chunk.metadata.page,
        ];
        fields.filter((value) => value !== null).forEach((value, i) => {
          const span = document.createElement("span");
          if (i === 0) span.className = "score";
          span.textContent = value;
          meta.appendChild(span);
        });
        const text = document.createElement("div");
        text.className = "text";
        text.textContent = chunk.text;
        card.append(meta, text);
        details.appendChild(card);
    });
    return details;
  }
</script>
</body>
</html>
"""


class handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send(200, "text/html", PAGE.replace("CHUNK_COUNT", str(rag.db.count())).encode())

    def do_POST(self):
        if self.path != "/search":
            return self.send(404, "application/json", b'{"error": "not found"}')
        try:
            body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            results = rag.retrieve(body["question"], max(1, min(int(body.get("count", 10)), 50)))
            self.send(200, "application/json", json.dumps(results).encode())
        except Exception as error:
            self.send(500, "application/json", json.dumps({"error": str(error)}).encode())

    def send(self, status, contentType, body):
        self.send_response(status)
        self.send_header("Content-Type", contentType)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    rag = retriever(db=chromaDbClient(path=sys.argv[1] if len(sys.argv) > 1 else "chroma"))
    print(f"open http://localhost:{PORT}")
    HTTPServer(("127.0.0.1", PORT), handler).serve_forever()
