"""Как показывать время человеку."""
from time import time


def duration(seconds):
    total = int(seconds)
    hours, rest = divmod(total, 3600)
    minutes, seconds = divmod(rest, 60)
    if hours:
        return f"{hours} ч {minutes} мин {seconds} с"
    return f"{minutes} мин {seconds} с" if minutes else f"{seconds} с"


def plural(number, one, few, many):
    """1 минуту, 2 минуты, 5 минут."""
    if number % 10 == 1 and number % 100 != 11:
        word = one
    elif number % 10 in (2, 3, 4) and number % 100 not in (12, 13, 14):
        word = few
    else:
        word = many
    return f"{number} {word} назад"


def ago(moment):
    if not moment:
        return "Время не сохранено"  # сообщения, отправленные до этого обновления
    minutes = int(time() - moment) // 60
    if minutes < 1:
        return "Только что"
    if minutes < 60:
        return plural(minutes, "минуту", "минуты", "минут")
    if minutes < 1440:
        return plural(minutes // 60, "час", "часа", "часов")
    return plural(minutes // 1440, "день", "дня", "дней")
