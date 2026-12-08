<a name="top" />

# EVSRESTAPI CODE GENERATION

This Gradle project generates the client libraries from the EVSRESTAPI OpenAPI spec and builds the Java
client jar. It does two things:

1. **Regenerates the client in each top-level `*-examples` folder** (Java, Python, Go, TypeScript).
2. **Builds a thin Java client jar** that other projects can use (see [How to Build Client jar](#how-to-build-client-jar)).

Each language's README has a "Regenerating this client" section covering that language's steps.

## Requirements

1. JDK 25. If it is not installed, Gradle downloads one automatically (foojay toolchain resolver).
2. Gradle 9.3.0 (use the included `./gradlew` wrapper)

## Regenerating the clients

From the repo root, `make build` regenerates every client and builds the jar. Each line of that target
runs one task, so you can also run them one at a time from `code-gen`:

| Task                           | Writes to                | Language notes                                                    |
|--------------------------------|--------------------------|-------------------------------------------------------------------|
| `./gradlew buildJavaSdk`       | `../java-examples`       | [java-examples README](../java-examples/README.md#regenerating-this-client) |
| `./gradlew buildPythonSdk`     | `../python-examples`     | [python-examples README](../python-examples/README.md#regenerating-this-client) |
| `./gradlew buildGoSdk`         | `../go-examples`         | [go-examples README](../go-examples/README.md#regenerating-this-client) |
| `./gradlew buildTypescriptSdk` | `../typescript-examples` | [typescript-examples README](../typescript-examples/README.md#regenerating-this-client) |
| `./gradlew buildClients`       | all four                 |                                                                   |

How it works:

- **The generator writes directly into the examples folder.** Each folder has an `.openapi-generator-ignore`
  file listing the hand-maintained files the generator must never create or overwrite. These include the
  tests, the README, build and dependency files, and the few generated files we customized (e.g. Go's
  `configuration.go`). It also skips generator extras we don't use (docs, CI templates, test skeletons).
  **If you customize a generated file, add it to that folder's ignore file.**
- **Review with `git diff`**, then run that language's tests. API changes (new parameters, changed types)
  often require test updates.
- **Removed models or endpoints are not deleted.** The generator only adds and overwrites files. If the API
  drops something, delete its old file by hand. `.openapi-generator/FILES` (gitignored) lists what the
  last run generated.
- **Preview without touching the examples:** add `-Ppreview` to write to `code-gen/build/<language>` instead.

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

## How to Build Client jar

The Java client is built as a **thin** jar. It contains only the generated client classes, so the project
that uses it must also supply the dependencies listed below.

1. Open your terminal and cd to `code-gen`
2. Execute `./gradlew makeGeneratedJavaSdkJar` (same as `./gradlew assemble`)
3. The output is in `build/libs`:
   - `evsrestapi-java-client-<version>.jar`: the client library
   - `evsrestapi-java-client-<version>.pom`: Maven POM listing the dependencies
     (the same POM is also inside the jar at `META-INF/maven/gov.nih.nci.evs.api/evsrestapi-java-client/pom.xml`)
   - `evsrestapi-java-client-<version>-sources.jar` and `-javadoc.jar`

The version comes from `VERSION` in the root `Makefile`. Override it with `-PsdkVersion=2.6.0-SNAPSHOT`.

The jar is compiled from its own clean generation (`build/java-library`), not from `java-examples`, using the
same generator settings as `buildJavaSdk`.

To check that the jar works, run `./gradlew runDemo`. It runs `src/demo/java/.../ClientDemo.java` against
the live API. The demo is kept out of the library jar.

### Requirements for using the jar

- **Java 25 or later.** The classes are compiled for Java 25 (class file version 69) and will not load on
  older JVMs.
- **Runtime dependencies.** These must be on the classpath of the project that uses the jar:

| Group                        | Artifact                    | Version | Notes                                                              |
|------------------------------|-----------------------------|---------|--------------------------------------------------------------------|
| `com.fasterxml.jackson.core` | `jackson-databind`          | 2.22.4  | Brings in `jackson-core` and `jackson-annotations`                 |
| `com.fasterxml.jackson.datatype` | `jackson-datatype-jsr310` | 2.22.4  | Java date/time support                                             |
| `org.openapitools`           | `jackson-databind-nullable` | 0.2.13  |                                                                    |
| `jakarta.annotation`         | `jakarta.annotation-api`    | 3.0.0   | Optional. Only needed to compile code that uses `@Nullable`-annotated APIs without warnings |

The HTTP client is the JDK's built-in `java.net.http.HttpClient`, so no HTTP library is needed. The client
does not log, so no SLF4J binding is needed.

These versions are the source of truth in `versions.properties` and are written into the published POM.
**If you change them there, update this table.**

There are three ways to supply the dependencies.

**1. Install into Maven local, then depend on it (recommended).** Dependencies are resolved automatically.

```bash
./gradlew publishToMavenLocal
```

Maven:

```xml
<dependency>
  <groupId>gov.nih.nci.evs.api</groupId>
  <artifactId>evsrestapi-java-client</artifactId>
  <version>2.6.0</version>
</dependency>
```

Gradle (add `mavenLocal()` to `repositories`):

```groovy
implementation "gov.nih.nci.evs.api:evsrestapi-java-client:2.6.0"
```

**2. Use the jar directly and declare the dependencies yourself.** For example, in Gradle:

```groovy
implementation files("libs/evsrestapi-java-client-2.6.0.jar")
implementation "com.fasterxml.jackson.core:jackson-databind:2.22.4"
implementation "com.fasterxml.jackson.datatype:jackson-datatype-jsr310:2.22.4"
implementation "org.openapitools:jackson-databind-nullable:0.2.13"
```

**3. Plain classpath (no build tool).** `./gradlew copyDependencies` copies the dependency jars into
`build/libs/dependencies`:

```bash
java -cp "evsrestapi-java-client-2.6.0.jar:dependencies/*:." MyApp
```

### Deploying to a Maven repository

Use the generated POM so the dependencies are recorded:

```bash
mvn deploy:deploy-file \
  -Dfile=build/libs/evsrestapi-java-client-2.6.0.jar \
  -DpomFile=build/libs/evsrestapi-java-client-2.6.0.pom \
  -Dsources=build/libs/evsrestapi-java-client-2.6.0-sources.jar \
  -Djavadoc=build/libs/evsrestapi-java-client-2.6.0-javadoc.jar \
  -DrepositoryId=your-repo-id \
  -Durl=https://your-repository-url/repository/path
```

**Note:** Replace `your-repo-id` and `https://your-repository-url/repository/path` with your own.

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
