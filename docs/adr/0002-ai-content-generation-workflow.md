# ADR 0002 — AI content generation: draft → review → publish

Status: accepted (verified live with claude-haiku-5-5)

## Context
Anthropic Claude is the approved provider for content generation only (`CLAUDE.md` 7.5). Model output is untrusted,
generated content must stay a draft until validated and approved, and CI must never depend on live model calls.

## Decision
- `app/modules/ai/providers/content_base.py` is the provider contract; `anthropic_provider.py` is the **only** module
  that imports the vendor SDK (`anthropic==0.125.0`, Messages API with `output_config.format` JSON Schema). It maps SDK
  errors to stable codes (`rate_limited`, `timeout`, `unavailable`, `credentials_missing`, `credentials_rejected`,
  `invalid_request`, `refusal`, `incomplete_output`, `empty_output`). `fake_content.py` is a deterministic fake with
  switchable behaviors; `CONTENT_PROVIDER=fake` is refused in production.
- The model output contract is `GeneratedLesson` (strict Pydantic, plain text only). The JSON Schema sent to the provider
  is derived from it with size/pattern keywords removed (providers support a subset); Pydantic remains the authority.
- Every response is parsed, then checked by deterministic rules (`validator.py`): no markup or links, quiz consistency,
  references limited to editor-approved source ids, beginner signals, language heuristic. Errors block review; warnings
  are shown to the editor.
- A draft (`content_drafts`) records input, status, content, issues, provider, model, prompt version and hash, schema
  version, attempts and token usage. States: `ready_for_review | invalid | failed → approved | rejected → published`.
  Edits re-validate and drop any earlier approval. Publishing re-validates, then calls
  `learning.publish_lesson_content`, which never overwrites existing content (a new language may be attached to an
  existing lesson). Cited sources are appended to the lesson so attribution stays visible.
- Access is limited to `users.is_admin` (set only with `scripts/make_admin.py`, never through the API). Generation is
  rate limited per admin per hour; retries are bounded and only for transient errors, with exponential backoff.
- Prompts are versioned (`lesson-gen-1`); editor text is passed inside a JSON data block that the system prompt calls
  data, never instructions. No learner data is sent to the provider.

## Consequences
- Nothing generated reaches learners without an explicit approve and publish by an admin.
- The first live generation (`claude-haiku-5-5`, pt-BR, beginner) found that structured output rejects `oneOf`
  (HTTP 400). The adapter now sends an `anyOf` copy of the schema (`provider_schema`); the canonical schema and the
  Pydantic validation are unchanged. The resulting draft passed validation with no issues (about 2.3k input and
  1.5k output tokens). Other models and languages have not been checked.
- `LessonContent` has no references field, so sources are published as a closing "Sources" block.
- Editors share one draft queue; there is no per-editor ownership beyond the rate limit.
