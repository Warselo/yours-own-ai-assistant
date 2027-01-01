import re

from kivy.metrics import sp
from kivy.utils import escape_markup

from app.core.emoji import with_emoji_font


def split_blocks(text):
    """Делит ответ на части: (это_код, язык, содержимое)."""
    blocks, lines, is_code, language = [], [], False, ""
    for line in text.split("\n") + ["```"]:
        if line.strip().startswith("```"):
            content = "\n".join(lines).strip("\n")
            if content:
                blocks.append((is_code, language, content))
            language = "" if is_code else line.strip()[3:]
            is_code, lines = not is_code, []
        else:
            lines.append(line)
    return [
        (is_code, language, piece)
        for is_code, language, content in blocks
        for piece in ([content] if is_code else pieces(content))
    ]


def pieces(text, limit=3000):
    parts = [""]
    for line in text.split("\n"):
        if parts[-1] and len(parts[-1]) + len(line) > limit:
            parts.append("")
        parts[-1] += ("\n" if parts[-1] else "") + line
    return parts


def style(part):
    part = re.sub(r"^(\s*)[*-] ", r"\1• ", part, flags=re.M)
    part = re.sub(
        r"^#{1,6} +(.+)$", rf"[b][size={int(sp(18))}]\1[/size][/b]", part, flags=re.M
    )
    part = re.sub(r"\*\*(?=\S)(.+?)(?<=\S)\*\*", r"[b]\1[/b]", part)
    part = re.sub(r"(?<![*\w])\*(?=[^\s*])([^*\n]+?)(?<=\S)\*(?![*\w])", r"[i]\1[/i]", part)
    return re.sub(r"~~(.+?)~~", r"[s]\1[/s]", part)


def to_markup(text):
    """Превращает разметку модели в теги Kivy."""
    parts = re.split(r"`([^`\n]+)`", escape_markup(text))
    # нечётные части стояли в `кавычках`: их не трогаем, только меняем шрифт
    return with_emoji_font("".join(
        f"[font=RobotoMono-Regular]{p}[/font]" if i % 2 else style(p)
        for i, p in enumerate(parts)
    ))


def to_plain(text):
    """Тот же текст без служебных символов и тегов."""
    plain = re.sub(r"\[/?(b|i|s|font|size)(=[^\]]*)?\]", "", to_markup(text))
    return plain.replace("&bl;", "[").replace("&br;", "]").replace("&amp;", "&")