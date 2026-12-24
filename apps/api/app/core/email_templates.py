"""Plain-text account e-mails in the learner's language (en, pt-BR). Wording only; no business rules."""
from typing import Tuple

from app.core.config import settings

_TEXT = {
    "en": {
        "verify_email": (
            "Confirm your email for System Design Quest",
            "Welcome to System Design Quest!\n\nConfirm that this is your email address by opening this link "
            "(valid for {hours} hours):\n\n{link}\n\nIf you did not create an account, you can ignore this message.\n",
        ),
        "reset_password": (
            "Reset your System Design Quest password",
            "We received a request to reset your password.\n\nChoose a new one by opening this link "
            "(valid for {minutes} minutes, one use only):\n\n{link}\n\nIf you did not ask for this, ignore this "
            "message: your password has not changed.\n",
        ),
        "account_exists": (
            "Someone tried to sign up with your email",
            "Someone tried to create a System Design Quest account with this email address, but you already have "
            "one.\n\nIf it was you, just log in. If you forgot your password, you can reset it here:\n\n{link}\n\n"
            "If it was not you, no action is needed.\n",
        ),
    },
    "pt-BR": {
        "verify_email": (
            "Confirme seu e-mail no System Design Quest",
            "Bem-vindo ao System Design Quest!\n\nConfirme que este é o seu e-mail abrindo este link "
            "(válido por {hours} horas):\n\n{link}\n\nSe você não criou uma conta, ignore esta mensagem.\n",
        ),
        "reset_password": (
            "Redefina sua senha do System Design Quest",
            "Recebemos um pedido para redefinir a sua senha.\n\nEscolha uma nova abrindo este link "
            "(válido por {minutes} minutos, uso único):\n\n{link}\n\nSe você não fez esse pedido, ignore esta "
            "mensagem: a sua senha não foi alterada.\n",
        ),
        "account_exists": (
            "Alguém tentou se cadastrar com o seu e-mail",
            "Alguém tentou criar uma conta no System Design Quest com este e-mail, mas você já tem uma.\n\n"
            "Se foi você, é só entrar. Se esqueceu a senha, você pode redefini-la aqui:\n\n{link}\n\n"
            "Se não foi você, nenhuma ação é necessária.\n",
        ),
    },
}

PATHS = {"verify_email": "verify-email", "reset_password": "reset-password", "account_exists": "forgot-password"}


def link(kind: str, language: str, token: str = "") -> str:
    base = settings.APP_BASE_URL.rstrip("/")
    suffix = f"?token={token}" if token else ""
    return f"{base}/{language}/{PATHS[kind]}{suffix}"


def render(kind: str, language: str, url: str) -> Tuple[str, str]:
    subject, body = _TEXT.get(language, _TEXT["en"])[kind]
    return subject, body.format(
        link=url, hours=settings.EMAIL_VERIFY_TTL_HOURS, minutes=settings.PASSWORD_RESET_TTL_MINUTES
    )
