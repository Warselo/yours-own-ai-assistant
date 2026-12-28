import json
from pathlib import Path

HISTORY_FILE = Path(__file__).resolve().parents[2] / "data" / "history.json"


def load_history():
    if HISTORY_FILE.exists():
        return json.loads(HISTORY_FILE.read_text(encoding="utf-8"))
    return []


def save_history(history):
    HISTORY_FILE.parent.mkdir(exist_ok=True)
    text = json.dumps(history, ensure_ascii=False, indent=2)
    HISTORY_FILE.write_text(text, encoding="utf-8")