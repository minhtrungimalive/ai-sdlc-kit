#!/usr/bin/env python3
"""PreToolUse guard for the ai-sdlc-kit plugin (best effort, not a substitute for a secret manager).

Blocks (exit 2, reason on stderr so the agent sees it):
  - reading/editing secret files (.env*, keys, credentials) except *.example / *.sample / *.template / *.dist
  - shell commands that read a secret file (any reader or interpreter that mentions one)
  - shell commands that dump the environment (printenv, env, export, declare -x, set, echo $..._KEY)
  - git push to main/master (explicit or implicit), force pushes
  - git commit when gitleaks finds secrets in staged changes, is not installed, or fails to run
Allowed on purpose: creating a .env from its example (`cp .env.example .env`), because it reads no secret.
Everything else passes (exit 0).
"""

import json
import re
import shutil
import subprocess
import sys

SECRET_FILE = re.compile(
    r"(^|/)(\.env(\.[\w-]+)*|\.npmrc|\.pypirc|\.netrc|credentials(\.json)?|secrets?\.(json|ya?ml|toml)|"
    r"id_(rsa|ed25519|ecdsa)|[\w-]+\.(pem|key|p12|pfx|keystore|jks))$",
    re.I,
)
SAFE_SUFFIX = re.compile(r"\.(example|sample|template|dist)$", re.I)
PROTECTED_BRANCHES = ("main", "master")
INTERPRETERS = r"(node|deno|bun|python3?|ruby|perl|php|awk|gawk|jq|yq)"
READERS = (
    r"(cat|less|more|head|tail|bat|nl|od|xxd|strings|grep|rg|ag|sed|cut|sort|uniq|base64"
    r"|curl|wget|scp|rsync|source|\.|tee|diff|vim?|nano|code|open)"
)


def is_secret_path(p: str) -> bool:
    p = p.strip().strip("'\"`")
    return bool(SECRET_FILE.search(p)) and not SAFE_SUFFIX.search(p)


def secret_tokens(cmd: str):
    # split on shell separators and quotes so ".env" inside node -e "...('.env')" is seen
    return [t for t in re.split(r"[\s;|&<>()'\"`,=]+", cmd) if t and is_secret_path(t)]


def block(msg: str):
    print(f"Blocked by ai-sdlc-kit guard: {msg}", file=sys.stderr)
    sys.exit(2)


CWD = None


def current_branch():
    try:
        r = subprocess.run(
            ["git", "symbolic-ref", "--short", "HEAD"], capture_output=True, text=True, timeout=5, cwd=CWD
        )
        return r.stdout.strip() if r.returncode == 0 else ""
    except Exception:
        return ""


def is_example_copy(part: str) -> bool:
    """`cp .env.example .env` creates a secrets file from a template without reading any secret."""
    m = re.match(r"^(cp|mv|install)\s+(-\S+\s+)*(\S+)\s+(\S+)$", part)
    return bool(m and SAFE_SUFFIX.search(m.group(3).strip("'\"")) and is_secret_path(m.group(4)))


def reads_secret(part: str) -> bool:
    return bool(
        re.search(rf"(^|[\s|]){READERS}(\s|$)", part)
        or re.search(rf"(^|[\s|/]){INTERPRETERS}\b", part)
        or re.match(r"^(cp|mv|ln|install|tar|zip)\b", part)
    )


def dumps_env(part: str) -> bool:
    return bool(
        re.match(r"^(printenv|env|export|declare\s+-x|set)\s*($|\|)", part)
        or re.match(r"^printenv\s+\w", part)  # one variable by name prints its value too
        or re.search(r"\|\s*(printenv|env)\b", part)
        or re.search(r"\becho\s+[\"']?\$\{?\w*(KEY|TOKEN|SECRET|PASSWORD|PASS|DSN|CREDENTIAL)\w*", part, re.I)
    )


def check_secrets(cmd: str):
    for part in (s.strip() for s in re.split(r"&&|\|\||;|\n", cmd)):
        secrets = secret_tokens(part) if part else []
        if secrets and not is_example_copy(part) and reads_secret(part):
            block(
                f"this command touches a secrets file ({secrets[0]}) (STD-SEC-01). "
                "Use the .example file for variable names."
            )
        if part and dumps_env(part):
            block("listing or printing environment variables can leak secrets (STD-SEC-01).")


def check_push(cmd: str):
    for m in re.finditer(r"\bgit\s+(?:-[cC]\s+\S+\s+)*push\b([^;&|\n]*)", cmd):
        args = m.group(1)
        if re.search(r"(^|\s)(--force|-f|--force-with-lease|--mirror|--delete|-d)(\s|=|$)", args) or re.search(
            r"\s\+\S", args
        ):
            block("force/mirror/delete pushes are not allowed; ask the human.")
        if re.search(rf"(^|[\s:/])({'|'.join(PROTECTED_BRANCHES)})(\s|$)", args):
            block("pushing to main/master is a human decision (Gate 3). Push a feature branch and open a PR.")
        if len([a for a in args.split() if not a.startswith("-")]) <= 1:  # target is the current branch
            br = current_branch()
            if br in PROTECTED_BRANCHES or br in ("", "HEAD"):
                block(
                    f"`git push` from '{br or 'unknown'}' would update a protected branch. Switch to a feature branch."
                )


def check_commit(cmd: str):
    if not re.search(r"\bgit\s+commit\b", cmd):
        return
    if not shutil.which("gitleaks"):
        block(
            "gitleaks is not installed, so staged changes cannot be scanned for secrets (STD-SEC-10). "
            "Ask the human to install it: https://github.com/gitleaks/gitleaks#installing"
        )
    r = subprocess.run(
        ["gitleaks", "protect", "--staged", "--redact", "--no-banner"], capture_output=True, text=True, cwd=CWD
    )
    if r.returncode == 1:
        block("gitleaks found secrets in staged changes:\n" + (r.stdout + r.stderr)[-1500:])
    if r.returncode != 0:
        block(f"gitleaks could not scan staged changes (exit {r.returncode}):\n" + (r.stdout + r.stderr)[-1500:])


def check_file_tool(ti):
    path = ti.get("file_path") or ti.get("notebook_path") or ""
    if is_secret_path(path):
        block(
            f"{path} looks like a secrets file (STD-SEC-01). Use the matching .env.example to learn "
            "variable names; ask the human to set real values."
        )


def check_search_tool(ti):
    values = " ".join(str(ti.get(k, "")) for k in ("path", "glob", "pattern"))
    if any(is_secret_path(t) for t in re.split(r"[\s,{}]+", values) if t):
        block("searching inside secret files is not allowed (STD-SEC-01).")


def check_bash_tool(ti):
    cmd = ti.get("command", "")
    check_secrets(cmd)
    check_push(cmd)
    check_commit(cmd)


HANDLERS = {
    "Read": check_file_tool,
    "Edit": check_file_tool,
    "Write": check_file_tool,
    "MultiEdit": check_file_tool,
    "NotebookEdit": check_file_tool,
    "Grep": check_search_tool,
    "Glob": check_search_tool,
    "Bash": check_bash_tool,
}


def main():
    global CWD
    try:
        data = json.load(sys.stdin)
    except ValueError:
        sys.exit(0)
    CWD = data.get("cwd") or None
    handler = HANDLERS.get(data.get("tool_name", ""))
    if handler:
        handler(data.get("tool_input", {}) or {})
    sys.exit(0)


if __name__ == "__main__":
    main()
