VERSION=2.6.0
BUILD_DIR=./build
ifeq ($(OS),Windows_NT)
PYTHON ?= python
else
PYTHON ?= python3
endif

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
	bash scripts/pretest.sh $(PYTHON)

# Test the clients and examples against the API (API_URL, default production) and remake the samples.
# Runs pretest, then each test-* target below in turn (stops at the first failure; use make -k to continue).
test: pretest
	@echo "Test clients and remake samples"
	$(MAKE) test-postman test-fhir test-python test-java test-go test-typescript test-curl test-bash

# Test one example folder (and remake its samples). These don't run pretest.
test-postman:
	cd postman-examples && sh postman.sh

test-fhir:
	cd fhir-examples && sh postman_fhir.sh R4

test-python:
	cd python-examples && $(PYTHON) python_check.py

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

clean:
	@echo "Cleaning ${BUILD_DIR} directory if it exists"

.PHONY: check-version
