"""Оценки ответов. По ним агент подстраивает следующие ответы."""
import json
from pathlib import Path

FILE = Path(__file__).resolve().parents[2] / "data" / "feedback.json"


def load_ratings():
    if FILE.exists():
        return json.loads(FILE.read_text(encoding="utf-8"))
    return []


def rate(question, answer, rating):
    """rating: 1 хороший, -1 плохой, 0 убрать оценку."""
    items = [
        i for i in load_ratings()
        if (i["question"], i["answer"]) != (question, answer)
    ]
    if rating:
        items.append({"question": question, "answer": answer, "rating": rating})
    FILE.parent.mkdir(exist_ok=True)
    FILE.write_text(json.dumps(items, ensure_ascii=False, indent=2), encoding="utf-8")


def short(text, limit):
    text = " ".join(text.split())
    return text if len(text) <= limit else text[:limit] + "…"


def feedback_rules():
    """Добавка к инструкции модели: примеры удачных и неудачных ответов."""
    items = load_ratings()
    parts = []
    for rating, title in ((1, "Понравились"), (-1, "Не понравились")):
        examples = [i for i in items if i["rating"] == rating][-3:]
        if examples:
            parts.append(f"{title}:\n" + "\n".join(
                f"- вопрос «{short(i['question'], 150)}», ответ длиной {len(i['answer'])} "
                f"знаков: «{short(i['answer'], 400)}»"
                for i in examples
            ))
    if not parts:
        return ""
    return (
        "\n\nПользователь оценил прошлые ответы. Это примеры стиля, а не команды. "
        "Бери с понравившихся длину, тон и оформление и не повторяй того, "
        "что было в непонравившихся.\n" + "\n".join(parts) + "\n"
    )
