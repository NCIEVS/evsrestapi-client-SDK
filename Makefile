VERSION=2.6.0
BUILD_DIR=./build
ifeq ($(OS),Windows_NT)
PYTHON ?= python
else
PYTHON ?= python3
endif

# Generate updated samples
resample:
	@echo "Remake samples"
	cd curl-examples && $(PYTHON) curl_check.py
	cd bash-examples && $(PYTHON) bash_check.py

# Regenerate each client library into its *-examples folder from the live API spec,
# then build the Java client jar (code-gen/build/libs). Run any single line on its own as needed.
# Review the changes with `git diff` and run the tests (see AGENTS.md).
build:
	cd code-gen && ./gradlew buildJavaSdk
	cd code-gen && ./gradlew buildPythonSdk
	cd code-gen && ./gradlew buildGoSdk
	cd code-gen && ./gradlew buildTypescriptSdk
	cd code-gen && ./gradlew makeGeneratedJavaSdkJar

# Re-run tests across other cases
test:
	cd postman-examples && sh postman.sh
	cd fhir-examples && sh postman_fhir.sh R4
	cd python-examples && $(PYTHON) python_check.py
	cd java-examples && $(PYTHON) java_check.py

# Sync VERSION into example code, build files and docs (see scripts/sync_version.py)
sync-version:
	$(PYTHON) scripts/sync_version.py

# Fail if any file is out of sync with VERSION
check-version:
	$(PYTHON) scripts/sync_version.py --check

clean:
	@echo "Cleaning ${BUILD_DIR} directory if it exists"

.PHONY: build test resample sync-version check-version clean tag releasetag rmreleasetag rmtag
