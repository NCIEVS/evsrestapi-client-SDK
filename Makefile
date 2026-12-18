VERSION=2.6.0
BUILD_DIR=./build
ifeq ($(OS),Windows_NT)
PYTHON ?= python
VENV_BIN=.venv/Scripts/
else
PYTHON ?= python3
VENV_BIN=.venv/bin/
endif

# Python for the python-examples tests: its .venv if one exists (see python-examples/README.md), else $(PYTHON).
# Create it with: make python-venv
VENV_PYTHON=$(firstword $(wildcard $(CURDIR)/python-examples/.venv/bin/python $(CURDIR)/python-examples/.venv/Scripts/python.exe))
TEST_PYTHON ?= $(if $(VENV_PYTHON),$(VENV_PYTHON),$(PYTHON))

# Maintainers: regenerate each client library into its *-examples folder from the live API spec.
# Run any single line on its own as needed.
# Review the changes with `git diff` and run the tests (see AGENTS.md).
build:
	cd doc/code-gen && ./gradlew buildJavaSdk
	cd doc/code-gen && ./gradlew buildPythonSdk
	cd doc/code-gen && ./gradlew buildGoSdk
	cd doc/code-gen && ./gradlew buildTypescriptSdk

# Build the client jar (find it in java-examples/build/libs)
jar:
	cd java-examples && ./gradlew assemble

# Check that the software needed by "make test" is installed (java, go, node, python3, ...)
pretest:
	bash scripts/pretest.sh $(TEST_PYTHON)

# Create python-examples/.venv with the python-examples requirements (used by test-python and pretest)
python-venv:
	cd python-examples && $(PYTHON) -m venv .venv
	cd python-examples && $(VENV_BIN)python -m pip install -r requirements.txt -r test-requirements.txt

# Test the clients and examples against the API (API_URL, default production) and remake the samples.
# Runs pretest, then each test-* target below in turn (stops at the first failure; use make -k to continue).
test: pretest
	@echo "Test clients and remake samples"
	$(MAKE) test-search-docs test-postman test-fhir test-python test-java test-go test-typescript test-curl test-bash

# Check semantic-search documentation without regenerating samples.
test-search-docs:
	$(PYTHON) doc/search_check.py

# Test one example folder (and remake its samples). These don't run pretest.
test-postman:
	cd postman-examples && sh postman.sh

test-fhir:
	cd fhir-examples && sh postman_fhir.sh R4

test-python:
	cd python-examples && $(TEST_PYTHON) python_check.py

test-java:
	cd java-examples && $(PYTHON) java_check.py

test-go:
	cd go-examples && $(PYTHON) go_check.py

test-typescript:
	cd typescript-examples && $(PYTHON) typescript_check.py

test-curl:
	cd curl-examples && $(PYTHON) curl_check.py

test-bash:
	cd bash-examples && $(PYTHON) bash_check.py

# Sync Makefile VERSION into example code, build files and docs (see scripts/sync_version.py)
sync-version:
	$(PYTHON) scripts/sync_version.py

# Fail if any file is out of sync with Makefile VERSION
check-version:
	$(PYTHON) scripts/sync_version.py --check

# Report all HIGH and CRITICAL dependency vulnerabilities in the java/python/go/typescript examples,
# with installed and fixed versions. The complete HTML report is written to report.html.
# Each client's dependency list is staged under a temp dir (java/, python/, go/, typescript/) and scanned once:
#   java: gradle.lockfile from "./gradlew dependencies --write-locks" (always removed afterwards)
#   python: requirements.txt + test-requirements.txt resolved to exact pins with "pip install --dry-run"
#           (Trivy ignores unpinned requirements)
#   go: go.mod/go.sum; typescript: package.json/package-lock.json (incl. dev dependencies)
# Accepted findings go in .trivyignore.
scan:
	@set -e; \
	tmp=`mktemp -d`; \
	trap '/bin/rm -rf "$$tmp" java-examples/gradle/dependency-locks java-examples/gradle.lockfile' EXIT; \
	mkdir -p "$$tmp/java" "$$tmp/python" "$$tmp/go" "$$tmp/typescript"; \
	(cd java-examples && ./gradlew -q dependencies --write-locks > /dev/null); \
	cp java-examples/gradle.lockfile "$$tmp/java/"; \
	(cd python-examples && $(TEST_PYTHON) -m pip install --dry-run --ignore-installed --quiet --report - \
		-r requirements.txt -r test-requirements.txt) \
		| jq -r '.install[].metadata | "\(.name)==\(.version)"' > "$$tmp/python/requirements.txt"; \
	cp go-examples/go.mod go-examples/go.sum "$$tmp/go/"; \
	cp typescript-examples/package.json typescript-examples/package-lock.json "$$tmp/typescript/"; \
	trivy fs "$$tmp" --scanners vuln --include-dev-deps --ignorefile .trivyignore --severity HIGH,CRITICAL --format table; \
	trivy fs "$$tmp" --scanners vuln --include-dev-deps --ignorefile .trivyignore --format template -o report.html --template "@config/trivy/html.tpl"

clean:
	@echo "Cleaning ${BUILD_DIR} directory if it exists"

.PHONY: build jar pretest python-venv test test-search-docs test-postman test-fhir test-python test-java test-go test-typescript test-curl test-bash sync-version check-version scan clean
