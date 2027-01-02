import json
from pathlib import Path

PATH = Path(__file__).resolve().parents[2] / "data" / "settings.json"


def load():
    try:
        return json.loads(PATH.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def save(key, value):
    PATH.parent.mkdir(exist_ok=True)
    PATH.write_text(json.dumps({**load(), key: value}), encoding="utf-8")


def internet_enabled():
    return load().get("internet", True)


def set_internet(enabled):
    save("internet", enabled)


def model_name():
    return load().get("model", "Gemma 4")


def set_model(name):
    save("model", name)


def user_name():
    return load().get("user_name", "")


def assistant_name():
    return load().get("assistant_name", "")


def thinking_mode():
    return load().get("thinking", "Средний")


def custom_prompt():
    return load().get("custom_prompt", "").strip()


def emoji_enabled():
    return load().get("emoji", True)


def hidden_sections():
    return load().get("hidden_sections", [])


def set_section_visible(name, visible):
    hidden = [s for s in hidden_sections() if s != name]
    save("hidden_sections", hidden if visible else hidden + [name])


def files_enabled():
    return load().get("files", False)
