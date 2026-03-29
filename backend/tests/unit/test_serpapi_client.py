from unittest.mock import patch, AsyncMock, MagicMock

import httpx
import pytest

from clients.serpapi_client import SerpAPIError, search


@pytest.fixture(autouse=True)
def _reset_api_key():
    """Reset the cached API key before each test."""
    import clients.serpapi_client as mod
    mod._api_key = None
    yield
    mod._api_key = None


@pytest.fixture
def mock_settings():
    with patch("clients.serpapi_client.Settings") as mock_cls:
        mock_cls.return_value.serpapi_api_key = "test-key"
        yield mock_cls


@pytest.mark.asyncio
async def test_search_returns_organic_results(mock_settings):
    organic = [{"title": "Result 1", "link": "https://example.com"}]
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {"organic_results": organic}
    mock_response.raise_for_status = MagicMock()

    with patch("clients.serpapi_client.httpx.AsyncClient") as mock_client_cls:
        mock_client = AsyncMock()
        mock_client.get.return_value = mock_response
        mock_client.__aenter__ = AsyncMock(return_value=mock_client)
        mock_client.__aexit__ = AsyncMock(return_value=False)
        mock_client_cls.return_value = mock_client

        result = await search("women tech speakers AI")

    assert result == organic
    mock_client.get.assert_called_once()
    call_kwargs = mock_client.get.call_args
    assert call_kwargs[1]["params"]["q"] == "women tech speakers AI"
    assert call_kwargs[1]["params"]["engine"] == "google"
    assert call_kwargs[1]["params"]["api_key"] == "test-key"


@pytest.mark.asyncio
async def test_search_returns_empty_list_when_no_organic_results(mock_settings):
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {"search_metadata": {}}
    mock_response.raise_for_status = MagicMock()

    with patch("clients.serpapi_client.httpx.AsyncClient") as mock_client_cls:
        mock_client = AsyncMock()
        mock_client.get.return_value = mock_response
        mock_client.__aenter__ = AsyncMock(return_value=mock_client)
        mock_client.__aexit__ = AsyncMock(return_value=False)
        mock_client_cls.return_value = mock_client

        result = await search("obscure query")

    assert result == []


@pytest.mark.asyncio
async def test_search_raises_on_timeout(mock_settings):
    with patch("clients.serpapi_client.httpx.AsyncClient") as mock_client_cls:
        mock_client = AsyncMock()
        mock_client.get.side_effect = httpx.ReadTimeout("timed out")
        mock_client.__aenter__ = AsyncMock(return_value=mock_client)
        mock_client.__aexit__ = AsyncMock(return_value=False)
        mock_client_cls.return_value = mock_client

        with pytest.raises(SerpAPIError, match="temporarily unavailable"):
            await search("test query")


@pytest.mark.asyncio
async def test_search_raises_on_http_status_error(mock_settings):
    mock_response = MagicMock()
    mock_response.status_code = 429
    mock_response.text = "Rate limit exceeded"

    with patch("clients.serpapi_client.httpx.AsyncClient") as mock_client_cls:
        mock_client = AsyncMock()
        mock_client.get.return_value = mock_response
        mock_response.raise_for_status.side_effect = httpx.HTTPStatusError(
            "429", request=MagicMock(), response=mock_response
        )
        mock_client.__aenter__ = AsyncMock(return_value=mock_client)
        mock_client.__aexit__ = AsyncMock(return_value=False)
        mock_client_cls.return_value = mock_client

        with pytest.raises(SerpAPIError, match="temporarily unavailable"):
            await search("test query")


@pytest.mark.asyncio
async def test_search_raises_on_network_error(mock_settings):
    with patch("clients.serpapi_client.httpx.AsyncClient") as mock_client_cls:
        mock_client = AsyncMock()
        mock_client.get.side_effect = httpx.ConnectError("connection refused")
        mock_client.__aenter__ = AsyncMock(return_value=mock_client)
        mock_client.__aexit__ = AsyncMock(return_value=False)
        mock_client_cls.return_value = mock_client

        with pytest.raises(SerpAPIError, match="temporarily unavailable"):
            await search("test query")


@pytest.mark.asyncio
async def test_search_raises_on_api_error_in_response(mock_settings):
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {"error": "Invalid API key"}
    mock_response.raise_for_status = MagicMock()

    with patch("clients.serpapi_client.httpx.AsyncClient") as mock_client_cls:
        mock_client = AsyncMock()
        mock_client.get.return_value = mock_response
        mock_client.__aenter__ = AsyncMock(return_value=mock_client)
        mock_client.__aexit__ = AsyncMock(return_value=False)
        mock_client_cls.return_value = mock_client

        with pytest.raises(SerpAPIError, match="temporarily unavailable"):
            await search("test query")
