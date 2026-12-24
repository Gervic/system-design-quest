# ADR 0001 — AI Mentor: provider-neutral interface with a rule-based default

Status: accepted (provider selection still open)

## Context
The PRD and `CLAUDE.md` (7.6) say the AI Mentor provider is **undecided** and must stay independent from the
Anthropic content generator. The mentor must be Socratic, adapt to the learner's level, ground its feedback in
deterministic results and never grant XP, unlock missions, grade a mission or change persisted data.

## Decision
- `app/modules/ai/providers/base.py` defines the provider-neutral contract (`MentorProvider`, request/reply types).
  No vendor SDK is imported there.
- The only provider today is `RuleBasedMentor` (`MENTOR_PROVIDER=rule_based`, the default). It selects questions and
  progressive hints from version-controlled templates (`mentor-rules-1`, en/pt-BR). It needs no API key or network,
  so the mentor works offline and tests never call an LLM.
- What the mentor talks about is chosen by deterministic code (`mentor/focus.py`) from mission requirements,
  architecture validation and the latest simulation, reduced to codes and counts. A future LLM provider receives
  the same sanitized context and focus; it does not decide what is true.
- Prompt-injection, XP/mission-grant and unsafe requests are answered with a fixed boundary reply **before** any
  provider is called. The learner's message is passed as data and never echoed.
- Every provider reply is sanitized (`mentor/safety.py`): markup and control characters stripped, lengths bounded,
  unknown kinds rejected. Failures and malformed output fall back to a fixed message.
- Hints are progressive per topic (questions → nudge → concept → outline); a full outline is offered only after
  two nudges on the same topic.
- The module writes only `mentor_sessions` and `mentor_messages`. Provider and template version are stored with
  each reply. Learners can delete a conversation (`DELETE /mentor/sessions/{id}`); history sent to a provider is
  bounded (`MENTOR_HISTORY_TURNS`), messages per hour per user are limited (`MENTOR_MAX_MESSAGES_PER_HOUR`).

## Alternatives considered
- Use Anthropic for the mentor too: contradicts the product decision to keep the two independent.
- Wait for a provider decision before building: would leave FR-050..054 unimplemented; the rule-based provider
  delivers them deterministically and keeps the interface ready.

## Consequences
- Replies are template-based, so they are less flexible than an LLM and do not react to the learner's wording
  beyond the intent categories (hint request, answer request, boundary cases, question).
- Choosing an LLM provider later means adding one adapter implementing `MentorProvider`, reusing the existing
  safety, rate-limit, retention and evaluation tests. That decision needs its own ADR (provider, data sent,
  retention and cost).
