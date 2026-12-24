"""Deterministic fake content provider for development and tests. Makes no network calls.

`behavior` simulates provider outcomes so every handling path can be tested without an API key."""
import json
from typing import Dict, List, Optional

from app.modules.ai.providers.content_base import ContentProviderError, GenerationRequest, GenerationResult

TEXT = {
    "en": {
        "intro": "In this lesson you will learn about {topic}.", "gloss_def": "A key idea you will use throughout this lesson.",
        "analogy": "Think of it like a restaurant kitchen. It is only an analogy: real systems are programs, not people.",
        "why": "Understanding this helps you decide how to build a system that works for many people.",
        "q": "Which statement about {topic} is correct?", "right": "It is a concept that helps design systems", "wrong1": "It only matters for hardware",
        "wrong2": "It has nothing to do with software", "expl": "The correct option describes the idea at the center of this lesson.",
        "tf": "True or false: {topic} is useful when designing a system.", "true": "True", "false": "False",
        "tf_expl": "It is useful because it shapes the design decisions you make.", "quiz": "Check your understanding", "wrap": "Summary",
    },
    "pt-BR": {
        "intro": "Nesta lição você vai aprender sobre {topic}.", "gloss_def": "Uma ideia-chave que você vai usar ao longo desta lição.",
        "analogy": "Pense como na cozinha de um restaurante. É só uma analogia: sistemas reais são programas, não pessoas.",
        "why": "Entender isso ajuda você a decidir como construir um sistema que funcione para muita gente.",
        "q": "Qual afirmação sobre {topic} está correta?", "right": "É um conceito que ajuda a desenhar sistemas", "wrong1": "Só importa para hardware",
        "wrong2": "Não tem nada a ver com software", "expl": "A opção correta descreve a ideia central desta lição.",
        "tf": "Verdadeiro ou falso: {topic} é útil ao desenhar um sistema.", "true": "Verdadeiro", "false": "Falso",
        "tf_expl": "É útil porque orienta as decisões de design que você toma.", "quiz": "Verifique o que aprendeu", "wrap": "Resumo",
    },
}

BEHAVIORS = (
    "valid", "malformed_json", "schema_invalid", "markup", "link", "bad_quiz", "unknown_reference", "wrong_language",
    "refusal", "incomplete", "empty", "rate_limited", "timeout", "unavailable", "credentials_missing", "invalid_request",
    "flaky",  # first call is rate limited, the next ones succeed
)


class FakeContentProvider:
    name = "fake"
    model = "fake-content-1"

    def __init__(self, behavior: str = "valid"):
        assert behavior in BEHAVIORS, behavior
        self.behavior = behavior
        self.calls: List[GenerationRequest] = []

    def lesson_for(self, request: Dict) -> Dict:
        lang = request["language"] if request["language"] in TEXT else "en"
        t = TEXT[lang]
        topic = request["topic"].replace("-", " ").replace("_", " ")
        blocks = [
            {"type": "heading", "text": topic.title()},
            {"type": "paragraph", "text": t["intro"].format(topic=topic)},
            {"type": "glossary", "term": topic.title(), "definition": t["gloss_def"]},
            {"type": "callout", "variant": "analogy", "text": t["analogy"]},
            {"type": "paragraph", "text": t["why"]},
            {"type": "list", "items": request["learning_objectives"]},
        ]
        return {
            "title": topic.title(),
            "learning_objectives": list(request["learning_objectives"]),
            "blocks": blocks,
            "quiz": {
                "title": t["quiz"],
                "questions": [
                    {"text": t["q"].format(topic=topic), "type": "multiple_choice", "options": [t["right"], t["wrong1"], t["wrong2"]], "correct_index": 0, "explanation": t["expl"]},
                    {"text": t["tf"].format(topic=topic), "type": "true_false", "options": [t["true"], t["false"]], "correct_index": 0, "explanation": t["tf_expl"]},
                ],
            },
            "references": [s["id"] for s in request.get("approved_sources", [])[:1]],
        }

    def generate(self, request: GenerationRequest) -> GenerationResult:
        self.calls.append(request)
        b = self.behavior
        if b == "flaky":
            b = "rate_limited" if len(self.calls) == 1 else "valid"
        if b in ("rate_limited", "timeout", "unavailable", "credentials_missing", "invalid_request", "refusal", "incomplete", "empty"):
            raise ContentProviderError({"incomplete": "incomplete_output", "empty": "empty_output"}.get(b, b))

        lesson = self.lesson_for(request.request)
        if b == "malformed_json":
            return self._result('{"title": "Unfinished', request)
        if b == "schema_invalid":
            lesson.pop("quiz")
        elif b == "markup":
            lesson["blocks"][1]["text"] = "<script>alert(1)</script> Hello"
        elif b == "link":
            lesson["blocks"][1]["text"] = "Read more at https://example.com/fake-source"
        elif b == "bad_quiz":
            q = lesson["quiz"]["questions"][0]
            q["options"], q["correct_index"] = ["Same", "same", "Other"], 4
        elif b == "unknown_reference":
            lesson["references"] = ["invented-source"]
        elif b == "wrong_language":
            other = "pt-BR" if request.request["language"] == "en" else "en"
            for block in lesson["blocks"]:
                if block["type"] == "paragraph":
                    block["text"] = " ".join([TEXT[other]["why"]] * 6)
        return self._result(json.dumps(lesson, ensure_ascii=False), request)

    def _result(self, text: str, request: GenerationRequest) -> GenerationResult:
        return GenerationResult(text=text, model=self.model, input_tokens=len(request.user) // 4, output_tokens=len(text) // 4)
