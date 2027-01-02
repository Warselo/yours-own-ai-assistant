"""Что ассистент делает во время одного запроса, по порядку."""
from functools import wraps
from threading import local
from time import monotonic

from app.core.timefmt import duration

from app.tools.labels import LABELS

started, mark, events = 0.0, 0.0, []
stopping, fresh = False, True
current, request = 0, local()  # номер запроса: чтобы отличать брошенные


def bind(number):
    """Запоминает в фоновом потоке, какой запрос он выполняет."""
    request.number = number


def start():
    global started, mark, stopping, fresh, current
    current += 1
    started = mark = monotonic()
    stopping, fresh = False, True
    events.clear()


def stop():
    global stopping
    stopping = True


def check():
    if stopping or getattr(request, "number", current) != current:
        raise RuntimeError("ответ остановлен вами")


def split():
    """Следующее размышление пойдёт в новый блок."""
    global fresh
    fresh = True


def add(event):
    global mark
    check()
    events.append(event)
    mark = monotonic()
    split()


def think(text):
    global mark, fresh
    check()
    if not text:
        return
    if fresh:
        events.append({"kind": "think", "text": "", "start": mark, "end": mark})
        fresh = False
    block = next(e for e in reversed(events) if e["kind"] == "think")
    block["text"] += text
    block["end"] = mark = monotonic()


def note(text):
    """Короткий текст между действиями."""
    if text and text.strip():
        add({"kind": "note", "text": text.strip()})


def seconds():
    return int(monotonic() - started)


def traced(tool):
    """Каждый вызов инструмента становится отдельной командой."""

    @wraps(tool)
    def run(*args, **kwargs):
        global mark
        label = LABELS[tool.__name__][1]
        value = next(iter([*args, *kwargs.values()]), "")
        step = {"kind": "tool", "title": f"{label}: {value}", "details": "Выполняется…"}
        add(step)
        begin = monotonic()
        try:
            result = tool(*args, **kwargs)
        except Exception as error:
            step["details"] = f"Ошибка: {error}"
            raise
        mark = monotonic()
        spent = mark - begin
        step["title"] += f" · {duration(spent) if spent >= 60 else f'{spent:.1f} с'}"
        step["details"] = result[:3000]
        return result

    return run
