import json
import os
import subprocess
import sys
import tempfile
import time
import xml.etree.ElementTree as ElementTree
from http.server import BaseHTTPRequestHandler, HTTPServer

from chromaDbClient import chromaDbClient
from retriever import retriever

PORT = 8000
ROOT = os.path.dirname(os.path.abspath(__file__))
METRICS_PATH = os.path.join(ROOT, "logs", "metrics.json")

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
  nav { display: flex; gap: 4px; border-bottom: 1px solid var(--line); margin-bottom: 20px; }
  nav button { background: none; color: var(--muted); border-radius: 0; border-bottom: 2px solid transparent; padding: 8px 14px; }
  nav button.active { color: var(--text); border-bottom-color: var(--accent); font-weight: 600; }
  [hidden] { display: none !important; }
  .tableWrap { overflow-x: auto; margin: 16px 0 24px; }
  table { border-collapse: collapse; background: var(--card); border: 1px solid var(--line); border-radius: 10px; min-width: 100%; }
  th, td { padding: 8px 14px; text-align: right; border-bottom: 1px solid var(--line); font-variant-numeric: tabular-nums; white-space: nowrap; }
  th:first-child, td:first-child { text-align: left; }
  th { color: var(--muted); font-weight: 600; font-size: 13px; }
  tr:last-child td { border-bottom: 0; }
  h2 { font-size: 16px; margin: 0; }
  .test { background: var(--card); border: 1px solid var(--line); border-radius: 10px; padding: 10px 14px; margin-bottom: 8px; font-size: 14px; }
  .test .badge { font-weight: 600; margin-right: 8px; }
  .passed .badge { color: #1f9d55; }
  .failed .badge { color: #d64545; }
  .test pre { margin: 8px 0 0; white-space: pre-wrap; overflow-wrap: anywhere; font-size: 12px; color: var(--muted); }
</style>
</head>
<body>
<main>
  <h1>myRag search</h1>
  <p class="sub">CHUNK_COUNT chunks indexed.</p>
  <nav>
    <button class="active" data-tab="searchTab">Search</button>
    <button data-tab="testsTab">Test suite</button>
  </nav>
  <section id="searchTab">
  <p class="sub">Top N from vector search plus top N from BM25 keyword search, merged and ranked by reciprocal rank fusion, shown before and after cross-encoder reranking.</p>
  <form id="form">
    <input type="text" id="question" placeholder="Ask a question" autofocus required>
    <input type="number" id="count" value="10" min="1" max="50" title="Chunks per method">
    <button id="button">Search</button>
  </form>
  <div id="status"></div>
  <div id="results"></div>
  </section>
  <section id="testsTab" hidden>
    <p class="sub">Runs the pytest suite against the golden question set and shows the retrieval metrics for each stage.</p>
    <button id="runTests">Run test suite</button>
    <div id="testStatus" class="sub" style="margin-top:16px"></div>
    <div id="metrics"></div>
    <div id="testList"></div>
  </section>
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

  document.querySelectorAll("nav button").forEach((tab) => {
    tab.addEventListener("click", () => {
      document.querySelectorAll("nav button").forEach((other) => {
        other.classList.toggle("active", other === tab);
        document.getElementById(other.dataset.tab).hidden = other !== tab;
      });
    });
  });

  const runTests = document.getElementById("runTests");
  const testStatus = document.getElementById("testStatus");
  const metrics = document.getElementById("metrics");
  const testList = document.getElementById("testList");

  runTests.addEventListener("click", async () => {
    runTests.disabled = true;
    testStatus.textContent = "Running the test suite, this takes about a minute...";
    metrics.innerHTML = "";
    testList.innerHTML = "";
    try {
      const response = await fetch("/tests", { method: "POST" });
      const data = await response.json();
      if (!response.ok) throw new Error(data.error);
      const counts = {};
      data.tests.forEach((test) => { counts[test.status] = (counts[test.status] || 0) + 1; });
      testStatus.textContent = Object.entries(counts).map(([status, total]) => total + " " + status).join(", ") + " in " + data.seconds.toFixed(1) + "s";
      if (data.metrics) metrics.append(metricsTable(data.metrics));
      data.tests.forEach((test) => testList.append(testRow(test)));
    } catch (error) {
      testStatus.textContent = "Error: " + error.message;
    } finally {
      runTests.disabled = false;
    }
  });

  function metricsTable(report) {
    const wrap = document.createElement("div");
    const heading = document.createElement("h2");
    heading.textContent = "Metrics over " + report.questions + " questions";
    const tableWrap = document.createElement("div");
    tableWrap.className = "tableWrap";
    const table = document.createElement("table");
    const names = Object.keys(Object.values(report.stages)[0]);
    const head = table.insertRow();
    ["stage", ...names].forEach((name) => {
      const th = document.createElement("th");
      th.textContent = name;
      head.appendChild(th);
    });
    Object.entries(report.stages).forEach(([stage, values]) => {
      const row = table.insertRow();
      row.insertCell().textContent = stage;
      names.forEach((name) => { row.insertCell().textContent = values[name].toFixed(2); });
    });
    tableWrap.appendChild(table);
    wrap.append(heading, tableWrap);
    return wrap;
  }

  function testRow(test) {
    const row = document.createElement("div");
    row.className = "test " + test.status;
    const badge = document.createElement("span");
    badge.className = "badge";
    badge.textContent = test.status.toUpperCase();
    const name = document.createElement("span");
    name.textContent = test.name;
    row.append(badge, name);
    if (test.message) {
      const message = document.createElement("pre");
      message.textContent = test.message;
      row.appendChild(message);
    }
    return row;
  }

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
        if self.path == "/tests":
            return self.runTests()
        if self.path != "/search":
            return self.send(404, "application/json", b'{"error": "not found"}')
        try:
            body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            results = rag.retrieve(body["question"], max(1, min(int(body.get("count", 10)), 50)))
            self.send(200, "application/json", json.dumps(results).encode())
        except Exception as error:
            self.send(500, "application/json", json.dumps({"error": str(error)}).encode())

    def runTests(self):
        try:
            if os.path.exists(METRICS_PATH):
                os.remove(METRICS_PATH)
            with tempfile.TemporaryDirectory() as folder:
                reportPath = os.path.join(folder, "report.xml")
                started = time.time()
                subprocess.run([sys.executable, "-m", "pytest", "tests", "-q", "-p", "no:warnings", f"--junitxml={reportPath}"], cwd=ROOT, capture_output=True)
                seconds = time.time() - started
                tests = []
                for case in ElementTree.parse(reportPath).iter("testcase"):
                    problem = case.find("failure")
                    if problem is None:
                        problem = case.find("error")
                    skipped = case.find("skipped")
                    status = "failed" if problem is not None else "skipped" if skipped is not None else "passed"
                    detail = problem if problem is not None else skipped
                    tests.append({"name": case.get("name"), "status": status, "message": detail.get("message") if detail is not None else None})
            metrics = json.load(open(METRICS_PATH, encoding="utf-8")) if os.path.exists(METRICS_PATH) else None
            self.send(200, "application/json", json.dumps({"tests": tests, "metrics": metrics, "seconds": seconds}).encode())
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
