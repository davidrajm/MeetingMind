#!/usr/bin/env python3
"""End-to-end smoke test against a running MeetingMind backend.

Usage: python scripts/smoke_test.py [base_url]   (default http://localhost:8000)

Flow: health → create folder → upload fixtures → wait for Indexed →
query (PRD sustainability question) → assert multi-doc citations →
generate report → assert five sections → cleanup folder. Exits non-zero
on any failure.
"""
import json
import sys
import time
import urllib.request
from pathlib import Path

BASE = (sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8000").rstrip("/")
ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "tests/fixtures"
FOLDER_NAME = "Smoke Test Folder"

GREEN, RED, RESET = "\033[92m", "\033[91m", "\033[0m"
_failures = []


def step(name, ok, detail=""):
    mark = f"{GREEN}✓{RESET}" if ok else f"{RED}✗{RESET}"
    print(f"  {mark} {name}{(' — ' + detail) if detail else ''}")
    if not ok:
        _failures.append(name)


def req(method, path, body=None, headers=None):
    data = json.dumps(body).encode() if body is not None else None
    r = urllib.request.Request(BASE + path, data=data, method=method,
                               headers={"content-type": "application/json",
                                        **(headers or {})})
    with urllib.request.urlopen(r, timeout=300) as resp:
        raw = resp.read()
        return resp.status, json.loads(raw) if raw else None


def upload(slug, file_path):
    boundary = "----smoketest"
    raw = file_path.read_bytes()
    body = (f"--{boundary}\r\nContent-Disposition: form-data; name=\"files\"; "
            f"filename=\"{file_path.name}\"\r\nContent-Type: application/octet-stream"
            f"\r\n\r\n").encode() + raw + f"\r\n--{boundary}--\r\n".encode()
    r = urllib.request.Request(
        f"{BASE}/api/folders/{slug}/upload", data=body, method="POST",
        headers={"content-type": f"multipart/form-data; boundary={boundary}"})
    with urllib.request.urlopen(r, timeout=120) as resp:
        return json.loads(resp.read())


def main():
    print(f"Smoke test against {BASE}\n")

    if not FIXTURES.exists() or not list(FIXTURES.glob("*.docx")):
        print("generating fixtures…")
        import subprocess
        subprocess.run([sys.executable, str(ROOT / "scripts/make_fixtures.py")],
                       check=True)

    status, health = req("GET", "/api/health")
    step("health", status == 200 and health["status"] == "ok",
         f"v{health['version']}, {health['index']['chunks']} chunks")

    # clean leftover from a previous failed run
    _, folders = req("GET", "/api/folders")
    for f in folders:
        if f["name"] == FOLDER_NAME:
            req("DELETE", f"/api/folders/{f['slug']}")

    _, folder = req("POST", "/api/folders",
                    {"name": FOLDER_NAME, "description": "smoke"})
    slug = folder["slug"]
    step("create folder", bool(slug), slug)

    accepted = 0
    for fx in sorted(FIXTURES.iterdir()):
        if fx.suffix in (".docx", ".pdf", ".pptx"):
            res = upload(slug, fx)
            accepted += sum(1 for r in res["results"]
                            if r["status"] in ("accepted", "skipped"))
    step("upload fixtures", accepted >= 4, f"{accepted} accepted")

    deadline = time.time() + 300
    docs = []
    while time.time() < deadline:
        _, st = req("GET", f"/api/folders/{slug}/status")
        docs = st["documents"]
        if docs and all(d["status"] in ("Indexed", "Error") for d in docs):
            break
        time.sleep(3)
    indexed = [d for d in docs if d["status"] == "Indexed"]
    step("indexing", len(indexed) >= 4,
         f"{len(indexed)}/{len(docs)} indexed, themes: {st['knowledge_check']['themes']}")

    # warm-up: loads embedding + cross-encoder models so the timed query
    # reflects steady-state latency (PRD target is for a warm system)
    req("POST", "/api/query", {"question": "warm up", "folder_slugs": [slug]})

    t0 = time.time()
    status, q = req("POST", "/api/query",
                    {"question": "What has been discussed regarding sustainability goals?",
                     "folder_slugs": [slug]})
    latency = time.time() - t0
    cited_docs = {s["source_file"] for s in q["sources"]}
    step("query answers", status == 200 and len(q["sources"]) > 0,
         f"{len(q['sources'])} sources, {latency:.1f}s")
    step("multi-document citations", len(cited_docs) >= 2, str(cited_docs))
    step("citations carry provenance",
         all(s["meeting_date"] and (s["agenda_item"] or s["page_number"]
             or s["slide_number"]) for s in q["sources"][:3]))
    step("latency < 8s (warm)", latency < 8, f"{latency:.1f}s")

    status, rep = req("POST", "/api/report",
                      {"topic": "sustainability goals",
                       "folder_slugs": [slug]})
    sections = ["Executive Summary", "Detailed Findings",
                "Timeline of Discussions", "Recurring Points",
                "Gaps & Unanswered Items"]
    step("report sections", all(s in rep["report_md"] for s in sections),
         rep["report_id"])

    status, _ = req("DELETE", f"/api/folders/{slug}")
    _, after = req("GET", "/api/folders")
    step("cascade cleanup", all(f["slug"] != slug for f in after))

    print()
    if _failures:
        print(f"{RED}FAILED:{RESET} {', '.join(_failures)}")
        sys.exit(1)
    print(f"{GREEN}All smoke checks passed.{RESET}")


if __name__ == "__main__":
    main()
