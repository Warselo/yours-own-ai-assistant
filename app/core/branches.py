"""Версии переписки после правки запроса.

history это то, что сейчас на экране. Запрос, который правили, хранит в "versions"
остальные варианты: каждый от этого запроса и до конца. Текущий вариант там None.
"""


def bare(tail):
    first = {k: v for k, v in tail[0].items() if k not in ("versions", "version")}
    return [first, *tail[1:]]


def add_version(history, index, pair):
    """Новый вариант с места index. Прежний сохраняется."""
    entry = history[index]
    versions = list(entry.get("versions", [None]))
    versions[entry.get("version", 0)] = bare(history[index:])
    versions.append(None)
    first = {**pair[0], "versions": versions, "version": len(versions) - 1}
    history[index:] = [first, *pair[1:]]


def switch(history, index, step):
    """Показывает соседний вариант: step -1 предыдущий, 1 следующий."""
    entry = history[index]
    versions = list(entry.get("versions", []))
    current = entry.get("version", 0)
    new = current + step
    if not 0 <= new < len(versions):
        return False
    versions[current] = bare(history[index:])
    other, versions[new] = versions[new], None
    history[index:] = [{**other[0], "versions": versions, "version": new}, *other[1:]]
    return True
