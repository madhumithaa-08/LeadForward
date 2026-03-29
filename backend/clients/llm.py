import json
import logging

from openai import AsyncOpenAI, APIConnectionError, APIStatusError, APITimeoutError

from config import Settings

logger = logging.getLogger(__name__)

_client: AsyncOpenAI | None = None


def _get_client() -> AsyncOpenAI:
    """Return a lazily-initialized AsyncOpenAI client."""
    global _client
    if _client is None:
        settings = Settings()
        kwargs: dict = {"api_key": settings.openai_api_key}
        if settings.llm_base_url:
            kwargs["base_url"] = settings.llm_base_url
        _client = AsyncOpenAI(**kwargs)
    return _client


class LLMError(Exception):
    """Raised when the LLM API call fails."""


async def call_llm(prompt: str, model: str | None = None) -> dict:
    """Send a prompt to the LLM API and return the parsed JSON response.

    Args:
        prompt: The prompt string to send to the LLM.
        model: The model to use. Defaults to config's llm_model setting.

    Returns:
        Parsed JSON response as a Python dict.

    Raises:
        LLMError: If the API call fails or the response cannot be parsed as JSON.
    """
    try:
        client = _get_client()
        if model is None:
            model = Settings().llm_model
        response = await client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": prompt}],
            response_format={"type": "json_object"},
        )
        content = response.choices[0].message.content
        if content is None:
            raise LLMError("LLM returned an empty response.")
        return json.loads(content)
    except (APIConnectionError, APITimeoutError) as exc:
        logger.error("LLM API connection error: %s", exc)
        raise LLMError("AI service is temporarily unavailable. Please try again.") from exc
    except APIStatusError as exc:
        logger.error("LLM API status error %s: %s", exc.status_code, exc.message)
        raise LLMError("AI service is temporarily unavailable. Please try again.") from exc
    except json.JSONDecodeError as exc:
        logger.error("Failed to parse LLM response as JSON: %s", exc)
        raise LLMError("AI service returned an invalid response.") from exc
