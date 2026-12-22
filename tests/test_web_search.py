import unittest
from unittest.mock import patch

from ddgs.exceptions import DDGSException, TimeoutException

from tools.web_search import search_web


class SearchWebTests(unittest.TestCase):
    @patch("tools.web_search.time.sleep")
    @patch("tools.web_search.DDGS")
    def test_retries_when_search_returns_no_results(
        self, ddgs_mock, sleep_mock
    ):
        ddgs = ddgs_mock.return_value.__enter__.return_value
        ddgs.text.side_effect = [
            DDGSException("No results found."),
            [{"title": "Title", "href": "https://example.com", "body": "Snippet"}],
        ]

        results = search_web("example query", max_results=1)

        self.assertEqual(
            results,
            [
                {
                    "title": "Title",
                    "url": "https://example.com",
                    "snippet": "Snippet",
                }
            ],
        )
        self.assertEqual(ddgs.text.call_count, 2)
        sleep_mock.assert_called_once_with(1)

    @patch("tools.web_search.time.sleep")
    @patch("tools.web_search.DDGS")
    def test_surfaces_failure_after_final_attempt(self, ddgs_mock, sleep_mock):
        ddgs = ddgs_mock.return_value.__enter__.return_value
        ddgs.text.side_effect = DDGSException("No results found.")

        with self.assertRaisesRegex(RuntimeError, "No results found"):
            search_web("example query")

        self.assertEqual(ddgs.text.call_count, 2)
        sleep_mock.assert_called_once_with(1)

    @patch("tools.web_search.time.sleep")
    @patch("tools.web_search.DDGS")
    def test_retries_when_search_times_out(self, ddgs_mock, sleep_mock):
        ddgs = ddgs_mock.return_value.__enter__.return_value
        ddgs.text.side_effect = [
            TimeoutException("search timed out"),
            [{"title": "Title", "href": "https://example.com", "body": "Snippet"}],
        ]

        results = search_web("example query", max_results=1)

        self.assertEqual(results[0]["url"], "https://example.com")
        self.assertEqual(ddgs.text.call_count, 2)
        sleep_mock.assert_called_once_with(1)


if __name__ == "__main__":
    unittest.main()
