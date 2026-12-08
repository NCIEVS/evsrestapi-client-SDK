# AGENTS.md

Notes for anyone (human or AI agent) working on this repository: what it is, how it's laid out, which
tool and language versions we're on, and how to do the two most common tasks.

## What this project is

The **EVSRESTAPI Client SDK** has examples and client libraries for the NCI EVS REST API
(<https://api-evsrest.nci.nih.gov>, Swagger UI at `/swagger-ui/index.html`). It has two kinds of content:

- **Generated client SDKs** (Java, Python, Go, TypeScript), produced from the API's OpenAPI spec with
  [OpenAPI Generator](https://openapi-generator.tech). Each one is checked in with example tests that call the live API.
- **Hand-written examples** for curl, bash, Postman and FHIR.

The Java client is also built as a thin library jar that people can add to their own projects
(see `code-gen/BUILDME.md`).

Most tests are integration tests against the live production API. They need network access, and their
results can change when the API's data changes (e.g. a new terminology release).

## Layout

| Path                   | What it is                                                                                     |
|------------------------|------------------------------------------------------------------------------------------------|
| `Makefile`             | **Project version** (`VERSION=`), `build` (regenerate all clients + jar), `test`, `resample`, `sync-version`, `check-version`, release tagging |
| `code-gen/`            | Gradle project that generates each client into its `*-examples` folder and builds the Java client jar. Docs in `BUILDME.md` |
| `java-examples/`       | Generated Java client + JUnit tests (`./gradlew test`)                                         |
| `python-examples/`     | Generated Python client (`evs/`) + pytest tests (`tests/`)                                     |
| `go-examples/`         | Generated Go client + `*_test.go` tests                                                        |
| `typescript-examples/` | Generated TypeScript client (`apis/`, `models/`) + Jest tests (`apis/*Test.test.ts`)           |
| `curl-examples/`, `bash-examples/` | Hand-written curl/bash examples documented in their READMEs                        |
| `postman-examples/`, `fhir-examples/` | Postman collections run with newman (`postman.sh`, `postman_fhir.sh R4\|R5`)    |
| `doc/`                 | Additional docs (e.g. FHIR value sets)                                                         |
| `*-examples/.openapi-generator-ignore` | Hand-maintained files the generator must not overwrite in that folder |
| `*/samples/`           | **Captured API output** written by the `*_check.py` scripts. Don't hand-edit                   |
| `*_check.py`           | Per-language runners that run the commands in each README and refresh `samples/`               |
| `sdk_check.py`         | Runs the Java/Go/Python/TypeScript checkers and summarizes the results                         |
| `scripts/sync_version.py` | Copies the Makefile `VERSION` into example code, build files and docs                          |
| `.github/workflows/`   | Trivy scans plus live test runs for Go, Java and Python                                        |

## Project version

Current version: **2.6.0**

The single source of truth is `VERSION=` in the top-level `Makefile`. Everything else follows it:

- `code-gen` reads it for the Java jar/POM version and stamps it into the spec's `info.version` and the
  package versions before generating. All newly generated code therefore carries this version.
- Checked-in files (example code headers, `pyproject.toml`, `setup.py`, `package.json`,
  `java-examples/build.gradle`, version examples in `BUILDME.md`, and the line above) are updated by
  `make sync-version`.
- `make check-version` fails if anything is out of sync. Run it before committing.

To bump the version, edit `VERSION=` in the `Makefile` and then run `make sync-version`.
Don't edit `*/samples/` output, `node_modules`, or third-party dependency versions to match this version.

## Toolchain and dependency versions

Update this table whenever a version changes. *Last reviewed: 2026-12-08.*

| Area           | Version we use                                                  | Where it is declared                                                                 |
|----------------|-----------------------------------------------------------------|--------------------------------------------------------------------------------------|
| Java           | JDK **25** (Temurin in CI)                                      | `java { toolchain }` in `code-gen/build.gradle` and `java-examples/build.gradle`; `.github/workflows/trivy-scan-java.yml` |
| Gradle         | **9.3.0** (wrapper)                                             | `*/gradle/wrapper/gradle-wrapper.properties` (code-gen and java-examples)            |
| OpenAPI Generator | **7.28.0**                                                   | `code-gen/versions.properties` (`plugin.org.openapi.generator`)                  |
| Java client libs | jackson-databind / jsr310 **2.22.4**, jackson-databind-nullable **0.2.13**, jakarta.annotation-api **3.0.0** (compile only) | `code-gen/versions.properties`, `java-examples/build.gradle`, dependency table in `BUILDME.md` |
| Java test libs | JUnit **5.14.5** (BOM), slf4j **2.0.17**                         | `java-examples/build.gradle`                                                         |
| Go             | minimum **1.18** (`go.mod`), CI **1.27.x**                      | `go-examples/go.mod`, `.github/workflows/trivy-scan-go.yml`                          |
| Python         | minimum **3.10**, CI **3.15**                                   | `python-examples/pyproject.toml`, `requirements.txt`, `test-requirements.txt`, `.github/workflows/trivy-scan-python.yml` |
| Node.js        | **26** (`>=26`)                                                 | `typescript-examples/.nvmrc`, `package.json` `engines`                               |
| TypeScript     | **5.9.3** (`^5.9.3`), Jest 30 / ts-jest 29                      | `typescript-examples/package.json`, `package-lock.json`                              |
| Postman        | newman (latest from npm; installed on demand by the scripts)    | `postman-examples/postman.sh`, `fhir-examples/postman_fhir.sh`                       |
| curl / bash    | curl + jq                                                       | `curl-examples/README.md`, `bash-examples/README.md`                                 |

## Common task 1: update versions and dependencies

1. **Project version.** Change `VERSION=` in the `Makefile`, then run `make sync-version` and
   `make check-version`.
2. **Java.**
   - The JDK version is in the toolchain blocks in both `build.gradle` files. Keep the `BUILDME.md` and
     `java-examples/README.md` requirements and the CI workflow in step.
   - For Gradle, run `./gradlew wrapper --gradle-version X` in both `code-gen` and `java-examples`.
   - Library versions are in `code-gen/versions.properties`. `./gradlew refreshVersions` lists
     available updates as comments. Mirror any change in `java-examples/build.gradle` and in the
     dependency table in `BUILDME.md` ("How to Build Client jar").
   - For the OpenAPI Generator, bump `plugin.org.openapi.generator`, then regenerate all clients
     (`make build`, see task 2) and run every language's tests. Also compare each language's
     `-Ppreview` output with the protected build files (e.g. TypeScript `package.json`/`tsconfig.json`,
     Java `build.gradle`) for changes worth merging by hand.
   - To verify: in `code-gen`, run `./gradlew clean build runDemo` with no deprecation warnings
     (`--warning-mode all`). In `java-examples`, run `./gradlew test`.
3. **Python.**
   - Update `pyproject.toml`, `requirements.txt` and `test-requirements.txt`, plus the CI Python version.
   - To verify: run `python -m pytest -q` in `python-examples`.
4. **Go.**
   - Update `go.mod`/`go.sum` (`go get -u ./... && go mod tidy`) and the CI Go version.
   - To verify: run `go test -count=1 ./...`.
5. **TypeScript.**
   - Update `.nvmrc`, `package.json` (`engines` and dependencies), then run `npm install` to refresh
     `package-lock.json`.
   - To verify: run `npx jest`.
6. **Postman/FHIR.** The scripts install the latest newman. Note any version pinning here.
7. Update the toolchain table above and the "Requirements" sections of the affected READMEs.

## Common task 2: the API changed, so add tests and docs

1. **Regenerate the clients.** Run `make build` from the repo root, or one line of it (e.g.
   `cd code-gen && ./gradlew buildPythonSdk`). Each task writes straight into its `*-examples` folder.
   Files listed in that folder's `.openapi-generator-ignore` (tests, README, build/config files,
   etc.) are left alone. Use `-PspecUrl=` to generate from a dev/QA/local server, or
   `-Ppreview` to write to `code-gen/build/<language>` instead.
   - Review with `git diff`. The generator never deletes files, so remove files for models or endpoints
     the API dropped by hand.
   - Each examples README has a "Regenerating this client" section with that language's details.
   - Never hand-edit a generated file. To customize one, add it to `.openapi-generator-ignore` first.
2. **Add tests** for the new or changed endpoints, following the existing style in each language:
   - Java: `java-examples/src/test/java/gov/nih/nci/evs/api/*Test.java`
   - Python: `python-examples/tests/test_*.py`
   - Go: `go-examples/*_test.go`
   - TypeScript: `typescript-examples/apis/*Test.test.ts`
3. **Document them.** Each example README lists runnable commands, one per use case. Add the new
   command there in the same format, because the `*_check.py` scripts find commands by parsing the READMEs.
   For curl/bash, add the command or script and README entry. For Postman/FHIR, add the request to the
   collection JSON.
4. **Refresh the samples.** Run the language's `*_check.py` (or `make resample` for curl/bash), then
   `python3 sdk_check.py` for an overall summary.
5. Run `make check-version` (regenerated code already has the right version; this catches stragglers).
6. If the root README's use-case list changed, update it too.

## Conventions and gotchas

- The generated version headers in each client show the **SDK version** (from the Makefile), not the
  server's version. The server's version is available from the application-version endpoint.
- The Java client jar is **thin**: its dependencies are listed in the POM (in `build/libs` and inside the
  jar) and in the `BUILDME.md` table. Keep them in sync.
- `ClientDemo` (in `code-gen/src/demo`) is not part of the jar. Run it with `./gradlew runDemo` as a smoke test.
- Tests in every language (and the curl/bash examples) call the API at `API_URL` (e.g.
  `export API_URL=http://localhost:8082/api/v1`), defaulting to production. Each examples README has a
  "Choosing the API URL" section saying where its tests read it.
- Tests depend on live data. When an assertion breaks after a terminology release, check the API response
  before assuming the code is wrong.
- `.openapi-generator/` metadata in each examples folder is gitignored.
- Don't commit `build/`, `.gradle/`, `node_modules/`, `__pycache__/` or `bin/` output.
