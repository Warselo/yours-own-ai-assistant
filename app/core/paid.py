"""Платные модели: деньги списываются за каждый запрос."""
from app.core.claude import ask_claude
from app.core.config import load
from app.core.responses_api import ask_responses

PAID_MODELS = {
    "Claude Fable 5.2": "claude-fable-5-2",
    "Claude Opus 5.6": "claude-opus-5-6",
    "Claude Sonnet 5.6": "claude-sonnet-5-6",
    "Claude Haiku 5.5": "claude-haiku-5-5",
    "GPT-6.2 Astra": "gpt-6.2-astra",
    "GPT-6.2 Sol": "gpt-6.2-sol",
    "GPT-6.1 Terra": "gpt-6.1-terra",
    "GPT-6 Luna": "gpt-6-luna",
    "Grok 4.7": "grok-4.7",
    "Grok 4.6": "grok-4.6",
    "Grok 4.3": "grok-4.3",
}
# начало названия модели: (название ключа в настройках, где взять ключ)
PROVIDERS = {
    "Claude": ("claude_key", "https://platform.claude.com/settings/keys"),
    "GPT": ("openai_key", "https://platform.openai.com/api-keys"),
    "Grok": ("xai_key", "https://console.x.ai"),
}
URLS = {"GPT": "https://api.openai.com/v1/responses", "Grok": "https://api.x.ai/v1/responses"}
EFFORT = {"Быстрый": "low", "Средний": "medium", "Глубокий": "high"}


def provider_of(model):
    return next((name for name in PROVIDERS if model in PAID_MODELS and model.startswith(name)), "")


def ask_paid(model, messages, tools, mode, status, stream):
    provider = provider_of(model)
    key = load().get(PROVIDERS[provider][0], "").strip()
    if not key:
        return f"Нет ключа. Вставьте ключ {provider} в настройках."
    args = (key, PAID_MODELS[model], messages, tools, EFFORT[mode], status, stream)
    if provider == "Claude":
        return ask_claude(*args)
    return ask_responses(URLS[provider], *args)
