#!/usr/bin/env python3
"""spec_sync: keep repo specs in step with where they really live
(Notion, Confluence, Jira, Google Docs, GitHub, files).

The upstream document is the source of truth. The repo holds:
  docs/specs/sources.json              which spec comes from where, at which version
  docs/specs/_upstream/<name>.raw.md   raw snapshot of the upstream text (what we last read)
  docs/specs/<spec>.md                 normalised spec with IDs (what agents work from)

Commands
  add SPEC --adapter A --ref REF [--url URL]   register a spec and its source
  check [--json]                               cheap version check of every source (no LLM tokens)
  diff SPEC                                    unified diff between the last raw snapshot and the new one
  record SPEC --version V                      after normalising: promote the new raw snapshot, mark in-sync
  status                                       print the table

Adapters and how `check` reads the version (metadata only, never the body):
  file        sha256 of a local file (ref = path)
  github      `gh api` blob sha of a file (ref = owner/repo:path[@branch])
  url         HTTP HEAD ETag / Last-Modified (ref = URL)
  notion      REST GET /v1/pages/{id} → last_edited_time              env NOTION_TOKEN
  confluence  REST GET /wiki/api/v2/pages/{id} → version.number
              env CONFLUENCE_BASE_URL, CONFLUENCE_EMAIL, CONFLUENCE_TOKEN
  jira        REST GET /rest/api/3/issue/{key}?fields=updated          env JIRA_BASE_URL, JIRA_EMAIL, JIRA_TOKEN
  gdoc        Drive v3 files/{id}?fields=modifiedTime,version          env GOOGLE_ACCESS_TOKEN
  manual      no remote; a human confirms
When the credentials are missing (or the network is blocked) the state becomes `agent-check`: the spec-syncer agent
reads the version through the connected MCP server instead. Tokens are read from the environment and never printed.

States: in-sync · changed (upstream moved) · local-edited (someone edited the repo copy instead of upstream)
        · agent-check (couldn't check here) · new (never synced)
Exit code 1 when any spec is changed or local-edited, so CI and spec_lint can block on stale specs.
"""

import argparse
import base64
import datetime as dt
import difflib
import hashlib
import json
import os
import re
import subprocess
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path("docs/specs")
MANIFEST = ROOT / "sources.json"
UPSTREAM = ROOT / "_upstream"


def now():
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat()


def sha(data: bytes) -> str:
    return "sha256:" + hashlib.sha256(data).hexdigest()[:16]


def load():
    if MANIFEST.exists():
        return json.loads(MANIFEST.read_text(encoding="utf-8"))
    return {"docs": []}


def save(m):
    MANIFEST.write_text(json.dumps(m, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def raw_name(spec):
    return Path(spec).as_posix().replace("docs/specs/", "").replace("/", "__").removesuffix(".md")


def http_json(url, headers, method="GET"):
    req = urllib.request.Request(url, headers=headers, method=method)
    with urllib.request.urlopen(req, timeout=15) as r:
        return r, (json.loads(r.read() or b"{}") if method == "GET" else {})


def basic(user, token):
    return "Basic " + base64.b64encode(f"{user}:{token}".encode()).decode()


class NeedAgent(Exception):
    pass


def need_env(*names):
    missing = [n for n in names if not os.environ.get(n)]
    if missing:
        raise NeedAgent(f"{', '.join(missing)} not set")
    return [os.environ[n] for n in names]


def v_file(ref):
    return sha(Path(ref).read_bytes())


def v_github(ref):
    repo, _, path = ref.partition(":")
    path, _, branch = path.partition("@")
    q = f"repos/{repo}/contents/{path}" + (f"?ref={branch}" if branch else "")
    r = subprocess.run(["gh", "api", q, "--jq", ".sha"], capture_output=True, text=True, timeout=30)
    if r.returncode:
        raise NeedAgent("gh api failed")
    return r.stdout.strip()


def v_url(ref):
    resp, _ = http_json(ref, {}, method="HEAD")
    v = resp.headers.get("ETag") or resp.headers.get("Last-Modified")
    if not v:
        raise NeedAgent("no ETag/Last-Modified")
    return v


def v_notion(ref):
    (token,) = need_env("NOTION_TOKEN")
    ids = re.findall(r"[0-9a-f]{32}", ref.replace("-", "").lower())
    if not ids:
        raise NeedAgent("no Notion page id in ref")
    _, d = http_json(
        f"https://api.notion.com/v1/pages/{ids[-1]}",
        {"Authorization": f"Bearer {token}", "Notion-Version": "2022-06-28"},
    )
    return d["last_edited_time"]


def v_confluence(ref):
    base, token = need_env("CONFLUENCE_BASE_URL", "CONFLUENCE_TOKEN")
    _, d = http_json(
        f"{base.rstrip('/')}/wiki/api/v2/pages/{ref}",
        {"Authorization": basic(os.environ.get("CONFLUENCE_EMAIL", ""), token), "Accept": "application/json"},
    )
    return f"v{d['version']['number']}"


def v_jira(ref):
    base, token = need_env("JIRA_BASE_URL", "JIRA_TOKEN")
    _, d = http_json(
        f"{base.rstrip('/')}/rest/api/3/issue/{ref}?fields=updated",
        {"Authorization": basic(os.environ.get("JIRA_EMAIL", ""), token), "Accept": "application/json"},
    )
    return d["fields"]["updated"]


def v_gdoc(ref):
    (token,) = need_env("GOOGLE_ACCESS_TOKEN")
    _, d = http_json(
        f"https://www.googleapis.com/drive/v3/files/{ref}?fields=modifiedTime,version",
        {"Authorization": f"Bearer {token}"},
    )
    return f"{d.get('version')}@{d.get('modifiedTime')}"


def v_manual(ref):
    raise NeedAgent("manual source: ask the human")


ADAPTERS = {
    "file": v_file,
    "github": v_github,
    "url": v_url,
    "notion": v_notion,
    "confluence": v_confluence,
    "jira": v_jira,
    "gdoc": v_gdoc,
    "manual": v_manual,
}


def version(adapter, ref):
    """Upstream version from metadata only. Raises NeedAgent when this machine can't check it."""
    if adapter not in ADAPTERS:
        raise SystemExit(f"unknown adapter {adapter} (known: {', '.join(ADAPTERS)})")
    try:
        return ADAPTERS[adapter](ref)
    except NeedAgent:
        raise
    except Exception as e:  # network blocked, 401, 404...
        raise NeedAgent(f"{type(e).__name__}: {str(e)[:80]}") from e


def classify(d, remote, local):
    if not d.get("remote_version"):
        return "new"
    # first: pulling upstream over an unsettled repo edit would lose it without anyone being asked
    if local and d.get("spec_hash") and local != d["spec_hash"]:
        return "local-edited"
    if remote != d["remote_version"]:
        return "changed"
    return "in-sync"


def check_one(d):
    spec = Path(d["spec"])
    local = sha(spec.read_bytes()) if spec.exists() else None
    try:
        d["checked_version"] = version(d["adapter"], d["ref"])
        d["state"] = classify(d, d["checked_version"], local)
        d.pop("note", None)
        if d["state"] == "local-edited" and d["checked_version"] != d["remote_version"]:
            d["note"] = "upstream also changed: settle the repo edit first"
    except NeedAgent as e:
        d["state"], d["note"] = "agent-check", str(e)
    d["checked_at"] = now()


def check(m, workers=8):
    """Check every source concurrently (network-bound); results keep registration order."""
    with ThreadPoolExecutor(max_workers=workers) as pool:
        list(pool.map(check_one, m["docs"]))
    save(m)
    return sum(d["state"] in ("changed", "local-edited", "new") for d in m["docs"])


def table(m):
    print(f"{'spec':48} {'adapter':10} {'state':13} remote_version → checked")
    for d in m["docs"]:
        print(
            f"{d['spec']:48} {d['adapter']:10} {d.get('state', '?'):13} "
            f"{d.get('remote_version', '-')} → {d.get('checked_version', '-')}"
            + (f"  ({d['note']})" if d.get("note") else "")
        )


def cmd_add(m, args):
    m["docs"] = [d for d in m["docs"] if d["spec"] != args.spec]
    m["docs"].append(
        {
            "spec": args.spec,
            "adapter": args.adapter,
            "ref": args.ref,
            "url": args.url or args.ref,
            "remote_version": None,
            "state": "new",
        }
    )
    save(m)
    print(f"registered {args.spec} ← {args.adapter}:{args.ref}")
    print(f"next: write the upstream text to {UPSTREAM}/{raw_name(args.spec)}.raw.new.md, normalise, then `record`.")
    return 0


def cmd_check(m, args):
    n = check(m)
    print(json.dumps(m, indent=2, ensure_ascii=False)) if args.json else table(m)
    return 1 if n else 0


def cmd_diff(m, args):
    name = raw_name(args.spec)
    old, new = UPSTREAM / f"{name}.raw.md", UPSTREAM / f"{name}.raw.new.md"
    if not new.exists():
        print(f"missing {new}: pull the upstream text there first")
        return 2
    a_ = old.read_text(encoding="utf-8").splitlines() if old.exists() else []
    out = list(
        difflib.unified_diff(a_, new.read_text(encoding="utf-8").splitlines(), str(old), str(new), lineterm="", n=2)
    )
    print("\n".join(out) if out else "no textual change (only metadata moved)")
    return 0


def cmd_record(m, args):
    d = next((x for x in m["docs"] if x["spec"] == args.spec), None)
    if not d:
        print(f"{args.spec} is not registered; use add")
        return 2
    name = raw_name(args.spec)
    new = UPSTREAM / f"{name}.raw.new.md"
    if new.exists():
        new.replace(UPSTREAM / f"{name}.raw.md")
    d.update(
        {
            "remote_version": args.version,
            "checked_version": args.version,
            "synced_at": now(),
            "spec_hash": sha(Path(args.spec).read_bytes()),
            "state": "in-sync",
        }
    )
    d.pop("note", None)
    save(m)
    print(f"{args.spec} in-sync at {args.version}")
    return 0


def cmd_status(m, args):
    table(m)
    return 0


def parse_args():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("add")
    a.add_argument("spec")
    a.add_argument("--adapter", required=True, choices=sorted(ADAPTERS))
    a.add_argument("--ref", required=True)
    a.add_argument("--url", default="")
    sub.add_parser("check").add_argument("--json", action="store_true")
    sub.add_parser("diff").add_argument("spec")
    r = sub.add_parser("record")
    r.add_argument("spec")
    r.add_argument("--version", required=True)
    sub.add_parser("status")
    return ap.parse_args()


def main():
    args = parse_args()
    UPSTREAM.mkdir(parents=True, exist_ok=True)
    handlers = {"add": cmd_add, "check": cmd_check, "diff": cmd_diff, "record": cmd_record, "status": cmd_status}
    return handlers[args.cmd](load(), args)


if __name__ == "__main__":
    sys.exit(main())
