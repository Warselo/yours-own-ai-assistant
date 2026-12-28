import ollama

MODELS = {
    "gemma": "gemma4:12b",
    "qwen": "qwen3:latest",
}
SYSTEM = "Ты личный помощник Евгения. Отвечай по-русски, просто и по делу."


def ask(history, text, model):
    user = {"role": "user", "content": text}
    messages = [{"role": "system", "content": SYSTEM}, *history[-20:], user]
    response = ollama.chat(model=MODELS[model], messages=messages)
    return response.message.content