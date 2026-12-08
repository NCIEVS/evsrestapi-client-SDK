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

# Test the clients and examples against the API (API_URL, default production) and remake the samples
test:
	@echo "Test clients and remake samples"
	cd postman-examples && sh postman.sh
	cd fhir-examples && sh postman_fhir.sh R4
	cd python-examples && $(PYTHON) python_check.py
	cd java-examples && $(PYTHON) java_check.py
	cd curl-examples && $(PYTHON) curl_check.py
	cd bash-examples && $(PYTHON) bash_check.py

# Sync Makefile VERSION into example code, build files and docs (see scripts/sync_version.py)
sync-version:
	$(PYTHON) scripts/sync_version.py

# Fail if any file is out of sync with Makefile VERSION
check-version:
	$(PYTHON) scripts/sync_version.py --check

clean:
	@echo "Cleaning ${BUILD_DIR} directory if it exists"

.PHONY: build jar test sync-version check-version clean tag releasetag rmreleasetag rmtag
