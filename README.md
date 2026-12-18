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

A set of convenience scripts is provided in some of the example directories to help you run the example collections/tests and capture outputs quickly. These scripts are optional helpers and use the examples' local files and tooling.

For Python-based helper scripts in this repository, the documentation assumes a `python3` command is available on your machine.

- On macOS, install Python 3 and verify it with `python3 --version`.
- On Windows, install Python 3 and make sure the install adds Python to `PATH` so `python3 --version` works in your terminal.

- `postman-examples/postman.sh` — Runs the Postman collection via Newman. Example:
	```bash
	cd postman-examples
	./postman.sh
	```
- `fhir-examples/postman_fhir.sh` — Runs the FHIR collections (R4 or R5) via Newman. Example:
	```bash
	cd fhir-examples
	./postman_fhir.sh R4
	```
	You can override the API URL used by these Postman scripts by setting the `API_URL` environment variable before running them.
- `python-examples/python_check.py` — Scans `python-examples/README.md` for backticked pytest commands and runs them using your Python environment. Example:
	```bash
	cd python-examples
	python3 python_check.py
	```
- `java-examples/java_check.py` — Scans `java-examples/README.md` for `./gradlew` commands, executes them, and writes captured outputs to the `samples/` folder. Example:
	```bash
	cd java-examples
	python3 java_check.py
	```
- `sdk_check.py` — Runs the Java, Go, Python, and TypeScript SDK check scripts in sequence, then reports how many tests worked or did not work in each SDK and lists any failing commands. Example:
	```bash
	python3 sdk_check.py
	```
- `make test-search-docs` — Runs the documented semantic-search examples and checks their expected HTTP status and result behavior without writing response snapshots. Set `API_URL` to a deployment supporting semantic search with NCIt loaded, including `/api/v1`. This target also runs as part of `make test`. Example:
	```bash
	API_URL=http://localhost:8082/api/v1 make test-search-docs
	```

Requirements: `newman` (npm) for Postman scripts; Python 3 with `python3` on `PATH` plus `pytest` for the Python helper; Java (JDK) and a working `./gradlew` (Gradle wrapper) for the Java helper.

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

- API_URL=<https://api-evsrest.nci.nih.gov/api/v1/>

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
