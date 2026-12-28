import json
from pathlib import Path

import ollama

HISTORY_FILE = Path(__file__).parent / "data" / "history.json"
MODEL = "gemma4:12b"
SYSTEM = "Ты личный помощник Евгения. Отвечай по-русски, просто и по делу."


def load_history():
    if HISTORY_FILE.exists():
        return json.loads(HISTORY_FILE.read_text(encoding="utf-8"))
    return []


def save_history(history):
    HISTORY_FILE.parent.mkdir(exist_ok=True)
    text = json.dumps(history, ensure_ascii=False, indent=2)
    HISTORY_FILE.write_text(text, encoding="utf-8")


def main():
    history = load_history()
    print("Команды: /clear, /exit")

    while True:
        text = input("\nВы: ").strip()
        if not text:
            continue
        if text == "/exit":
            break
        if text == "/clear":
            history = []
            save_history(history)
            print("Память очищена.")
            continue

        user = {"role": "user", "content": text}
        messages = [{"role": "system", "content": SYSTEM}, *history[-20:], user]
        try:
            response = ollama.chat(model=MODEL, messages=messages)
        except Exception as error:
            print("Ошибка Ollama:", error)
            continue

        answer = response.message.content
        print("\nАгент:", answer)
        history += [user, {"role": "assistant", "content": answer}]
        save_history(history)


if __name__ == "__main__":
    main()