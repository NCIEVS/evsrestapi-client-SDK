# EVSRESTAPI Client SDK

This is an easy-to-use tutorial for accessing EVSRESTAPI APIs.

## Table of Contents

1. [Tutorials by Language](#tutorials-by-language)
2. [Use Cases](#use-cases)
3. [Resources](#resources)
4. [Contributing](#contributing)
5. [License](#license)

## Tutorials by Language

- [Click for Bash examples.](../main/bash-examples/ "Bash Examples")
- [Click for Curl examples.](../main/curl-examples/ "Curl Examples")
- [Click for FHIR examples](../main/fhir-examples/ "FHIR Examples")
- [Click for Go examples.](../main/go-examples/ "Go Examples")
- [Click for Java examples.](../main/java-examples/ "Java Examples")
- [Click for Postman examples.](../main/postman-examples/ "Postman Examples")
- [Click for Python examples.](../main/python-examples/ "Python Examples")
- [Semantic search examples: query nodes and filters](doc/SEMANTIC-SEARCH.md)
- [Click for Swagger API documentation](https://api-evsrest.nci.nih.gov/swagger-ui/index.html)

## Automation scripts for examples

Each examples folder has a check script that runs its examples or tests against the API and refreshes the
captured output in that folder's `samples/` directory. Run them from the repo root with `make`:

| Command                | Runs                                                          |
|------------------------|---------------------------------------------------------------|
| `make pretest`         | Checks that the required software is installed and new enough |
| `make test`            | `make pretest`, then every `test-*` target below              |
| `make test-search-docs` | Checks role, hierarchy, and shared semantic-search examples without writing snapshots |
| `make test-postman`    | `postman-examples/postman.sh` (Postman collection via newman) |
| `make test-fhir`       | `fhir-examples/postman_fhir.sh R4` (FHIR collection via newman) |
| `make test-python`     | `python-examples/python_check.py` (pytest)                    |
| `make test-java`       | `java-examples/java_check.py` (Gradle/JUnit)                  |
| `make test-go`         | `go-examples/go_check.py` (go test)                           |
| `make test-typescript` | `typescript-examples/typescript_check.py` (Jest)              |
| `make test-curl`       | `curl-examples/curl_check.py`                                 |
| `make test-bash`       | `bash-examples/bash_check.py`                                 |
| `make scan`            | Trivy scan of the java/python/go/typescript example dependencies (HIGH/CRITICAL table; full report in `report.html`) |

Each check exits non-zero if anything fails, so `make test` stops at the first failing folder. Use
`make -k test` to run them all anyway. To test against another environment, set `API_URL` first (the
default is production):

```bash
export API_URL=https://api-evsrest.nci.nih.gov
```

`make test-search-docs` requires a deployment supporting semantic search with NCIt loaded.
Its checker accepts `API_URL` with or without `/api/v1`, and defaults to production
like the other runners. For a local deployment:

```bash
API_URL=http://localhost:8082 make test-search-docs
```

Requirements: run `make pretest` to see what is missing. In short: Python 3 (`python3` on `PATH`) with the
python-examples requirements, JDK 25, Go, Node.js 26, curl, jq, and newman for the Postman/FHIR collections.
Each folder's README has the details.

**[Back to top](#table-of-contents)**

## Use Cases

The following cases are used to demonstrate accessing the EVS REST API. Each of the
"Tutorials by language" provides specific details on how to implement them specifically
in the technology approach used by that tutorial. 

- Get terminologies
- Get concept by code (minimum information)
- Get concepts by list of codes (minimum information)
- Get concept by code (summary information)
- Get concept by code (full information)
- Get concept by code (custom include)
- Get concept part
- Get concept descendants
- Get all properties
- Get property by code (or label)
- Get qualifier values by code (or label)
- Get all roles
- Get role by code (or label)
- Get all associations
- Get association by code (or label)
- Get all term types
- Get all definition sources
- Get all synonym sources
- Get all synonym types
- Get synonym types by code
- Get all definition types
- Get definition types by code
- Find root concepts
- Get paths to/from root from a code
- Get paths to an ancestor from a code
- Get subtree for a code
- Find concepts by search term (use paging to get only first 5 results)
- Find concepts by search term (restrict by concept status)
- Find concepts by search term (restrict by definition source)
- Find concepts by search term (restrict by definition type)
- Find concepts by search term (restrict by synonym source and termgroup)
- Find concepts by search term (restrict by synonym type)
- Find concepts by search term (where term is a code)
- Find concepts by search term (using type=match)
- Find concepts by search term (using type=startsWith)
- Find concepts by search term (using type=phrase)
- Find concepts by search term (using type=fuzzy)
- Find concepts by search term (using type=AND)
- Find concepts by search term (using type=OR)
- Find concepts by search term (with highlights)
- Find concepts by property
- Find concepts by subset
- Find concepts by SPARQL code
- Find concepts based on associations query
- Get all subsets
- Get subset by code
- Get subset members by subset code
- Get all mapsets
- Get mapset by code
- Get maps by mapset code
- Get replacement concepts for an inactive concept code
- Get replacement concepts for a list of inactive concept codes
- Get SPARQL bindings from query

All of the tutorials use an environment variable for the API URL of the deployment:

- `export API_URL=https://api-evsrest.nci.nih.gov`

**[Back to top](#table-of-contents)**

## Resources

- [Frequently Asked Questions (FAQ)](../main/doc/FAQ.md)
- [Additional Documentation](../main/doc/)
- [For App Support from NCI](https://evsexplore.semantics.cancer.gov/evsexplore/contact)

**[Back to top](#table-of-contents)**

## Contributing

1. Fork it!
2. Create your feature branch: `git checkout -b my-new-feature`
3. Commit your changes: `git commit -am 'Add some feature'`
4. Push to the branch: `git push origin my-new-feature`
5. Submit a pull request

**[Back to top](#table-of-contents)**

## Current Contributors

- [Brian Carlsen](https://github.com/bcarlsenca)
- [Other Contributors](https://github.com/NCIEVS/evsrestapi-client-SDK/graphs/contributors)

**[Back to top](#table-of-contents)**

## License

See the included [`LICENSE`](LICENSE) file for details.

**[Back to top](#table-of-contents)**
