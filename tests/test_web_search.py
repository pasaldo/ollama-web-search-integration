import importlib.util
import unittest
from pathlib import Path


MODULE_PATH = Path(__file__).parents[1] / "src" / "web_search.py"
SPEC = importlib.util.spec_from_file_location("web_search", MODULE_PATH)
web_search = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(web_search)


class ParseResultsTests(unittest.TestCase):
    def test_returns_title_url_and_snippet_from_search_results(self):
        html = """
        <div class="result">
          <a class="result__a" href="https://example.org/page">Example title</a>
          <a class="result__snippet">Useful summary</a>
        </div>
        """

        self.assertEqual(
            web_search.parse_results(html),
            [
                {
                    "title": "Example title",
                    "url": "https://example.org/page",
                    "snippet": "Useful summary",
                }
            ],
        )

    def test_ignores_non_https_and_duplicate_links(self):
        html = """
        <a class="result__a" href="http://example.org/">HTTP result</a>
        <a class="result__a" href="https://example.org/">First title</a>
        <a class="result__a" href="https://example.org/">Duplicate title</a>
        """

        results = web_search.parse_results(html)

        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]["title"], "First title")

    def test_parses_duckduckgo_lite_result_markup_and_redirect_links(self):
        html = """
        <a class='result-link'
           href='//duckduckgo.com/l/?uddg=https%3A%2F%2Fexample.org%2Fnews&amp;rut=x'>
          New result
        </a>
        <td class='result-snippet'>A useful summary</td>
        """

        self.assertEqual(
            web_search.parse_results(html),
            [
                {
                    "title": "New result",
                    "url": "https://example.org/news",
                    "snippet": "A useful summary",
                }
            ],
        )


if __name__ == "__main__":
    unittest.main()
