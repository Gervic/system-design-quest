"""Provider contract for AI content generation (kept apart from the mentor's provider interface).

Application code depends on this module only; the vendor SDK lives in `anthropic_provider.py`."""
from dataclasses import dataclass
from typing import Any, Dict, Optional, Protocol

# Error codes the service understands. `retryable` ones may be retried a bounded number of times.
RETRYABLE = {"rate_limited", "timeout", "unavailable"}


class ContentProviderError(Exception):
    def __init__(self, code: str, message: str = ""):
        super().__init__(message or code)
        self.code = code

    @property
    def retryable(self) -> bool:
        return self.code in RETRYABLE


@dataclass(frozen=True)
class GenerationRequest:
    system: str
    user: str
    schema: Dict[str, Any]  # JSON Schema of the required output
    max_tokens: int
    timeout_seconds: float
    request: Dict[str, Any]  # the structured editor request (used by the fake provider, never sent as-is by real ones)


@dataclass(frozen=True)
class GenerationResult:
    text: str  # the model's JSON text, untrusted until validated
    model: Optional[str]
    input_tokens: Optional[int] = None
    output_tokens: Optional[int] = None


class ContentProvider(Protocol):
    name: str

    def generate(self, request: GenerationRequest) -> GenerationResult: ...
