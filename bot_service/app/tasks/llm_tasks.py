import logging

import httpx

from app.core.config import settings
from app.infra.celery_app import celery_app

logger = logging.getLogger(__name__)


def _call_openrouter_sync(prompt: str) -> str:
    headers = {
        "Authorization": f"Bearer {settings.OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
        "HTTP-Referer": settings.OPENROUTER_SITE_URL,
        "X-Title": settings.OPENROUTER_APP_NAME,
    }
    payload = {
        "model": settings.OPENROUTER_MODEL,
        "messages": [{"role": "user", "content": prompt}],
    }
    with httpx.Client(timeout=60.0) as client:
        resp = client.post(
            f"{settings.OPENROUTER_BASE_URL}/chat/completions",
            headers=headers,
            json=payload,
        )
        if resp.status_code != 200:
            logger.error("OpenRouter %s: %s", resp.status_code, resp.text)
            resp.raise_for_status()
        data = resp.json()
        return data["choices"][0]["message"]["content"]


def _send_telegram_message(chat_id: int, text: str):
    url = f"https://api.telegram.org/bot{settings.TELEGRAM_BOT_TOKEN}/sendMessage"
    payload = {"chat_id": chat_id, "text": text}
    with httpx.Client(timeout=15.0) as client:
        resp = client.post(url, json=payload)
        if resp.status_code != 200:
            logger.error("Telegram send failed %s: %s", resp.status_code, resp.text)


@celery_app.task(name="app.tasks.llm_tasks.llm_request", bind=True, max_retries=2)
def llm_request(self, tg_chat_id: int, prompt: str) -> str:
    try:
        response_text = _call_openrouter_sync(prompt)
        _send_telegram_message(tg_chat_id, response_text)
        return response_text
    except Exception as exc:
        logger.error("LLM request failed: %s", exc)
        try:
            _send_telegram_message(tg_chat_id, "Произошла ошибка при обработке запроса. Попробуйте позже.")
        except Exception:
            pass
        raise self.retry(exc=exc, countdown=5)
