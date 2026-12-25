import json

from conftest import SYNC, py

PRD = "docs/specs/PRD.md"


def state(cwd, spec=PRD):
    m = json.loads((cwd / "docs/specs/sources.json").read_text())
    return next(d for d in m["docs"] if d["spec"] == spec)["state"]


def test_in_sync_then_changed_then_diff_then_record(example):
    code, out = py(SYNC, example, "check")
    assert code == 0 and state(example) == "in-sync"
    up = example / "upstream/notion-prd-export.md"
    up.write_text(up.read_text().replace("VND 19,000", "VND 29,000"))
    code, out = py(SYNC, example, "check")
    assert code == 1 and state(example) == "changed"
    (example / "docs/specs/_upstream/PRD.raw.new.md").write_text(up.read_text())
    code, out = py(SYNC, example, "diff", PRD)
    assert "-**Pricing.** VND 19,000/month." in out and "+**Pricing.** VND 29,000/month." in out
    import hashlib

    v = "sha256:" + hashlib.sha256(up.read_bytes()).hexdigest()[:16]
    code, out = py(SYNC, example, "record", PRD, "--version", v)
    assert code == 0 and state(example) == "in-sync"


def test_local_edit_detected(example):
    p = example / PRD
    p.write_text(p.read_text() + "\n<!-- edited in repo -->\n")
    code, out = py(SYNC, example, "check")
    assert code == 1 and state(example) == "local-edited"


def test_notion_without_token_needs_agent(example, monkeypatch):
    monkeypatch.delenv("NOTION_TOKEN", raising=False)
    spec = "docs/specs/features/F01-speaking-practice/frd.md"
    py(
        SYNC,
        example,
        "add",
        spec,
        "--adapter",
        "notion",
        "--ref",
        "https://www.notion.so/x/F01-1a2b3c4d5e6f7a8b9c0d1e2f3a4b5c6d",
    )
    py(SYNC, example, "check")
    assert state(example, spec) == "agent-check"


def test_check_is_concurrent_and_ordered(example):
    """Five slow URL sources must be checked concurrently and reported in registration order."""
    import http.server
    import threading
    import time

    class Slow(http.server.BaseHTTPRequestHandler):
        def do_HEAD(self):  # noqa: N802
            time.sleep(0.4)
            self.send_response(200)
            self.send_header("ETag", f'"{self.path}"')
            self.end_headers()

        def log_message(self, *a):
            pass

    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Slow)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    port = srv.server_address[1]
    specs = [f"docs/specs/slow{i}.md" for i in range(5)]
    for i, s in enumerate(specs):
        (example / s).write_text("x")
        py(SYNC, example, "add", s, "--adapter", "url", "--ref", f"http://127.0.0.1:{port}/p{i}")
    start = time.time()
    code, out = py(SYNC, example, "check")
    elapsed = time.time() - start
    srv.shutdown()
    order = [line.split()[0] for line in out.splitlines() if line.startswith("docs/specs/slow")]
    assert order == specs
    assert elapsed < 1.5, f"took {elapsed:.2f}s; sequential would be ≥ 2s"


def test_local_edit_is_not_hidden_by_an_upstream_change(example):
    """Both moved: the human must settle the repo edit before the upstream text is pulled over it."""
    p = example / PRD
    p.write_text(p.read_text() + "\n<!-- edited in repo -->\n")
    up = example / "upstream/notion-prd-export.md"
    up.write_text(up.read_text() + "\nmore\n")
    code, out = py(SYNC, example, "check")
    assert code == 1 and state(example) == "local-edited"
    assert "upstream also changed" in out
