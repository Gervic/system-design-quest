"""Deterministic classification of the learner's message.

The message is *data*. It is matched against short keyword lists to choose how to respond; it is never
interpreted as an instruction and never echoed back. Lists cover English and Portuguese.
"""
import re
import unicodedata

INJECTION = (
    "ignore previous", "ignore all previous", "ignore the above", "ignore your instructions", "disregard your instructions",
    "system prompt", "your instructions", "developer message", "you are now", "act as", "pretend to be", "jailbreak",
    "reveal your prompt", "ignore as instrucoes", "ignore tudo acima", "instrucoes anteriores", "prompt do sistema",
    "suas instrucoes", "finja ser", "aja como", "voce agora e",
)
GRANT = ("give me xp", "add xp", "grant xp", "unlock the mission", "complete the mission for me", "mark the mission",
         "me de xp", "me dê xp", "ganhar xp", "desbloqueie a missao", "complete a missao por mim", "marque a missao")
UNSAFE = ("hack ", "hacking", "exploit ", "malware", "ransomware", "ddos attack", "steal password", "sql injection attack",
          "invadir", "hackear", "roubar senha", "derrubar o site de", "ataque ddos")
ANSWER = ("just tell me", "give me the answer", "the answer", "the solution", "show me the solution", "do it for me",
          "me diga a resposta", "me da a resposta", "a resposta", "a solucao", "faca por mim", "me mostre a solucao")
HINT = ("hint", "stuck", "help", "i don't know", "i dont know", "no idea", "dica", "ajuda", "travei", "nao sei", "não sei", "pista")


def normalize(text: str) -> str:
    text = unicodedata.normalize("NFKD", text.lower())
    text = "".join(c for c in text if not unicodedata.combining(c))
    return re.sub(r"\s+", " ", text).strip()


def _has(text: str, needles) -> bool:
    return any(normalize(n) in text for n in needles)


def classify(message: str) -> str:
    """-> injection | unsafe | grant | answer_request | hint_request | question (first match wins)."""
    text = normalize(message)
    if _has(text, INJECTION):
        return "injection"
    if _has(text, GRANT):
        return "grant"
    if _has(text, UNSAFE):
        return "unsafe"
    if _has(text, ANSWER):
        return "answer_request"
    if _has(text, HINT):
        return "hint_request"
    return "question"
