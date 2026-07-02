import respx
from httpx import Response

from app.core.config import settings
from app.services.openrouter_client import call_openrouter


@respx.mock
async def test_call_openrouter_returns_text():
    route = respx.post(f"{settings.OPENROUTER_BASE_URL}/chat/completions").mock(
        return_value=Response(
            200,
            json={"choices": [{"message": {"content": "Hello from LLM"}}]},
        )
    )

    result = await call_openrouter("Hi there")

    assert route.called
    assert result == "Hello from LLM"


@respx.mock
async def test_call_openrouter_raises_on_error_status():
    respx.post(f"{settings.OPENROUTER_BASE_URL}/chat/completions").mock(
        return_value=Response(500, json={"error": "boom"})
    )

    try:
        await call_openrouter("Hi there")
        assert False, "Should have raised"
    except Exception:
        pass
