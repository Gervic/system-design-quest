"""Deterministic, rule-based mentor provider.

Needs no external service, API key or network, so the mentor works offline and tests never call an LLM.
It selects Socratic questions and progressive hints from version-controlled templates, grounded in the
focus chosen by `mentor.focus` (which reads validation and simulation facts). The learner's message is
never echoed back.
"""
from typing import List

from app.modules.ai.mentor import templates as tpl
from app.modules.ai.providers.base import MentorReply, MentorRequest


class RuleBasedMentor:
    name = "rule_based"
    version = tpl.TEMPLATE_VERSION

    def reply(self, request: MentorRequest) -> MentorReply:
        ctx, focus = request.context, request.focus
        locale = ctx.locale if ctx.locale in tpl.LOCALES else "en"
        entry = tpl.FOCUS[locale].get(focus.code) or tpl.FOCUS[locale]["design_reflection"]
        names = tpl.TYPE_NAMES[locale]
        component = names.get(focus.component_type or "", names["server"])
        fmt = lambda s: s.format(component=component)  # noqa: E731
        grounded = self._grounded(request)

        if request.hint_level == 0:
            questions: List[str] = [fmt(q) for q in entry["questions"][:3]]
            extra = tpl.EXTRA_QUESTION[locale].get(ctx.level)
            if extra:
                questions.append(extra)
            text = f"{tpl.TONE[locale].get(ctx.level, '')} {fmt(entry['framing'])}".strip()
            return MentorReply("socratic", text, questions, 0, focus.code, grounded)

        hint = fmt(entry["hints"][min(request.hint_level, 3) - 1])
        text = f"{tpl.DEFERRED[locale]} {hint}" if request.answer_deferred else hint
        return MentorReply("hint", text, [fmt(entry["questions"][0])], request.hint_level, focus.code, grounded)

    @staticmethod
    def _grounded(request: MentorRequest) -> List[str]:
        ctx, sim = request.context, request.context.simulation
        facts = [f"focus:{request.focus.code}", f"level:{ctx.level}"]
        if ctx.mission_slug:
            facts.append(f"mission:{ctx.mission_slug}")
        if sim and sim.outcome:
            facts.append(f"simulation_outcome:{sim.outcome}")
        facts += [f"issue:{c}" for c in ctx.issue_codes[:3]]
        return facts
