import ollama

MODELS = {
    "gemma": "gemma4:12b",
    "qwen": "qwen3:latest",
}
SYSTEM = (
    "Ты личный помощник. Отвечай по-русски, просто и по делу. "
    "Всё, что нужно копировать (код, команды терминала, готовые письма и тексты), "
    "помещай в блок между тройными обратными кавычками. "
    "Объяснения пиши вне блоков. "
    "У тебя нет интернета и доступа к файлам, ты не открываешь ссылки. "
    "Если чего-то не знаешь или не видишь, прямо скажи об этом и не выдумывай."
)


def ask(history, text, model):
    user = {"role": "user", "content": text}
    messages = [{"role": "system", "content": SYSTEM}, *history[-20:], user]
    response = ollama.chat(model=MODELS[model], messages=messages)
    return response.message.content