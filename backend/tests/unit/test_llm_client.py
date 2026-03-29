import json
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from clients.llm import LLMError, call_llm


@pytest.fixture
def mock_openai_client():
    """Create a mock AsyncOpenAI client and patch _get_client to return it."""
    client = MagicMock()
    client.chat.completions.create = AsyncMock()
    return client


def _make_response(content: str | None = '{"key": "value"}'):
    choice = MagicMock()
    choice.message.content = content
    response = MagicMock()
    response.choices = [choice]
    return response


@pytest.mark.asyncio
async def test_call_llm_returns_parsed_json(mock_openai_client):
    payload = {"profiles": [{"name": "Alice"}]}
    mock_openai_client.chat.completions.create.return_value = _make_response(json.dumps(payload))
    with patch("clients.llm._get_client", return_value=mock_openai_client):
        result = await call_llm("test prompt")
    assert result == payload


@pytest.mark.asyncio
async def test_call_llm_empty_response_raises(mock_openai_client):
    mock_openai_client.chat.completions.create.return_value = _make_response(None)
    with patch("clients.llm._get_client", return_value=mock_openai_client):
        with pytest.raises(LLMError, match="empty response"):
            await call_llm("test prompt")


@pytest.mark.asyncio
async def test_call_llm_invalid_json_raises(mock_openai_client):
    mock_openai_client.chat.completions.create.return_value = _make_response("not json at all")
    with patch("clients.llm._get_client", return_value=mock_openai_client):
        with pytest.raises(LLMError, match="invalid response"):
            await call_llm("test prompt")


@pytest.mark.asyncio
async def test_call_llm_connection_error_raises(mock_openai_client):
    from openai import APIConnectionError
    mock_openai_client.chat.completions.create.side_effect = APIConnectionError(request=MagicMock())
    with patch("clients.llm._get_client", return_value=mock_openai_client):
        with pytest.raises(LLMError, match="temporarily unavailable"):
            await call_llm("test prompt")


@pytest.mark.asyncio
async def test_call_llm_timeout_error_raises(mock_openai_client):
    from openai import APITimeoutError
    mock_openai_client.chat.completions.create.side_effect = APITimeoutError(request=MagicMock())
    with patch("clients.llm._get_client", return_value=mock_openai_client):
        with pytest.raises(LLMError, match="temporarily unavailable"):
            await call_llm("test prompt")


@pytest.mark.asyncio
async def test_call_llm_status_error_raises(mock_openai_client):
    from openai import APIStatusError
    resp = MagicMock()
    resp.status_code = 500
    mock_openai_client.chat.completions.create.side_effect = APIStatusError(
        message="Internal Server Error", response=resp, body=None
    )
    with patch("clients.llm._get_client", return_value=mock_openai_client):
        with pytest.raises(LLMError, match="temporarily unavailable"):
            await call_llm("test prompt")


@pytest.mark.asyncio
async def test_call_llm_passes_model_and_prompt(mock_openai_client):
    mock_openai_client.chat.completions.create.return_value = _make_response('{"ok": true}')
    with patch("clients.llm._get_client", return_value=mock_openai_client):
        await call_llm("my prompt", model="gpt-4o")
    mock_openai_client.chat.completions.create.assert_called_once()
    call_kwargs = mock_openai_client.chat.completions.create.call_args.kwargs
    assert call_kwargs["model"] == "gpt-4o"
    assert call_kwargs["messages"] == [{"role": "user", "content": "my prompt"}]
