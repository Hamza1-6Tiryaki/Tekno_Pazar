from __future__ import annotations

import logging
import os
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Mapping, Sequence

from dotenv import load_dotenv
from google import genai
from google.genai import types

from order_lookup import DEFAULT_ORDERS_PATH, lookup_orders
from prompt import (
    DEFAULT_HISTORY_WINDOW,
    DEFAULT_KB_PATH,
    SYSTEM_PROMPT,
    build_user_message_with_context,
    load_knowledge_base,
    trim_history,
)

ENV_PATH = Path(__file__).resolve().parent / ".env"
load_dotenv(dotenv_path=ENV_PATH, override=True)
logger = logging.getLogger(__name__)


class AssistantError(Exception):
    """Asistan hatalarının kullanıcıya gösterilebilir temel sınıfı."""


class EmptyMessageError(AssistantError):
    def __init__(self) -> None:
        super().__init__("Lütfen önce mesajınızı yazın.")


class MissingApiKeyError(AssistantError):
    def __init__(self) -> None:
        super().__init__(
            "GEMINI_API_KEY ayarlı değil. Lütfen `.env` dosyasına geçerli API anahtarınızı ekleyin."
        )


class InvalidApiKeyError(AssistantError):
    def __init__(self) -> None:
        super().__init__(
            "API anahtarı doğrulanamadı. Lütfen `.env` dosyasındaki GEMINI_API_KEY değerini kontrol edin."
        )


class QuotaExceededError(AssistantError):
    def __init__(self) -> None:
        super().__init__(
            "Asistan şu anda kullanım kotasına/yoğunluğa ulaştı. Lütfen biraz sonra tekrar deneyin."
        )


class ApiConnectionError(AssistantError):
    def __init__(self) -> None:
        super().__init__(
            "Asistan hizmetine şu anda ulaşılamıyor. İnternet bağlantınızı kontrol edip tekrar deneyin."
        )


class EmptyResponseError(AssistantError):
    def __init__(self) -> None:
        super().__init__("Asistan yanıt oluşturamadı. Lütfen sorunuzu yeniden deneyin.")


class DataLoadError(AssistantError):
    def __init__(self) -> None:
        super().__init__("Gerekli destek veya sipariş bilgileri şu anda yüklenemiyor.")


DEFAULT_MODEL = "gemini-4-hydrogen"
DEFAULT_FALLBACK_MODELS = (
    "gemini-3.8-flash",
    "gemini-3.5-flash-lite",
    "gemini-3.6-flash",
)
DEFAULT_TIMEOUT_MS = 35_000


@dataclass
class AssistantReply:
    text: str
    matched_orders: list[str]
    order_context: str | None
    model_used: str = DEFAULT_MODEL


def _parse_fallback_models(primary_model: str) -> list[str]:
    env_val = os.getenv("GEMINI_FALLBACK_MODELS")
    candidates = (
        [m.strip() for m in env_val.split(",") if m.strip()]
        if env_val
        else list(DEFAULT_FALLBACK_MODELS)
    )
    result: list[str] = []
    for candidate in candidates:
        if candidate != primary_model and candidate not in result:
            result.append(candidate)
    return result


class TeknoPazarAssistant:
    def __init__(
        self,
        api_key: str | None = None,
        model: str | None = None,
        kb_path: str | Path = DEFAULT_KB_PATH,
        orders_path: str | Path = DEFAULT_ORDERS_PATH,
        system_prompt: str = SYSTEM_PROMPT,
        temperature: float = 0.2,
        history_window: int = DEFAULT_HISTORY_WINDOW,
        client: Any = None,
        fallback_models: Sequence[str] | None = None,
    ) -> None:
        self.model = model or os.getenv("GEMINI_MODEL") or DEFAULT_MODEL
        self.kb_path = Path(kb_path)
        self.orders_path = Path(orders_path)
        self.system_prompt = system_prompt
        self.temperature = temperature
        self.history_window = history_window

        if fallback_models is not None:
            self.fallback_models = [
                m for m in fallback_models if m and m != self.model
            ]
        elif client is not None:
            self.fallback_models = []
        else:
            self.fallback_models = _parse_fallback_models(self.model)

        if client is not None:
            self.client = client
        else:
            key = api_key or os.getenv("GEMINI_API_KEY")
            if not key or not key.strip():
                raise MissingApiKeyError()
            try:
                self.client = genai.Client(
                    api_key=key.strip(),
                    http_options=types.HttpOptions(timeout=DEFAULT_TIMEOUT_MS),
                )
            except Exception as exc:
                logger.warning("Gemini istemci oluşturma hatası: %s", type(exc).__name__)
                if _is_invalid_key(exc):
                    raise InvalidApiKeyError() from exc
                raise ApiConnectionError() from exc

    def ask(
        self,
        user_message: str,
        history: Sequence[Mapping[str, str]] | None = None,
    ) -> AssistantReply:
        if not isinstance(user_message, str) or not user_message.strip():
            raise EmptyMessageError()

        try:
            knowledge_base = load_knowledge_base(self.kb_path)
            matched_orders, order_context = lookup_orders(
                user_message, self.orders_path
            )
        except Exception as exc:
            raise DataLoadError() from exc

        contents: list[dict[str, Any]] = []
        for item in trim_history(history or [], self.history_window):
            role = item.get("role")
            text = item.get("content", "")
            if role in ("user", "model"):
                contents.append({"role": role, "parts": [{"text": text}]})
            elif role == "assistant":
                contents.append({"role": "model", "parts": [{"text": text}]})

        enriched_user_message = build_user_message_with_context(
            user_message, knowledge_base, order_context
        )
        contents.append(
            {
                "role": "user",
                "parts": [{"text": enriched_user_message}],
            }
        )

        models_to_try = [self.model, *self.fallback_models]
        last_quota_exc: Exception | None = None

        for model_idx, candidate_model in enumerate(models_to_try):
            config = _build_generation_config(
                candidate_model=candidate_model,
                system_prompt=self.system_prompt,
                temperature=self.temperature,
            )
            max_attempts = 2 if (model_idx == 0 and not self.fallback_models) else 1
            for attempt in range(max_attempts):
                try:
                    response = self.client.models.generate_content(
                        model=candidate_model, contents=contents, config=config
                    )
                    answer = getattr(response, "text", None)
                    if not isinstance(answer, str) or not answer.strip():
                        raise EmptyResponseError()
                    return AssistantReply(
                        answer.strip(),
                        matched_orders,
                        order_context,
                        model_used=candidate_model,
                    )
                except EmptyResponseError:
                    raise
                except Exception as exc:
                    logger.warning(
                        "Model '%s' çağrısı başarısız (%s): %s",
                        candidate_model,
                        type(exc).__name__,
                        str(exc)[:180],
                    )
                    if _is_quota_error(exc):
                        last_quota_exc = exc
                        if attempt == 0 and max_attempts > 1:
                            time.sleep(1.5)
                            continue
                        break
                    if _is_invalid_key(exc):
                        raise InvalidApiKeyError() from exc
                    if model_idx < len(models_to_try) - 1 and _is_transient_or_model_error(exc):
                        break
                    raise ApiConnectionError() from exc

        if last_quota_exc is not None:
            raise QuotaExceededError() from last_quota_exc
        raise QuotaExceededError()


def _build_generation_config(
    candidate_model: str,
    system_prompt: str,
    temperature: float,
) -> types.GenerateContentConfig:
    kwargs: dict[str, Any] = {
        "system_instruction": system_prompt,
        "temperature": temperature,
    }
    if candidate_model.lower().startswith("gemini-4-"):
        kwargs["thinking_config"] = types.ThinkingConfig(thinking_level="LOW")
    return types.GenerateContentConfig(**kwargs)


def _is_transient_or_model_error(exc: Exception) -> bool:
    if isinstance(exc, TimeoutError):
        return True
    text = _error_text(exc)
    return any(
        token in text
        for token in (
            "503",
            "500",
            "504",
            "UNAVAILABLE",
            "NOT_FOUND",
            "TIMEOUT",
            "DEADLINE",
        )
    )


def _error_text(exc: Exception) -> str:
    return f"{type(exc).__name__} {exc}".upper()


def _is_quota_error(exc: Exception) -> bool:
    text = _error_text(exc)
    return "429" in text or "QUOTA" in text or "RESOURCE_EXHAUSTED" in text


def _is_invalid_key(exc: Exception) -> bool:
    text = _error_text(exc)
    return (
        "401" in text
        or "403" in text
        or "API_KEY_INVALID" in text
        or "INVALID API KEY" in text
        or "UNAUTHENTICATED" in text
    )


def get_assistant_config_status() -> tuple[bool, str]:
    key = os.getenv("GEMINI_API_KEY")
    model = os.getenv("GEMINI_MODEL") or DEFAULT_MODEL
    if not key or not key.strip():
        return False, f"API anahtarı ayarlı değil (model: {model})"
    return True, f"Bağlantı hazır (model: {model})"
