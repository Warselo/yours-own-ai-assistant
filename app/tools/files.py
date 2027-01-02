"""Файлы на компьютере: смотреть, искать, читать и создавать новые.

Изменять и удалять нельзя, пока нет окна подтверждения.
"""
import os
from functools import wraps
from pathlib import Path
from time import monotonic

from app.core import trace
from app.core.config import files_enabled

HOME = Path.home()
PROJECT = Path(__file__).resolve().parents[2]
# здесь лежат пароли, ключи, cookies и настройки самого ассистента
CLOSED = [HOME / "Library", Path("/Library"), Path("/private/etc"), PROJECT / "data"]
SECRET_FOLDERS = {".ssh", ".aws", ".gnupg", ".kube", ".docker", ".config"}
SECRET_ENDINGS = (".pem", ".key", ".p12", ".pfx", ".kdbx", ".keychain", ".keychain-db", "_history")
SECRET_STARTS = (".env", "id_rsa", "id_ed25519", ".netrc", ".npmrc", ".pypirc", ".git-credentials")
used_in = 0  # номер запроса, в котором уже трогали файлы


def resolve(path):
    """Проверяет доступ и возвращает настоящий путь (ссылки раскрыты)."""
    global used_in
    if not files_enabled():
        raise RuntimeError("доступ к файлам выключен в настройках")
    full = Path(path).expanduser()
    full = (full if full.is_absolute() else HOME / full).resolve()
    if is_secret(full):
        raise RuntimeError("этот путь закрыт: там пароли, ключи или служебные данные")
    used_in = trace.current
    return full


def is_secret(path):
    # на Mac регистр букв в путях не важен, поэтому сравниваем в нижнем
    low = Path(str(path).lower())
    return (
        any(low.is_relative_to(str(folder).lower()) for folder in CLOSED)
        or bool(SECRET_FOLDERS & set(low.parts))
        or low.name.startswith(SECRET_STARTS)
        or low.name.endswith(SECRET_ENDINGS)
    )


def block_after_files(tool):
    """После файлов интернет в этом запросе закрыт, чтобы их нельзя было отправить наружу."""

    @wraps(tool)
    def run(*args, **kwargs):
        if used_in == trace.current:
            raise RuntimeError("после работы с файлами интернет в этом запросе закрыт")
        return tool(*args, **kwargs)

    return run


def list_folder(path: str) -> str:
    """Показывает, что лежит в папке на компьютере.

    Args:
        path: путь к папке, например ~/Desktop
    """
    folder = resolve(path)
    names = sorted(
        item.name + ("/" if item.is_dir() else "")
        for item in folder.iterdir()
        if not item.name.startswith(".")
    )
    return "\n".join(names[:300]) or "Папка пустая."


def find_files(name: str, folder: str) -> str:
    """Ищет файлы по части названия внутри папки.

    Args:
        name: часть названия файла
        folder: где искать, ~ означает всю домашнюю папку
    """
    found, begin = [], monotonic()
    for current, folders, names in os.walk(resolve(folder)):
        trace.check()
        folders[:] = [
            f for f in folders
            if not f.startswith(".") and f not in ("venv", "node_modules")
            and not is_secret(Path(current) / f)
        ]
        found += [
            str(Path(current) / n) for n in names
            if name.lower() in n.lower() and not is_secret(Path(current) / n)
        ]
        if len(found) >= 50 or monotonic() - begin > 20:
            break
    return "\n".join(found[:50]) or "Ничего не нашёл."


def read_file(path: str) -> str:
    """Читает текстовый файл на компьютере.

    Args:
        path: путь к файлу
    """
    with resolve(path).open("rb") as file:
        data = file.read(80_000)
    if b"\0" in data:
        return "Это не текстовый файл, такие я пока читать не умею."
    text = data.decode("utf-8", errors="replace")
    return text[:20_000] or "Файл пустой."


def create_file(path: str, content: str) -> str:
    """Создаёт новый текстовый файл (txt, md, csv, json). Существующий не меняет.

    Args:
        path: путь к новому файлу
        content: что в него записать
    """
    file = resolve(path)
    inside_home = file.is_relative_to(HOME) and not any(
        part.startswith(".") for part in file.relative_to(HOME).parts
    )
    if not inside_home or file.suffix.lower() not in (".txt", ".md", ".csv", ".json"):
        raise RuntimeError("создавать можно только txt, md, csv и json в домашней папке")
    with file.open("x", encoding="utf-8") as new:  # x: не затирать существующий
        new.write(content)
    return f"Файл создан: {file}"


FILE_TOOLS = [list_folder, find_files, read_file, create_file]
