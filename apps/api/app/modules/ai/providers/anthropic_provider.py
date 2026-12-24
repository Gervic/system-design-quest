"""Anthropic Claude adapter for content generation. The only module that imports the vendor SDK.

Uses the Messages API with structured output (`output_config.format` = JSON Schema). Written against
`anthropic==0.125.0`; first live call (claude-haiku-5-5) found the `oneOf` rejection handled by `provider_schema`; re-check it against the
current documentation when changing the SDK version or model."""
from typing import Optional

from app.core.config import settings
from app.modules.ai.providers.content_base import ContentProviderError, GenerationRequest, GenerationResult


def provider_schema(schema):
    """Structured output accepts `anyOf` but rejects `oneOf` (verified live: 400 "Schema type 'oneOf' is not
    supported"). The content blocks are told apart by a `type` const, so the variants are mutually exclusive and
    `anyOf` is equivalent here. The canonical schema is untouched; the response is still validated by Pydantic."""
    if isinstance(schema, dict):
        return {("anyOf" if k == "oneOf" else k): provider_schema(v) for k, v in schema.items()}
    if isinstance(schema, list):
        return [provider_schema(v) for v in schema]
    return schema


class AnthropicContentProvider:
    name = "anthropic"

    def __init__(self, client=None):
        self._client = client  # injectable for tests

    def _get_client(self):
        if self._client is None:
            if not settings.ANTHROPIC_API_KEY:
                raise ContentProviderError("credentials_missing")
            import anthropic

            # Retries are handled by the service (bounded, with backoff), so the SDK does not retry on its own.
            self._client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY, max_retries=0)
        return self._client

    def generate(self, request: GenerationRequest) -> GenerationResult:
        import anthropic

        client = self._get_client()
        try:
            message = client.messages.create(
                model=settings.ANTHROPIC_MODEL,
                max_tokens=request.max_tokens,
                system=request.system,
                messages=[{"role": "user", "content": request.user}],
                output_config={"format": {"type": "json_schema", "schema": provider_schema(request.schema)}},
                timeout=request.timeout_seconds,
            )
        except anthropic.RateLimitError:
            raise ContentProviderError("rate_limited")
        except anthropic.APITimeoutError:
            raise ContentProviderError("timeout")
        except (anthropic.AuthenticationError, anthropic.PermissionDeniedError):
            raise ContentProviderError("credentials_rejected")
        except anthropic.BadRequestError:
            raise ContentProviderError("invalid_request")
        except (anthropic.APIConnectionError, anthropic.InternalServerError, anthropic.OverloadedError, anthropic.ServiceUnavailableError):
            raise ContentProviderError("unavailable")
        except anthropic.APIError:
            raise ContentProviderError("provider_error")

        stop: Optional[str] = getattr(message, "stop_reason", None)
        if stop == "refusal":
            raise ContentProviderError("refusal")
        if stop in ("max_tokens", "model_context_window_exceeded"):
            raise ContentProviderError("incomplete_output")
        text = "".join(getattr(b, "text", "") for b in getattr(message, "content", []) if getattr(b, "type", None) == "text")
        if not text.strip():
            raise ContentProviderError("empty_output")
        usage = getattr(message, "usage", None)
        return GenerationResult(
            text=text, model=getattr(message, "model", None) or settings.ANTHROPIC_MODEL,
            input_tokens=getattr(usage, "input_tokens", None), output_tokens=getattr(usage, "output_tokens", None),
        )
