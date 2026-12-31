from functools import wraps

from google import genai
from google.genai import types

from app.core import trace
from app.core.config import load

LEVELS = {"Быстрый": "low", "Средний": "medium", "Глубокий": "high"}


def with_status(tool, status):
    @wraps(tool)
    def run(*args, **kwargs):
        status("Ищу в интернете…" if tool.__name__ == "web_search" else "Читаю страницу…")
        return tool(*args, **kwargs)

    return run


def ask_gemini(model, messages, tools, mode, status, stream):
    key = load().get("gemini_key", "").strip()
    if not key:
        return "Нет ключа. Вставьте свой ключ Gemini в настройках."
    contents = [
        types.Content(
            role="model" if m["role"] == "assistant" else "user",
            parts=[types.Part.from_text(text=m["content"])],
        )
        for m in messages[1:]
    ]
    config = types.GenerateContentConfig(
        system_instruction=messages[0]["content"],
        tools=[with_status(t, status) for t in tools.values()] or None,
        max_output_tokens=8192,
        thinking_config=types.ThinkingConfig(thinking_level=LEVELS[mode], include_thoughts=mode != "Быстрый"),
    )
    status("Думаю…")
    answer = ""
    with genai.Client(api_key=key) as client:
        chat = client.chats.create(model=model, config=config, history=contents[:-1])
        for chunk in chat.send_message_stream(contents[-1].parts):
            candidate = chunk.candidates[0] if chunk.candidates else None
            parts = candidate.content.parts if candidate and candidate.content else None
            for part in parts or []:
                if part.text and part.thought:
                    trace.think(part.text)
                if part.text and not part.thought:
                    answer += part.text
                    stream(answer)
    return answer or "Gemini не дал ответа. Переформулируйте вопрос."
