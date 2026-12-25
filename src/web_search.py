#!/usr/bin/env python3
"""Small, dependency-free DuckDuckGo HTML search adapter for Quickshell."""

import html
import json
import sys
from html.parser import HTMLParser
from urllib.error import HTTPError, URLError
from urllib.parse import parse_qs, urlencode, urlparse
from urllib.request import Request, urlopen

SEARCH_URL = "https://lite.duckduckgo.com/lite/"
MAX_QUERY_LENGTH = 300
MAX_RESPONSE_BYTES = 1_000_000
RESULT_LIMIT = 5


class ResultParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.results = []
        self.active_class = None
        self.active_tag = None
        self.active_url = ""
        self.active_text = []
        self.pending_title = None

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        classes = set(attributes.get("class", "").split())
        if tag == "a" and ({"result__a", "result-link"} & classes):
            self.active_class = "title"
            self.active_tag = "a"
            self.active_url = attributes.get("href", "")
            self.active_text = []
        elif (tag == "a" and "result__snippet" in classes) or "result-snippet" in classes:
            self.active_class = "snippet"
            self.active_tag = tag
            self.active_text = []

    def handle_data(self, data):
        if self.active_class:
            self.active_text.append(data)

    def handle_endtag(self, tag):
        if tag != self.active_tag or not self.active_class:
            return
        text = " ".join(" ".join(self.active_text).split())
        if self.active_class == "title":
            self.pending_title = len(self.results)
            self.results.append(
                {"title": text, "url": self.active_url, "snippet": ""}
            )
        elif self.pending_title is not None:
            self.results[self.pending_title]["snippet"] = text
            self.pending_title = None
        self.active_class = None
        self.active_tag = None
        self.active_text = []


def normalize_result_url(url):
    """Unwrap DDG redirect links and accept only normal HTTPS result URLs."""
    parsed = urlparse(html.unescape(url))
    if parsed.hostname and parsed.hostname.endswith("duckduckgo.com"):
        target = parse_qs(parsed.query).get("uddg", [""])[0]
        parsed = urlparse(target)
    if parsed.scheme != "https" or not parsed.hostname:
        return ""
    if parsed.username or parsed.password:
        return ""
    return parsed.geturl()


def parse_results(document):
    parser = ResultParser()
    parser.feed(document)
    results = []
    seen = set()
    for result in parser.results:
        url = normalize_result_url(result["url"])
        title = result["title"].strip()
        if not url or not title or url in seen:
            continue
        seen.add(url)
        results.append(
            {
                "title": title[:300],
                "url": url[:2000],
                "snippet": result["snippet"][:1000],
            }
        )
        if len(results) == RESULT_LIMIT:
            break
    return results


def search(query):
    query = " ".join(query.split())[:MAX_QUERY_LENGTH]
    if not query:
        raise ValueError("La búsqueda está vacía.")

    request = Request(
        SEARCH_URL + "?" + urlencode({"q": query}),
        headers={"User-Agent": "Mozilla/5.0 (compatible; QuickshellSearch/1.0)"},
    )
    with urlopen(request, timeout=12) as response:
        if response.status != 200:
            raise RuntimeError(f"El buscador respondió HTTP {response.status}.")
        document = response.read(MAX_RESPONSE_BYTES + 1)
    if len(document) > MAX_RESPONSE_BYTES:
        raise RuntimeError("La respuesta del buscador es demasiado grande.")

    results = parse_results(document.decode("utf-8", errors="replace"))
    if not results:
        return {"results": [], "message": "No se encontraron resultados."}
    return {"results": results}


def main():
    try:
        query = sys.argv[1] if len(sys.argv) > 1 else ""
        print(json.dumps(search(query), ensure_ascii=False))
        return 0
    except (HTTPError, URLError, TimeoutError, ValueError, RuntimeError) as error:
        print(json.dumps({"error": str(error)}, ensure_ascii=False))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
