"""Run the semantic-search documentation examples without writing response files."""

import json
import os
from pathlib import Path
import re
import shlex
import subprocess
import sys
from dataclasses import dataclass
from urllib.parse import parse_qs, urlsplit


DOC_DIRECTORY = Path(__file__).resolve().parent
EXAMPLE_PAGES = (
    DOC_DIRECTORY / "search/ROLES.md",
    DOC_DIRECTORY / "search/HIERARCHY.md",
    DOC_DIRECTORY / "SHARED-BEHAVIOR.md",
)
FENCE_PATTERN = re.compile(r"^```bash\n(.*?)^```", re.MULTILINE | re.DOTALL)
EXPECTATION_PATTERN = re.compile(r"<!-- search-check: (.*?) -->", re.DOTALL)


@dataclass(frozen=True)
class Example:
    name: str
    command: str
    expected: dict


def get_example(page, section):
    heading = section.splitlines()[0]
    commands = [match.group(1).strip() for match in FENCE_PATTERN.finditer(section)]
    commands = [command for command in commands if command.startswith("curl ")]
    if not commands:
        return None

    expectations = EXPECTATION_PATTERN.findall(section)
    if len(commands) != 1 or len(expectations) != 1:
        raise ValueError(f"{page.name}: {heading}: expected one curl and one search-check comment")

    expected = json.loads(expectations[0])
    if not isinstance(expected, dict) or expected.get("status") not in (200, 400):
        raise ValueError(f"{page.name}: {heading}: expected status must be 200 or 400")

    allowed_keys = {"status", "minTotal", "total", "errorContains"}
    if set(expected) - allowed_keys:
        raise ValueError(f"{page.name}: {heading}: unknown search-check constraint")

    return Example(f"{page.name}: {heading}", commands[0], expected)


def get_examples(page):
    sections = re.split(r"^## ", page.read_text(encoding="utf-8"), flags=re.MULTILINE)
    examples = [get_example(page, section) for section in sections[1:]]
    examples = [example for example in examples if example is not None]
    if not examples:
        raise ValueError(f"{page.name}: no curl examples found")

    return examples


def get_arguments(example, api_url):
    # Tokenize before substituting so URL values cannot become shell instructions.
    arguments = shlex.split(example.command.replace("\\\n", ""))
    arguments = [argument.replace("${API_URL}", api_url).replace("$API_URL", api_url)
                 for argument in arguments]
    return arguments + ["--no-include", "--connect-timeout", "10", "--max-time", "30",
                        "--write-out", "\n%{http_code}"]


def get_response(arguments):
    result = subprocess.run(arguments, capture_output=True, text=True, timeout=35, check=False)
    if result.returncode:
        raise ValueError(f"curl failed ({result.returncode}): {result.stderr.strip()}")

    body, separator, status = result.stdout.rpartition("\n")
    if not separator or not status.isdigit():
        raise ValueError("curl did not return an HTTP status")

    response = json.loads(body)
    if not isinstance(response, dict):
        raise ValueError("expected a JSON response object")

    return int(status), response


def get_search_url(arguments):
    urls = [argument for argument in arguments if argument.startswith(("http://", "https://"))]
    if len(urls) != 1:
        raise ValueError("expected exactly one request URL")

    return urlsplit(urls[0])


def validate_concept(concept):
    if not isinstance(concept, dict) or not concept.get("code") or not concept.get("name"):
        raise ValueError("expected each concept to have a code and name")


def validate_search_response(response, expected, arguments):
    total = response.get("total")
    if type(total) is not int or total < 0:
        raise ValueError("expected a nonnegative integer total")

    if total < expected.get("minTotal", 0):
        raise ValueError(f"expected at least {expected['minTotal']} matches, got {total}")

    if "total" in expected and total != expected["total"]:
        raise ValueError(f"expected {expected['total']} matches, got {total}")

    query = parse_qs(get_search_url(arguments).query)
    offset = int(query.get("fromRecord", [0])[0])
    page_size = int(query.get("pageSize", [10])[0])
    concepts = response.get("concepts", [])
    if not isinstance(concepts, list):
        raise ValueError("expected concepts to be a list when present")

    expected_size = min(page_size, max(0, total - offset))
    if len(concepts) != expected_size:
        raise ValueError(f"expected {expected_size} concepts on this page, got {len(concepts)}")

    for concept in concepts:
        validate_concept(concept)


def validate_response(example, status, response, arguments):
    expected = example.expected
    if status != expected["status"]:
        raise ValueError(f"expected HTTP {expected['status']}, got {status}")

    if status == 200:
        validate_search_response(response, expected, arguments)
        return

    message = response.get("message")
    if not isinstance(message, str) or not message.strip():
        raise ValueError("expected a validation error message")

    if expected.get("errorContains", "") not in message:
        raise ValueError(f"expected validation message containing {expected['errorContains']!r}")


def run_example(example, api_url):
    try:
        arguments = get_arguments(example, api_url)
        status, response = get_response(arguments)
        validate_response(example, status, response, arguments)
    except (ValueError, OSError, subprocess.TimeoutExpired) as error:
        print(f"FAIL {example.name}: {error}", file=sys.stderr)
        return False

    print(f"PASS {example.name}")
    return True


def get_api_url():
    api_url = (os.environ.get("API_URL") or "https://api-evsrest.nci.nih.gov").strip().rstrip("/")
    url = urlsplit(api_url)
    if url.scheme not in ("http", "https") or not url.netloc or url.query or url.fragment:
        raise ValueError("Set API_URL to an HTTP(S) semantic-search deployment URL.")

    if api_url.endswith("/api/v1"):
        return api_url

    return api_url + "/api/v1"


def main():
    try:
        api_url = get_api_url()
        examples = [example for page in EXAMPLE_PAGES for example in get_examples(page)]
    except (ValueError, OSError) as error:
        print(f"Cannot configure documentation checks: {error}", file=sys.stderr)
        return 1

    outcomes = [run_example(example, api_url) for example in examples]
    failures = outcomes.count(False)
    print(f"Search documentation: {len(outcomes) - failures} passed, {failures} failed")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
