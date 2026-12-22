
import time

from ddgs import DDGS
from ddgs.exceptions import DDGSException, TimeoutException

_MAX_ATTEMPTS = 2
_RETRY_DELAY_SECONDS = 1


def search_web(query: str, max_results: int = 5) -> list[dict]:
    """Search the web and return research results."""
    for attempt in range(_MAX_ATTEMPTS):
        try:
            with DDGS() as ddgs:
                results = list(ddgs.text(query, max_results=max_results))

            return [
                {
                    "title": item.get("title", ""),
                    "url": item.get("href", ""),
                    "snippet": item.get("body", ""),
                }
                for item in results
            ]

        except Exception as exc:
            retryable = isinstance(exc, TimeoutException) or (
                isinstance(exc, DDGSException) and str(exc) == "No results found."
            )
            if not retryable or attempt == _MAX_ATTEMPTS - 1:
                raise RuntimeError(f"Web search failed: {exc}") from exc

            time.sleep(_RETRY_DELAY_SECONDS)