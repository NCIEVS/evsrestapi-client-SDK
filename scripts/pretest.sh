#!/bin/bash
#
# Checks that the software needed by `make test` is installed (run as `make pretest`).
# Reports everything that is missing or too old, with the version needed, and exits 1 if anything is.
#
# Keep the minimum versions below in step with the toolchain table in AGENTS.md.
#
# Usage: scripts/pretest.sh [python-command]   (default: python3; the Makefile passes $(PYTHON))

JAVA_MIN=25        # java-examples toolchain (JDK 25)
GO_MIN=1.18        # go-examples/go.mod (CI uses 1.27)
NODE_MIN=26        # typescript-examples/.nvmrc and package.json engines
PYTHON_MIN=3.10    # python-examples/pyproject.toml (CI uses 3.15)

PYTHON=${1:-python3}
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
problems=0

ok()      { printf '  ok       %-12s %s\n' "$1" "$2"; }
missing() { printf '  MISSING  %-12s %s\n' "$1" "$2"; problems=$((problems + 1)); }
old()     { printf '  TOO OLD  %-12s %s\n' "$1" "$2"; problems=$((problems + 1)); }
warn()    { printf '  warning  %-12s %s\n' "$1" "$2"; }

# version_ge A B: true if version A >= version B (numeric, dot-separated)
version_ge() {
    awk -v a="$1" -v b="$2" 'BEGIN {
        n = split(a, x, "."); m = split(b, y, "."); k = (n > m) ? n : m
        for (i = 1; i <= k; i++) { if ((x[i] + 0) > (y[i] + 0)) exit 0; if ((x[i] + 0) < (y[i] + 0)) exit 1 }
        exit 0
    }'
}

# check NAME FOUND_VERSION MIN_VERSION
check_version() {
    if [ -z "$2" ]; then
        warn "$1" "installed, but its version could not be read (need $3 or newer)"
    elif version_ge "$2" "$3"; then
        ok "$1" "$2"
    else
        old "$1" "$2 found, $3 or newer is needed"
    fi
}

echo "Checking the software needed by 'make test'"
echo "API_URL: ${API_URL:-https://api-evsrest.nci.nih.gov (default; API_URL is not set)}"
echo

# --- Java (java-examples) ---------------------------------------------------
if command -v java > /dev/null 2>&1; then
    v=$(java -version 2>&1 | sed -n 's/.*version "\([0-9][0-9.]*\).*/\1/p' | head -1)
    check_version java "$v" "$JAVA_MIN"
else
    missing java "JDK $JAVA_MIN or newer is needed (java-examples)"
fi

# --- Go (go-examples) -------------------------------------------------------
if command -v go > /dev/null 2>&1; then
    v=$(go env GOVERSION 2>/dev/null | sed 's/^go//; s/[^0-9.].*//')
    check_version go "$v" "$GO_MIN"
else
    missing go "Go $GO_MIN or newer is needed (go-examples)"
fi

# --- Node.js / npm / npx (typescript-examples, newman) ---------------------
if command -v node > /dev/null 2>&1; then
    v=$(node --version 2>/dev/null | sed 's/^v//')
    check_version node "$v" "$NODE_MIN"
else
    missing node "Node.js $NODE_MIN or newer is needed (typescript-examples, newman)"
fi
for tool in npm npx; do
    if command -v "$tool" > /dev/null 2>&1; then
        ok "$tool" "$("$tool" --version 2>/dev/null)"
    else
        missing "$tool" "comes with Node.js $NODE_MIN or newer"
    fi
done
if [ -d "$ROOT/typescript-examples/node_modules" ]; then
    ok "node_modules" "typescript-examples dependencies installed"
else
    missing "node_modules" "run 'npm install' in typescript-examples"
fi
if command -v newman > /dev/null 2>&1; then
    ok newman "$(newman --version 2>/dev/null)"
else
    warn newman "not installed; postman.sh/postman_fhir.sh will try 'npm install -g newman'"
fi

# --- Python (python-examples and every *_check.py) --------------------------
if command -v "$PYTHON" > /dev/null 2>&1; then
    v=$("$PYTHON" -c 'import sys; print("%d.%d.%d" % sys.version_info[:3])' 2>/dev/null)
    check_version python "$v" "$PYTHON_MIN"; echo "                        ($PYTHON)"
    # Packages (and versions) from python-examples/requirements.txt and test-requirements.txt
    pkgs=$("$PYTHON" - "$ROOT/python-examples" <<'EOF' 2>&1
import re, sys
from importlib import metadata

def ver(v):
    return tuple(int(x) for x in re.findall(r"\d+", v)[:4])

ops = {">=": lambda a, b: a >= b, ">": lambda a, b: a > b, "<=": lambda a, b: a <= b,
       "<": lambda a, b: a < b, "==": lambda a, b: a == b, "!=": lambda a, b: a != b}
problems = []
for name in ("requirements.txt", "test-requirements.txt"):
    for line in open(f"{sys.argv[1]}/{name}", encoding="utf-8"):
        line = line.split("#")[0].strip()
        m = re.match(r"^([A-Za-z0-9_.\-]+)\s*(.*)$", line)
        if not m:
            continue
        pkg, spec = m.group(1), m.group(2).replace(" ", "")
        try:
            have = metadata.version(pkg)
        except metadata.PackageNotFoundError:
            problems.append(f"{pkg} (not installed, need {spec or 'any version'})")
            continue
        for cond in filter(None, spec.split(",")):
            op, want = re.match(r"(>=|<=|==|!=|>|<)(.+)", cond).groups()
            if not ops[op](ver(have), ver(want)):
                problems.append(f"{pkg} {have} (need {spec})")
                break
print("\n".join(problems))
EOF
)
    if [ -n "$pkgs" ]; then
        missing "python pkgs" "for $PYTHON, these python-examples requirements are missing or the wrong version:"
        echo "$pkgs" | while IFS= read -r line; do printf '  %-21s - %s\n' "" "$line"; done
        printf '  %-21s %s\n' "" "Fix: run 'make python-venv' (creates python-examples/.venv, which make then uses)"
    else
        ok "python pkgs" "python-examples requirements installed at the right versions"
    fi
else
    missing "$PYTHON" "Python $PYTHON_MIN or newer is needed (python-examples and the *_check.py scripts)"
fi

# --- curl / jq / bash (curl-examples, bash-examples) ------------------------
for tool in curl jq; do
    if command -v "$tool" > /dev/null 2>&1; then
        ok "$tool" "$("$tool" --version 2>/dev/null | head -1 | cut -d" " -f1-2)"
    else
        missing "$tool" "needed by curl-examples and bash-examples"
    fi
done
ok bash "$BASH_VERSION"

echo
if [ "$problems" -gt 0 ]; then
    echo "$problems problem(s) found. Install or upgrade the software above, then run 'make test' again."
    exit 1
fi
echo "All required software is installed."
