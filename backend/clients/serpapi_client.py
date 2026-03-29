import logging

import httpx

from config import Settings

logger = logging.getLogger(__name__)

SERPAPI_BASE_URL = "https://serpapi.com/search"

_api_key: str | None = None


def _get_api_key() -> str:
    """Return the lazily-loaded SerpAPI key from settings."""
    global _api_key
    if _api_key is None:
        settings = Settings()
        _api_key = settings.serpapi_api_key
    return _api_key


class SerpAPIError(Exception):
    """Raised when a SerpAPI call fails."""


async def search(query: str) -> list[dict]:
    """Send a search query to SerpAPI and return organic results.

    Args:
        query: The search query string.

    Returns:
        A list of dicts representing organic search results.

    Raises:
        SerpAPIError: If the network request fails or SerpAPI returns an error.
    """
    api_key = _get_api_key()
    params = {
        "q": query,
        "api_key": api_key,
        "engine": "google",
    }
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(SERPAPI_BASE_URL, params=params, timeout=30.0)
            response.raise_for_status()
            data = response.json()
    except httpx.TimeoutException as exc:
        logger.error("SerpAPI request timed out: %s", exc)
        raise SerpAPIError(
            "Search service is temporarily unavailable. Please try again."
        ) from exc
    except httpx.HTTPStatusError as exc:
        logger.error(
            "SerpAPI returned status %s: %s", exc.response.status_code, exc.response.text
        )
        raise SerpAPIError(
            "Search service is temporarily unavailable. Please try again."
        ) from exc
    except httpx.RequestError as exc:
        logger.error("SerpAPI network error: %s", exc)
        raise SerpAPIError(
            "Search service is temporarily unavailable. Please try again."
        ) from exc

    if "error" in data:
        logger.error("SerpAPI returned an error: %s", data["error"])
        raise SerpAPIError(
            "Search service is temporarily unavailable. Please try again."
        )

    return data.get("organic_results", [])
