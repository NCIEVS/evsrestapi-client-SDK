"""Sync the project version from the root Makefile (VERSION=x.y.z) into every file that carries it.

The Makefile is the single source of truth. doc/code-gen stamps the version into newly generated code
automatically; this script updates the checked-in example code, build files and docs to match.

Usage (from the repo root):
    python3 scripts/sync_version.py           # rewrite files in place, list what changed
    python3 scripts/sync_version.py --check   # report files that are out of date, exit 1 if any (no writes)

Also available as `make sync-version` / `make check-version`.
"""

import os
import re
import subprocess
import sys
from argparse import ArgumentParser

# Repo root (this script lives in scripts/)
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# A version token, e.g. 2.6.0, 2.4.0.RELEASE, 1.0.0, 2.6.0-SNAPSHOT
V = r"[0-9]+\.[0-9]+\.[0-9]+(?:\.RELEASE|-SNAPSHOT)?"

# (path regex the rule applies to, pattern with a prefix group and a suffix group, ...)
# The version token between the two groups is replaced with VERSION.
RULES = [
    # Headers that openapi-generator writes into generated sources (all languages)
    (r"-examples/", rf"(The version of the OpenAPI document: )({V})()"),
    (r"-examples/", rf"(API version: )({V})()"),
    (r"-examples/", rf"(OpenAPI spec version: )({V})()"),
    (r"-examples/", rf"(NCI EVS Rest API API v)({V})()"),
    (r"-examples/", rf"(Version of the API: )({V})()"),
    (r"-examples/", rf"(SDK Package Version: )({V})()"),
    (r"-examples/", rf"(OpenAPI-Generator/)({V})(/)"),
    # Java
    (r"^java-examples/src/main/java/.*/invoker/Configuration\.java$",
     rf'(public static final String VERSION = ")({V})(")'),
    (r"^java-examples/build\.gradle$", rf"(?m)(^version = findProperty\('sdkVersion'\) \?: ')({V})(')"),
    # Python
    (r"^python-examples/setup\.py$", rf'(?m)(^VERSION = ")({V})(")'),
    (r"^python-examples/pyproject\.toml$", rf'(?m)(^version = ")({V})(")'),
    (r"^python-examples/evs/__init__\.py$", rf'(__version__ = ")({V})(")'),
    # TypeScript (the package itself, not its dependencies)
    (r"^typescript-examples/package\.json$", rf'(\A\{{\s*"name": "evs",\s*"version": ")({V})(")'),
    (r"^typescript-examples/package-lock\.json$", rf'("name": "evs",\s*"version": ")({V})(")'),
    # Docs that show the Java client artifact
    (r"^java-examples/README\.md$", rf"(evsrestapi-java-client[-:])({V})()"),
    (r"^java-examples/README\.md$", rf"(<artifactId>evsrestapi-java-client</artifactId>\s*<version>)({V})(</version>)"),
    (r"^java-examples/README\.md$", rf"(-PsdkVersion=)({V})()"),
    (r"^doc/code-gen/build\.gradle$", rf"(-PsdkVersion=)({V})()"),
    (r"^java-examples/build\.gradle$", rf"(-PsdkVersion=)({V})()"),
    (r"^AGENTS\.md$", rf"(Current version: \*\*)({V})(\*\*)"),
]

# Captured API output, not version declarations
SKIP = re.compile(r"(^|/)samples/|(^|/)node_modules/")


def read_version():
    with open(os.path.join(BASE_DIR, "Makefile"), encoding="utf-8") as f:
        m = re.search(r"(?m)^VERSION=(\S+)", f.read())
    if not m:
        sys.exit("VERSION=... not found in Makefile")
    return m.group(1)


def tracked_files():
    out = subprocess.run(["git", "ls-files"], cwd=BASE_DIR, check=True, capture_output=True, text=True)
    return [p for p in out.stdout.splitlines() if not SKIP.search(p)]


def target_version(match_version, version):
    """Keep a -SNAPSHOT suffix on -PsdkVersion examples; everything else gets VERSION exactly."""
    return version + "-SNAPSHOT" if match_version.endswith("-SNAPSHOT") else version


def main():
    parser = ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true", help="report out-of-date files without writing")
    args = parser.parse_args()

    version = read_version()
    rules = [(re.compile(p), re.compile(r)) for p, r in RULES]
    changed = []

    for path in tracked_files():
        applicable = [r for p, r in rules if p.search(path)]
        if not applicable:
            continue
        full = os.path.join(BASE_DIR, path)
        try:
            with open(full, encoding="utf-8", newline="") as f:
                text = f.read()
        except (UnicodeDecodeError, FileNotFoundError):
            continue
        new = text
        for rx in applicable:
            new = rx.sub(lambda m: m.group(1) + target_version(m.group(2), version) + m.group(3), new)
        if new != text:
            changed.append(path)
            if not args.check:
                with open(full, "w", encoding="utf-8", newline="") as f:
                    f.write(new)

    verb = "out of date" if args.check else "updated"
    for path in changed:
        print(f"{verb}: {path}")
    print(f"{len(changed)} file(s) {verb} (version {version})")
    if args.check and changed:
        sys.exit(1)


if __name__ == "__main__":
    main()
