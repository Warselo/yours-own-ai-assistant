"""Модели Claude через официальную библиотеку anthropic."""
import anthropic

from app.core import trace
from app.core.openai_api import describe


def schema(tool):
    function = describe(tool)["function"]
    return {"name": function["name"], "description": function["description"],
            "input_schema": function["parameters"]}


def ask_claude(key, model, messages, tools, effort, status, stream):
    client = anthropic.Anthropic(api_key=key)
    system, messages = messages[0]["content"], messages[1:]
    for _ in range(6):
        status("Думаю…")
        trace.split()
        answer = ""
        with client.messages.stream(
            model=model, max_tokens=16000, system=system, messages=messages,
            tools=[schema(t) for t in tools.values()],
            thinking={"type": "adaptive", "display": "summarized"},
            output_config={"effort": effort},
        ) as response:
            for event in response:
                if event.type == "thinking":
                    trace.think(event.thinking)
                elif event.type == "text":
                    answer += event.text
                    stream(answer)
            message = response.get_final_message()
        if message.stop_reason != "tool_use":
            return answer or "Claude не дал ответа. Переформулируйте вопрос."
        trace.note(answer)
        stream("")
        results = []
        for block in message.content:
            if block.type != "tool_use":
                continue
            status("Ищу в интернете…" if block.name == "web_search" else "Читаю страницу…")
            try:
                result, failed = tools[block.name](**block.input), False
            except Exception as error:
                result, failed = f"Ошибка: {error}", True
            results.append({"type": "tool_result", "tool_use_id": block.id,
                            "content": result, "is_error": failed})
        messages += [{"role": "assistant", "content": message.content},
                     {"role": "user", "content": results}]
    return "Не получилось найти ответ. Уточните вопрос."
