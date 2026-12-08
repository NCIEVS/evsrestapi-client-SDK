<a name="top" />

# EVSRESTAPI CODE GENERATION

**This is a tool for maintainers of this repository.** It regenerates the client code in the top-level
`java-examples`, `python-examples`, `go-examples` and `typescript-examples` folders from the EVSRESTAPI
OpenAPI spec when the API changes or the generator is upgraded.

Users of the clients don't need it: take the code from those folders directly. To use the Java client as a
library jar in a Maven or Gradle project, see
[Building the client jar](../../java-examples/README.md#building-the-client-jar) in the java-examples README.

Each language's README has a "Regenerating this client" section covering that language's steps.

## Requirements

1. A JDK (17 or later) to run Gradle
2. Gradle 9.3.0 (use the included `./gradlew` wrapper)

## Regenerating the clients

From the repo root, `make build` regenerates every client (`make jar` then builds the Java client jar). Each line of that
target runs one task, so you can also run them one at a time from `doc/code-gen`:

| Task                           | Writes to                | Language notes                                                    |
|--------------------------------|--------------------------|-------------------------------------------------------------------|
| `./gradlew buildJavaSdk`       | `../../java-examples`       | [java-examples README](../../java-examples/README.md#regenerating-this-client) |
| `./gradlew buildPythonSdk`     | `../../python-examples`     | [python-examples README](../../python-examples/README.md#regenerating-this-client) |
| `./gradlew buildGoSdk`         | `../../go-examples`         | [go-examples README](../../go-examples/README.md#regenerating-this-client) |
| `./gradlew buildTypescriptSdk` | `../../typescript-examples` | [typescript-examples README](../../typescript-examples/README.md#regenerating-this-client) |
| `./gradlew buildClients`       | all four                 |                                                                   |

How it works:

- **The generator writes directly into the examples folder.** Each folder has an `.openapi-generator-ignore`
  file listing the hand-maintained files the generator must never create or overwrite. These include the
  tests, the README, and build and dependency files. No generated source files are customized today. It also skips generator extras we don't use (docs, CI templates, test skeletons).
  **If you customize a generated file, add it to that folder's ignore file.**
- **Review with `git diff`**, then run that language's tests. API changes (new parameters, changed types)
  often require test updates.
- **Removed models or endpoints are not deleted.** The generator only adds and overwrites files. If the API
  drops something, delete its old file by hand. `.openapi-generator/FILES` (gitignored) lists what the
  last run generated.
- **Preview without touching the examples:** add `-Ppreview` to write to `doc/code-gen/build/<language>` instead.

### Spec location and versions

By default every task generates from the production spec at `https://api-evsrest.nci.nih.gov/v3/api-docs`.
To use another source, add one of these to any command:

- `-PspecUrl=http://localhost:8082/v3/api-docs` to generate from another server
- `-PspecFile=path/to/api-docs.json` to generate from a saved JSON spec file
- `-PserverUrl=https://...` to change the base URL baked into the generated clients (defaults to the host
  of `specUrl`, or production when using `specFile`)

Before generating, the `prepareSpec` task writes the spec to `build/spec/api-docs.json`. It sets
`info.version` to the project version from the root `Makefile` and makes the server URL absolute.
As a result, every generated client (the version headers, package versions and user agents) reports
the SDK version, e.g. `2.6.0`, not the server's own version. The remote spec is downloaded again on every run.

Run `make check-version` from the repo root afterwards to confirm everything matches. See `AGENTS.md`.

**[Back to top](#evsrestapi-code-generation)**

## Resources

- <https://openapi-generator.tech/docs/generators/java/>
- <https://github.com/OpenAPITools/openapi-generator/tree/master/modules/openapi-generator-gradle-plugin>

## Current Contributors

- [Brian Carlsen](https://github.com/bcarlsenca)
- [Alicia Garcia](https://github.com/gaaliciA1990)
- [Peter Van Ausdeln](https://github.com/peter-va)
- [Other Contributors](https://github.com/NCIEVS/evsrestapi-client-SDK/graphs/contributors)

**[Back to top](#evsrestapi-code-generation)**
