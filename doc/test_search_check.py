import json
import os
from pathlib import Path
import subprocess
import unittest
from unittest.mock import patch

import search_check


class SearchDocumentationCheckTests(unittest.TestCase):
    def setUp(self):
        self.arguments = ["curl", "https://example.test/api/v1/concept/ncit/search?pageSize=1"]
        self.example = search_check.Example("matching query", "curl $API_URL/concept/ncit/search",
                                            {"status": 200, "minTotal": 1})

    def test_documented_examples_have_expectations(self):
        examples = [example for page in search_check.EXAMPLE_PAGES
                    for example in search_check.get_examples(page)]
        self.assertEqual(51, len(examples))

    @patch.dict(os.environ, {}, clear=True)
    def test_unset_api_url_defaults_to_production_api(self):
        self.assertEqual("https://api-evsrest.nci.nih.gov/api/v1", search_check.get_api_url())

    @patch.dict(os.environ, {"API_URL": "http://localhost:8082/"})
    def test_server_url_adds_api_path(self):
        self.assertEqual("http://localhost:8082/api/v1", search_check.get_api_url())

    @patch.dict(os.environ, {"API_URL": " http://localhost:8082/api/v1/ "})
    def test_api_url_preserves_existing_api_path(self):
        self.assertEqual("http://localhost:8082/api/v1", search_check.get_api_url())

    @patch.dict(os.environ, {"API_URL": "http://localhost:8082/evsrestapi"})
    def test_server_context_path_is_preserved(self):
        self.assertEqual("http://localhost:8082/evsrestapi/api/v1", search_check.get_api_url())

    @patch.dict(os.environ, {"API_URL": "http://localhost:8082?unexpected=query"})
    def test_api_url_with_query_raises_error(self):
        with self.assertRaisesRegex(ValueError, "deployment URL"):
            search_check.get_api_url()

    def test_unannotated_curl_raises_error(self):
        section = 'Example\n\n```bash\ncurl "$API_URL/search"\n```\n'
        with self.assertRaisesRegex(ValueError, "search-check"):
            search_check.get_example(Path("ROLES.md"), section)

    def test_multiline_request_preserves_json_and_substitutes_url(self):
        example = search_check.Example("request", '''curl --include \\
  --data '{"target": "two words"}' \\
  "$API_URL/concept/ncit/search"''', {"status": 200})
        arguments = search_check.get_arguments(example, "https://example.test/api/v1")
        self.assertEqual('{"target": "two words"}', arguments[arguments.index("--data") + 1])
        self.assertIn("https://example.test/api/v1/concept/ncit/search", arguments)

    def test_matching_query_with_empty_results_raises_error(self):
        with self.assertRaisesRegex(ValueError, "at least 1"):
            search_check.validate_response(self.example, 200, {"total": 0}, self.arguments)

    def test_matching_query_with_populated_page_passes(self):
        response = {"total": 25, "concepts": [{"code": "C18336", "name": "RAB8A Gene"}]}
        search_check.validate_response(self.example, 200, response, self.arguments)

    def test_matching_query_with_missing_page_raises_error(self):
        with self.assertRaisesRegex(ValueError, "expected 1 concepts"):
            search_check.validate_response(self.example, 200, {"total": 25}, self.arguments)

    def test_intentional_empty_query_passes_without_concepts_field(self):
        example = search_check.Example("no match", "", {"status": 200, "total": 0})
        search_check.validate_response(example, 200, {"total": 0}, self.arguments)

    def test_intentional_empty_query_with_matches_raises_error(self):
        example = search_check.Example("no match", "", {"status": 200, "total": 0})
        with self.assertRaisesRegex(ValueError, "expected 0 matches"):
            search_check.validate_response(example, 200, {"total": 1}, self.arguments)

    def test_offset_beyond_total_passes_with_empty_page(self):
        arguments = ["curl", "https://example.test/search?fromRecord=299995&pageSize=5"]
        search_check.validate_response(self.example, 200, {"total": 25}, arguments)

    def test_validation_error_with_expected_message_passes(self):
        example = search_check.Example("invalid role", "", {"status": 400, "errorContains": "role"})
        search_check.validate_response(example, 400, {"message": "role: must not be null"}, [])

    def test_validation_error_with_unrelated_message_raises_error(self):
        example = search_check.Example("invalid role", "", {"status": 400, "errorContains": "role"})
        with self.assertRaisesRegex(ValueError, "validation message"):
            search_check.validate_response(example, 400, {"message": "wrong endpoint"}, [])

    def test_unexpected_http_status_raises_error(self):
        with self.assertRaisesRegex(ValueError, "expected HTTP 200, got 500"):
            search_check.validate_response(self.example, 500, {"message": "error"}, self.arguments)

    @patch("search_check.subprocess.run")
    def test_non_json_response_raises_error(self, run):
        run.return_value = subprocess.CompletedProcess([], 0, "<html>error</html>\n200", "")
        with self.assertRaises(json.JSONDecodeError):
            search_check.get_response(self.arguments)

    @patch("search_check.subprocess.run")
    def test_curl_transport_failure_raises_error(self, run):
        run.return_value = subprocess.CompletedProcess([], 7, "\n000", "connection refused")
        with self.assertRaisesRegex(ValueError, "curl failed"):
            search_check.get_response(self.arguments)

    @patch("search_check.subprocess.run")
    def test_http_status_is_separate_from_json_body(self, run):
        run.return_value = subprocess.CompletedProcess([], 0, '{"total": 0}\n200', "")
        self.assertEqual((200, {"total": 0}), search_check.get_response(self.arguments))


if __name__ == "__main__":
    unittest.main()
