from app.core.llm import MODELS, ask
from app.core.memory import load_history, save_history


def main():
    history = load_history()
    model = "gemma"
    print("Команды: /model gemma|qwen, /clear, /exit")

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
        if text.startswith("/model"):
            name = text.removeprefix("/model").strip()
            if name in MODELS:
                model = name
            print("Модель:", MODELS[model])
            continue

        try:
            answer = ask(history, text, model)
        except Exception as error:
            print("Ошибка Ollama:", error)
            continue

        print("\nАгент:", answer)
        history += [
            {"role": "user", "content": text},
            {"role": "assistant", "content": answer},
        ]
        save_history(history)


if __name__ == "__main__":
    main()