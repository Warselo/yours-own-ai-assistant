import json
from pathlib import Path

PATH = Path(__file__).resolve().parents[2] / "data" / "settings.json"


def internet_enabled():
    try:
        return json.loads(PATH.read_text(encoding="utf-8")).get("internet", True)
    except (OSError, ValueError):
        return True


def set_internet(enabled):
    PATH.parent.mkdir(exist_ok=True)
    PATH.write_text(json.dumps({"internet": enabled}), encoding="utf-8")