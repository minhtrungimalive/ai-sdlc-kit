#!/usr/bin/env python3
"""quality_gate: one PASS/FAIL for code quality, on the files changed in this branch only.

Usage (from the project root):
  python3 quality_gate.py [--base main] [--all] [--config .ai-sdlc/quality.json] [--json]

What it runs (only tools that are installed; missing ones are listed as "not verified", never as passed):
  JS/TS/Vue : prettier --check · eslint --max-warnings 0 · tsc/vue-tsc --noEmit · jscpd (duplication)
  Python    : ruff format --check · ruff check · mypy (if configured)
  Go        : gofmt -l · golangci-lint run
Built-in checks (no tools needed) on changed files:
  file length · debug leftovers (console.log / print( / debugger / pdb) · Python function length,
  cyclomatic complexity and nesting depth (exact, via ast)

Config (.ai-sdlc/quality.json, all optional):
  {"max_file_lines": 400, "max_function_lines": 50, "max_complexity": 10, "max_nesting": 4,
   "allow_debug_in": ["scripts/", "cli/"], "ignore": ["generated/", "migrations/"],
   "skip_tools": ["jscpd"]}
Exit 1 on FAIL.
"""

import argparse
import ast
import json
import re
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

DEFAULTS = {
    "max_file_lines": 400,
    "max_function_lines": 50,
    "max_complexity": 10,
    "max_nesting": 4,
    "allow_debug_in": ["scripts/", "bin/", "cli/", "tests/", "test/"],
    "ignore": ["node_modules/", "dist/", "build/", ".next/", "vendor/", "generated/", "migrations/", "docs/"],
    "skip_tools": [],
}
CODE_EXT = {".js", ".jsx", ".ts", ".tsx", ".vue", ".mjs", ".cjs", ".py", ".go", ".svelte"}
DEBUG_RE = {
    "js": re.compile(r"^\s*(console\.(log|debug)\(|debugger\s*;?$)"),
    "py": re.compile(r"^\s*(print\(|breakpoint\(\)|import pdb|pdb\.set_trace\(\))"),
    "go": re.compile(r"^\s*fmt\.Print(ln|f)?\("),
}


def sh(cmd, timeout=600):
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        return r.returncode, (r.stdout + r.stderr).strip()
    except FileNotFoundError:
        return 127, "not installed"
    except subprocess.TimeoutExpired:
        return 124, "timeout"


def changed_files(base, all_files):
    if all_files:
        _, tracked = sh(["git", "ls-files"])
        _, untracked = sh(["git", "ls-files", "--others", "--exclude-standard"])
        out = tracked + "\n" + untracked
    else:
        code, a = sh(["git", "diff", "--name-only", "--diff-filter=ACMR", f"{base}...HEAD"])
        if code != 0:  # a missing base would silently skip every committed change and PASS
            print(f"quality_gate: cannot diff against base '{base}': {a[-200:]}", file=sys.stderr)
            print("Pass the branch this work started from, e.g. --base master or --base develop.", file=sys.stderr)
            sys.exit(2)
        _, b = sh(["git", "diff", "--name-only", "--diff-filter=ACMR"])
        _, c = sh(["git", "ls-files", "--others", "--exclude-standard"])
        out = "\n".join([a, b, c])
    files = sorted({f for f in out.splitlines() if f and Path(f).is_file()})
    return files


def tool(name):
    local = Path("node_modules/.bin") / name
    return str(local) if local.exists() else shutil.which(name)


# ---------- built-in checks ----------


class PyMetrics(ast.NodeVisitor):
    BRANCHES = (
        ast.If,
        ast.For,
        ast.While,
        ast.AsyncFor,
        ast.With,
        ast.AsyncWith,
        ast.Try,
        ast.ExceptHandler,
        ast.IfExp,
        ast.comprehension,
        ast.Assert,
    )
    NESTERS = (ast.If, ast.For, ast.While, ast.AsyncFor, ast.With, ast.AsyncWith, ast.Try)

    def __init__(self):
        self.funcs = []

    def _measure(self, node):
        complexity, depth_max = 1, 0

        def walk(n, depth):
            nonlocal complexity, depth_max
            for child in ast.iter_child_nodes(n):
                if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda, ast.ClassDef)):
                    continue
                if isinstance(child, self.BRANCHES):
                    complexity += 1
                if isinstance(child, ast.BoolOp):
                    complexity += len(child.values) - 1
                if hasattr(ast, "match_case") and isinstance(child, ast.match_case):
                    complexity += 1
                d = depth + 1 if isinstance(child, self.NESTERS) else depth
                depth_max = max(depth_max, d)
                walk(child, d)

        walk(node, 0)
        length = (node.end_lineno or node.lineno) - node.lineno + 1
        self.funcs.append((node.name, node.lineno, length, complexity, depth_max))

    def visit_FunctionDef(self, node):
        self._measure(node)
        self.generic_visit(node)

    visit_AsyncFunctionDef = visit_FunctionDef


def is_test_file(f):
    return re.search(r"(^|/)(tests?|__tests__|spec)/|\.(test|spec)\.", f) is not None


def debug_allowed(f, text, cfg):
    is_cli = text.startswith("#!") or "__main__" in text or "package main" in text  # printing is the job of a CLI
    return is_cli or is_test_file(f) or any(f.startswith(a) for a in cfg["allow_debug_in"])


def debug_leftover(f, text, lines, cfg):
    if debug_allowed(f, text, cfg):
        return []
    lang = "py" if f.endswith(".py") else "go" if f.endswith(".go") else "js"
    hit = next(((n, line) for n, line in enumerate(lines, 1) if DEBUG_RE[lang].search(line)), None)
    return [f"{f}:{hit[0]}: debug leftover `{hit[1].strip()[:60]}`"] if hit else []


def python_function_problems(f, text, cfg):
    try:
        tree = ast.parse(text)
    except SyntaxError as e:
        return [f"{f}:{e.lineno}: syntax error"]
    m = PyMetrics()
    m.visit(tree)
    out = []
    for name, line, length, cx, depth in m.funcs:
        for value, limit, label in (
            (length, cfg["max_function_lines"], "lines"),
            (cx, cfg["max_complexity"], "complexity"),
            (depth, cfg["max_nesting"], "nesting"),
        ):
            if value > limit:
                out.append(
                    f"{f}:{line}: {name}() {label} {value} > {limit}"
                    if label != "lines"
                    else f"{f}:{line}: {name}() {value} lines > {limit}"
                )
    return out


def check_file(f, cfg):
    try:
        text = Path(f).read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return []
    lines = text.splitlines()
    out = (
        [f"{f}: {len(lines)} lines > {cfg['max_file_lines']} (split by responsibility)"]
        if len(lines) > cfg["max_file_lines"]
        else []
    )
    out += debug_leftover(f, text, lines, cfg)
    if f.endswith(".py"):
        out += python_function_problems(f, text, cfg)
    return out


def builtin_checks(files, cfg):
    return [p for f in files if Path(f).suffix in CODE_EXT for p in check_file(f, cfg)]


# ---------- external tools ----------


class Runner:
    """Collects tool jobs, then runs them concurrently; results keep the order jobs were added."""

    def __init__(self, cfg):
        self.skip = set(cfg["skip_tools"])
        self.jobs = []  # (name, exe, args, ok)

    def run(self, name, exe, args, ok=lambda code, out: code == 0):
        if name not in self.skip:
            self.jobs.append((name, exe, args, ok))

    @staticmethod
    def _execute(job):
        name, exe, args, ok = job
        if not exe:
            return (name, "not verified", "not installed")
        code, out = sh([exe] + args)
        passed = ok(code, out)
        return (name, "pass" if passed else "FAIL", "" if passed else "\n".join(out.splitlines()[-6:]))

    def results(self, workers=4):
        with ThreadPoolExecutor(max_workers=workers) as pool:
            return list(pool.map(self._execute, self.jobs))


JS_EXT = {".js", ".jsx", ".ts", ".tsx", ".vue", ".mjs", ".cjs", ".svelte"}


def js_tools(r, js):
    r.run("prettier", tool("prettier"), ["--check"] + js)
    r.run("eslint", tool("eslint"), ["--max-warnings", "0"] + js)
    if Path("tsconfig.json").exists():
        tsc = "vue-tsc" if any(f.endswith(".vue") for f in js) else "tsc"
        r.run(tsc, tool(tsc), ["--noEmit"])
    r.run("jscpd", tool("jscpd"), ["--silent", "--threshold", "3"] + js)


def py_tools(r, py):
    ruff = tool("ruff")
    r.run("ruff format", ruff, ["format", "--check"] + py)
    r.run("ruff check", ruff, ["check"] + py)
    pyproject = Path("pyproject.toml").read_text() if Path("pyproject.toml").exists() else ""
    if Path("mypy.ini").exists() or "[tool.mypy]" in pyproject:
        r.run("mypy", tool("mypy"), py)


def go_tools(r, go):
    r.run("gofmt", tool("gofmt"), ["-l"] + go, ok=lambda code, out: code == 0 and not out)
    r.run("golangci-lint", tool("golangci-lint"), ["run", "./..."])


def external_checks(files, cfg):
    r = Runner(cfg)
    js = [f for f in files if Path(f).suffix in JS_EXT]
    py = [f for f in files if f.endswith(".py")]
    go = [f for f in files if f.endswith(".go")]
    if js and Path("package.json").exists():
        js_tools(r, js)
    if py:
        py_tools(r, py)
    if go:
        go_tools(r, go)
    return r.results()


def load_config(path):
    cfg = dict(DEFAULTS)
    if Path(path).exists():
        cfg.update(json.loads(Path(path).read_text(encoding="utf-8")))
    return cfg


def render(failed, code_files, base, problems, tools):
    print(f"quality_gate: {'FAIL' if failed else 'PASS'} · {len(code_files)} changed code file(s) · base {base}")
    icon = {"pass": "✅", "FAIL": "❌"}
    for n, s, d in tools:
        print(f"  {icon.get(s, '⚪')} {n}: {s}")
        if d and s == "FAIL":
            print("      " + d.replace("\n", "\n      "))
    if problems:
        print(f"  ❌ built-in: {len(problems)} problem(s)")
        print("\n".join(f"     - {p}" for p in problems[:25]))
        if len(problems) > 25:
            print(f"     … {len(problems) - 25} more")
    else:
        print("  ✅ built-in: file length, debug leftovers, function size/complexity/nesting")
    nv = [n for n, s, _ in tools if s == "not verified"]
    if nv:
        print(f"  not verified (install to enable): {', '.join(nv)}")


def render_json(failed, code_files, base, problems, tools):
    print(
        json.dumps(
            {
                "result": "FAIL" if failed else "PASS",
                "files": len(code_files),
                "base": base,
                "problems": problems,
                "tools": [{"name": n, "status": s, "detail": d} for n, s, d in tools],
            },
            indent=1,
            ensure_ascii=False,
        )
    )


def parse_args():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default="main")
    ap.add_argument("--all", action="store_true", help="check every tracked file, not only changed ones")
    ap.add_argument("--config", default=".ai-sdlc/quality.json")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--no-tools", action="store_true", help="built-in checks only")
    return ap.parse_args()


def main():
    a = parse_args()
    cfg = load_config(a.config)
    files = [f for f in changed_files(a.base, a.all) if not any(f.startswith(i) for i in cfg["ignore"])]
    code_files = [f for f in files if Path(f).suffix in CODE_EXT]
    problems = builtin_checks(code_files, cfg)
    tools = [] if a.no_tools else external_checks(code_files, cfg)
    failed = bool(problems) or any(s == "FAIL" for _, s, _ in tools)
    (render_json if a.json else render)(failed, code_files, a.base, problems, tools)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
