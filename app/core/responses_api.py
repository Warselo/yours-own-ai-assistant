"""GPT и Grok через Responses API: только так новые модели думают и ищут вместе."""
import json

import httpx

from app.core import trace
from app.core.openai_api import describe


def ask_responses(url, key, model, messages, tools, effort, status, stream):
    items = list(messages)
    headers = {"Authorization": f"Bearer {key}"}
    for _ in range(6):
        body = {
            "model": model, "input": items, "stream": True,
            "max_output_tokens": 16000, "reasoning": {"effort": effort},
            "store": False,  # не хранить переписку на сервере
            "include": ["reasoning.encrypted_content"],
        }
        if tools:
            body["tools"] = [{"type": "function", **describe(t)["function"]} for t in tools.values()]
        status("Думаю…")
        answer, output = "", []
        with httpx.stream("POST", url, headers=headers, json=body, timeout=300) as response:
            if response.status_code != 200:
                response.read()
                raise RuntimeError(f"{response.status_code}: {response.text[:300]}")
            for line in response.iter_lines():
                if not line.startswith("data: ") or line == "data: [DONE]":
                    continue
                data = json.loads(line[6:])
                trace.check()  # кнопка «Стоп»
                kind = data.get("type")
                if kind == "response.output_text.delta":
                    answer += data["delta"]
                    stream(answer)
                elif kind == "response.output_item.done":
                    output.append(data["item"])
                elif kind in ("error", "response.failed"):
                    error = data.get("response", {}).get("error") or data
                    raise RuntimeError(error.get("message", "сервис не ответил"))
        calls = [item for item in output if item["type"] == "function_call"]
        if not calls:
            return answer or "Модель не дала ответа."
        trace.note(answer)
        stream("")
        items += output
        for call in calls:
            status("Ищу в интернете…" if call["name"] == "web_search" else "Читаю страницу…")
            try:
                result = tools[call["name"]](**json.loads(call["arguments"]))
            except Exception as error:
                result = f"Ошибка: {error}"
            items.append({"type": "function_call_output", "call_id": call["call_id"], "output": result})
    return "Не получилось найти ответ. Уточните вопрос."
