#!/usr/bin/env python3
"""spec_lint: deterministic checks that a spec set has no holes.

Layout (relative to --root, default docs/specs):
  PRD.md                          goals G1.., features F01..
  TRD.md                          system-level technical design (optional)
  features/F01-<slug>/frd.md      F01-FR1.., F01-AC1..
  features/F01-<slug>/test-cases.md  F01-TC1..
  features/F01-<slug>/trd.md      feature design, must mention every FR

A definition is a line starting with "- **ID**" or a table row "| ID |".
Usage:
  python3 spec_lint.py [--root docs/specs] [--tests DIR ...] [--strict-tests] [--matrix]
Exit code 1 when any error is found.
"""

import argparse
import contextlib
import json
import re
import sys
from pathlib import Path

PLACEHOLDER = re.compile(r"\bTBD\b|\bTODO\b|\?\?\?|\blorem\b", re.I)
# <fill me in>, but not <br> and not types inside code spans such as `Promise<void>`
ANGLE = re.compile(r"<(?!br\s*/?>)[a-z][a-z /_-]*>", re.I)
CODE_SPAN = re.compile(r"`[^`]*`")
DEF_RE = re.compile(r"^\s*(?:-\s*\*\*(?P<a>[A-Z0-9-]+)\*\*|\|\s*\**(?P<b>[A-Z0-9-]+)\**\s*\|)")
STATUS_RE = re.compile(r"^status:\s*(\w+)", re.I | re.M)

errors, warnings = [], []
STRICT_FEATURES = False  # set by --strict-features


def err(path, msg):
    errors.append(f"ERROR  {path}: {msg}")


def warn(path, msg):
    warnings.append(f"WARN   {path}: {msg}")


def read(p):
    return p.read_text(encoding="utf-8") if p.exists() else None


FEATURE = r"(?:[A-Z]{2,6}-)?F\d{2,4}"  # F01, F0123, PAY-F01 (optional module prefix)


def definitions(text, pattern):
    """Return {id: text} for items that define an ID matching pattern.
    The text includes indented continuation lines, so an AC may span several lines."""
    out = {}
    lines = text.splitlines()
    for n, line in enumerate(lines):
        m = DEF_RE.match(line)
        if m:
            i = m.group("a") or m.group("b")
            if re.fullmatch(pattern, i) and i not in out:
                body = [line]
                k = n + 1
                while (
                    k < len(lines)
                    and lines[k].startswith(("  ", "\t"))
                    and lines[k].strip()
                    and not DEF_RE.match(lines[k])
                ):
                    body.append(lines[k].strip())
                    k += 1
                out[i] = " ".join(body)
    return out


def section(text, title):
    """Body of a '## <title>' section (case-insensitive), or ''."""
    m = re.search(rf"^##\s+{title}\s*$(.*?)(?=^##\s|\Z)", text, re.I | re.M | re.S)
    return m.group(1) if m else ""


def status(text):
    m = STATUS_RE.search(text)
    return m.group(1).lower() if m else "draft"


def has_placeholder(line):
    return bool(PLACEHOLDER.search(line) or ANGLE.search(CODE_SPAN.sub("", line)))


def check_common(path, text):
    st = status(text)
    oq = section(text, "Open questions")
    open_items = [q for q in oq.splitlines() if re.match(r"^\s*[-*]\s+\S", q) and not re.search(r"\bnone\b", q, re.I)]
    body = text.replace(oq, "") if oq else text
    for line in body.splitlines():
        if line.lstrip().startswith(">"):
            continue  # template guidance quotes are allowed
        if has_placeholder(line):
            err(path, f"placeholder left in text: {line.strip()[:80]}")
            break
    if st == "approved" and open_items:
        err(path, f"status approved but {len(open_items)} open question(s) remain")
    elif open_items:
        warn(path, f"{len(open_items)} open question(s); cannot be approved yet")
    return st


def mentions(text, ident):
    return re.search(rf"(?<![\w-]){re.escape(ident)}(?![\w-])", text) is not None


def ids_in(text, kind, fid):
    return re.findall(rf"(?<![\w-]){re.escape(fid)}-{kind}\d+(?![\w-])", text)


def check_prd(root):
    prd_p = root / "PRD.md"
    prd = read(prd_p)
    if prd is None:
        err(prd_p, "missing PRD.md")
        return {}, {}
    check_common(prd_p, prd)
    goals, feats = definitions(prd, r"G\d+"), definitions(prd, FEATURE)
    if not goals:
        err(prd_p, "no goals defined (- **G1** ...)")
    if not feats:
        err(prd_p, "no features defined (| F01 | ...)")
    if not section(prd, "Success metrics").strip():
        err(prd_p, "missing '## Success metrics'")
    return goals, feats


def check_sources(root):
    src = root / "sources.json"
    if not src.exists():
        return
    for d in json.loads(src.read_text(encoding="utf-8")).get("docs", []):
        st = d.get("state")
        if st in ("changed", "local-edited"):
            err(Path(d["spec"]), f"stale: upstream {d['adapter']} is '{st}' (run spec-sync before any gate)")
        elif st in ("agent-check", "new"):
            warn(Path(d["spec"]), f"sync state '{st}' (verify with spec-sync)")


def check_constitution(root):
    """Every CONSTITUTION item (C1..) must appear in the system TRD's Constitution check; ❌ needs an ADR."""
    const = read(root / "CONSTITUTION.md")
    const_ids = definitions(const, r"C\d+") if const else {}
    if not const_ids:
        return
    trd_p = root / "TRD.md"
    cc = section(read(trd_p) or "", "Constitution check")
    if not cc.strip():
        err(trd_p, "missing '## Constitution check' (one row per CONSTITUTION item: ✅ or ❌ + ADR)")
    for c in const_ids:
        row = next((line for line in cc.splitlines() if mentions(line, c)), "")
        if not row:
            err(trd_p, f"constitution item {c} not addressed in Constitution check")
        elif "❌" in row and not re.search(r"ADR-\d{4}", row):
            err(trd_p, f"constitution item {c} violated without an ADR justifying it")


def missing_change_targets(text, current):
    return [
        (kind, i)
        for kind in ("MODIFIED", "REMOVED")
        for i in re.findall(r"[A-Z0-9-]+-(?:FR|AC)\d+", section(text, kind))
        if not mentions(current, i)
    ]


def check_changes(root):
    """Change proposals (brownfield): MODIFIED/REMOVED ids must exist until the change is merged."""
    changes = root / "changes"
    if not changes.exists():
        return
    features = root / "features"
    current = "\n".join(q.read_text(encoding="utf-8") for q in features.rglob("*.md")) if features.exists() else ""
    for cp in sorted(changes.glob("CHG-*.md")):
        text = cp.read_text(encoding="utf-8")
        st = status(text)
        if st not in ("draft", "proposed", "approved", "merged", "rejected"):
            err(cp, f"unknown status '{st}' (draft|proposed|approved|merged|rejected)")
        if st != "merged":
            for kind, i in missing_change_targets(text, current):
                err(cp, f"{kind} {i} does not exist in the current specs")
        if st == "approved":
            warn(cp, "approved but not merged into the FRD yet (apply it, then set status: merged)")


def check_system_trd(root):
    trd = read(root / "TRD.md")
    if trd is None:
        warn(root / "TRD.md", "no system-level TRD")
    else:
        check_common(root / "TRD.md", trd)


def check_frs(frd_p, frs, goals):
    for fr, line in frs.items():
        gs = re.findall(r"\bG\d+\b", line)
        if not gs:
            err(frd_p, f"{fr} does not trace to a PRD goal (add 'goal: G1')")
        for g in (g for g in gs if g not in goals):
            err(frd_p, f"{fr} references unknown goal {g}")


def check_acs(frd_p, fid, frs, acs):
    """Returns {fr: [acs]}."""
    ac_by_fr = {fr: [] for fr in frs}
    for ac, line in acs.items():
        refs = ids_in(line, "FR", fid)
        if not refs:
            err(frd_p, f"{ac} does not reference an FR")
        for r in refs:
            if r in frs:
                ac_by_fr[r].append(ac)
            else:
                err(frd_p, f"{ac} references unknown {r}")
        if not re.search(r"\bGiven\b.*\bWhen\b.*\bThen\b", line, re.I):
            err(frd_p, f"{ac} is not written as Given / When / Then")
    for fr in (fr for fr, lst in ac_by_fr.items() if not lst):
        err(frd_p, f"{fr} has no acceptance criteria")
    return ac_by_fr


def check_test_cases(tc_p, fid, acs):
    """Returns {ac: [tcs]}."""
    tc = read(tc_p)
    tcs = {}
    if tc is None:
        err(tc_p, "missing (QC test cases)")
    else:
        check_common(tc_p, tc)
        tcs = definitions(tc, rf"{re.escape(fid)}-TC\d+")
        for t, line in tcs.items():
            refs = ids_in(line, "AC", fid)
            if not refs:
                err(tc_p, f"{t} does not reference an AC")
            for r in (r for r in refs if r not in acs):
                err(tc_p, f"{t} references unknown {r}")
    tc_by_ac = {ac: [t for t, line in tcs.items() if mentions(line, ac)] for ac in acs}
    for ac in (ac for ac, lst in tc_by_ac.items() if not lst):
        err(tc_p, f"{ac} has no test case")
    return tc_by_ac


def check_feature_trd(trd_p, frs):
    trd = read(trd_p)
    if trd is None:
        err(trd_p, "missing (feature TRD)")
        return
    check_common(trd_p, trd)
    for fr in (fr for fr in frs if not mentions(trd, fr)):
        err(trd_p, f"{fr} is not covered by the technical design")


def check_feature(root, fid, goals):
    """Lint one feature folder. Returns (acs, traceability rows)."""
    dirs = sorted((root / "features").glob(f"{fid}-*"))
    if not dirs:
        # Folders are created in the FRD phase, so before that this is only a warning.
        report_missing = err if STRICT_FEATURES else warn
        report_missing(root / "PRD.md", f"{fid} has no folder features/{fid}-<slug>/ (not specified yet)")
        return {}, []
    d = dirs[0]
    frd_p = d / "frd.md"
    frd = read(frd_p)
    if frd is None:
        err(frd_p, "missing")
        return {}, []
    check_common(frd_p, frd)
    frs = definitions(frd, rf"{re.escape(fid)}-FR\d+")
    acs = definitions(frd, rf"{re.escape(fid)}-AC\d+")
    if not frs:
        err(frd_p, "no functional requirements defined")
    for title in (x for x in ("Edge cases", "Out of scope") if not section(frd, x).strip()):
        err(frd_p, f"missing or empty '## {title}'")
    check_frs(frd_p, frs, goals)
    ac_by_fr = check_acs(frd_p, fid, frs, acs)
    tc_by_ac = check_test_cases(d / "test-cases.md", fid, acs)
    check_feature_trd(d / "trd.md", frs)
    return acs, trace_rows(fid, frs, ac_by_fr, tc_by_ac)


def trace_rows(fid, frs, ac_by_fr, tc_by_ac):
    rows = []
    for fr, line in frs.items():
        g = ",".join(re.findall(r"\bG\d+\b", line)) or "—"
        for ac in ac_by_fr.get(fr) or ["—"]:
            rows.append([g, fid, fr, ac, ",".join(tc_by_ac.get(ac, [])) or "—"])
    return rows


def read_tree(dirs):
    chunks = []
    for t in dirs:
        for p in Path(t).rglob("*"):
            if p.is_file() and p.stat().st_size < 2_000_000:
                with contextlib.suppress(OSError):
                    chunks.append(p.read_text(encoding="utf-8", errors="ignore"))
    return "\n".join(chunks)


def check_automated_tests(all_ac, test_dirs, strict):
    blob = read_tree(test_dirs)
    tested = {ac for ac in all_ac if mentions(blob, ac)}
    for ac in (ac for ac in all_ac if ac not in tested):
        (err if strict else warn)(Path(test_dirs[0]), f"{ac} has no automated test mentioning it")
    return tested


def write_matrix(root, rows):
    out = [
        "# Traceability matrix",
        "",
        "_Generated by spec_lint. Do not edit by hand._",
        "",
        "| Goal | Feature | FR | AC | Test cases | Automated |",
        "|---|---|---|---|---|---|",
    ]
    out += ["| " + " | ".join(r) + " |" for r in rows]
    (root / "TRACEABILITY.md").write_text("\n".join(out) + "\n", encoding="utf-8")


def parse_args():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default="docs/specs")
    ap.add_argument("--tests", nargs="*", default=[], help="test dirs to scan for AC ids")
    ap.add_argument("--strict-tests", action="store_true", help="AC without a test is an error")
    ap.add_argument("--matrix", action="store_true", help="write TRACEABILITY.md")
    ap.add_argument(
        "--strict-features", action="store_true", help="a PRD feature without a folder is an error (Gate 2 onwards)"
    )
    return ap.parse_args()


def main():
    global STRICT_FEATURES
    a = parse_args()
    STRICT_FEATURES = a.strict_features
    root = Path(a.root)
    goals, feats = check_prd(root)
    if not (root / "PRD.md").exists():
        print(errors[0])
        return 1
    check_sources(root)
    check_constitution(root)
    check_changes(root)
    check_system_trd(root)

    all_ac, rows = lint_features(root, feats, goals)
    tested = check_automated_tests(all_ac, a.tests, a.strict_tests) if a.tests else set()
    for r in rows:
        r.append(("✅" if r[3] in tested else "❌") if a.tests else "n/a")
    if a.matrix:
        write_matrix(root, rows)

    report(goals, feats, all_ac, tested if a.tests else None)
    return 1 if errors else 0


def lint_features(root, feats, goals):
    all_ac, rows = {}, []
    for fid, fline in sorted(feats.items()):
        # deferred only when a table cell starts with the word, so "Collateral" or "Pay later" still get linted
        if not re.search(r"\|\s*(deferred|out of scope|later)\b[^|]*\|", fline, re.I):
            acs, frows = check_feature(root, fid, goals)
            all_ac.update(acs)
            rows += frows
    return all_ac, rows


def report(goals, feats, all_ac, tested):
    for line in errors + warnings:
        print(line)
    cov = f", automated AC coverage {len(tested)}/{len(all_ac)}" if tested is not None else ""
    print(
        f"\nspec_lint: {len(goals)} goals, {len(feats)} features, {len(all_ac)} ACs{cov} "
        f"→ {len(errors)} error(s), {len(warnings)} warning(s)"
    )


if __name__ == "__main__":
    sys.exit(main())
