"""Модели с API в формате OpenAI: Groq и OpenRouter."""
import inspect
import json

import httpx

from app.core import trace


def describe(tool):
    params = list(inspect.signature(tool).parameters)
    return {"type": "function", "function": {
        "name": tool.__name__,
        "description": tool.__doc__.strip().split("\n")[0],
        "parameters": {"type": "object", "required": params,
                       "properties": {p: {"type": "string"} for p in params}},
    }}


def ask_openai(url, key, model, messages, tools, status, stream):
    if not key:
        return "Нет ключа. Вставьте свой ключ в настройках."
    messages = list(messages)
    for _ in range(6):
        body = {"model": model, "messages": messages, "stream": True, "max_tokens": 4096}
        if tools:
            body["tools"] = [describe(t) for t in tools.values()]
        status("Думаю…")
        answer, calls = "", {}
        headers = {"Authorization": f"Bearer {key}"}
        with httpx.stream("POST", url, headers=headers, json=body, timeout=60) as response:
            if response.status_code != 200:
                response.read()
                return f"Ошибка {response.status_code}: {response.text[:300]}"
            for line in response.iter_lines():
                if not line.startswith("data: ") or line == "data: [DONE]":
                    continue
                data = json.loads(line[6:])
                if "error" in data:
                    return f"Ошибка сервиса: {data['error'].get('message')}"
                if not data.get("choices"):
                    continue
                delta = data["choices"][0].get("delta") or {}
                trace.think(delta.get("reasoning"))
                if delta.get("content"):
                    answer += delta["content"]
                    stream(answer)
                for part in delta.get("tool_calls") or []:
                    call = calls.setdefault(part["index"], {"id": "", "name": "", "args": ""})
                    function = part.get("function") or {}
                    call["id"] = part.get("id") or call["id"]
                    call["name"] = function.get("name") or call["name"]
                    call["args"] += function.get("arguments") or ""
        if not calls:
            return answer or "Модель не дала ответа."
        trace.note(answer)
        stream("")
        messages.append({"role": "assistant", "content": answer, "tool_calls": [
            {"id": c["id"], "type": "function",
             "function": {"name": c["name"], "arguments": c["args"]}}
            for c in calls.values()]})
        for c in calls.values():
            status("Ищу в интернете…" if c["name"] == "web_search" else "Читаю страницу…")
            try:
                result = tools[c["name"]](**json.loads(c["args"]))
            except Exception as error:
                result = f"Ошибка: {error}"
            messages.append({"role": "tool", "tool_call_id": c["id"], "content": result})
    return "Не получилось найти ответ. Уточните вопрос."
