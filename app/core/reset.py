"""Сброс до заводских настроек."""
import json
from datetime import datetime
from pathlib import Path

DATA = Path(__file__).resolve().parents[2] / "data"


def factory_reset(everything):
    """False: только настройки, ключи остаются. True: ещё переписка, оценки и ключи.

    Файлы не удаляются, а переносятся в data/backup-дата.
    """
    names = ["settings.json"]
    keys = {}
    if everything:
        names += ["history.json", "feedback.json"]
    elif (DATA / "settings.json").exists():
        settings = json.loads((DATA / "settings.json").read_text(encoding="utf-8"))
        keys = {name: value for name, value in settings.items() if name.endswith("_key")}
    backup = DATA / f"backup-{datetime.now():%Y-%m-%d_%H-%M-%S-%f}"
    for name in names:
        if (DATA / name).exists():
            backup.mkdir(exist_ok=True)
            (DATA / name).rename(backup / name)
    # после сброса интернет и эмодзи выключены
    DATA.mkdir(exist_ok=True)
    settings = {**keys, "internet": False, "emoji": False}
    (DATA / "settings.json").write_text(json.dumps(settings), encoding="utf-8")
