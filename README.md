# Yours Own AI Assistant

Личный ИИ-ассистент на Python и Kivy. Модели работают локально через Ollama.

## Что умеет

- чат с памятью
- выбор модели
- голосовой ввод
- поиск в интернете и открытие ссылок
- копирование кода и команд одной кнопкой
- боковое меню с настройками (в разработке)

## Запуск

Нужны Python 3.12 и [Ollama](https://ollama.com).

```bash
ollama pull gemma4:12b
ollama pull qwen3:latest

python3 -m venv venv
source venv/bin/activate
pip install kivy==2.3.2 ollama ddgs httpx faster-whisper sounddevice numpy

python main.py
```

История чата хранится локально в папке `data/` и не попадает в Git. Поисковые запросы и открываемые ссылки уходят в интернет.