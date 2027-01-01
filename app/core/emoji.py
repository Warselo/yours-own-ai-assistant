import re
from pathlib import Path

FONT = str(Path(__file__).resolve().parents[2] / "assets" / "fonts" / "NotoEmoji.ttf")
CHARS = "[\U0001F000-\U0001FAFF\u2600-\u27BF\u2B00-\u2BFF\u23E9-\u23FA\uFE0F\u200D\u20E3]+"


def remove_emoji(text):
    return re.sub(r"[ \t]*" + CHARS, "", text).lstrip()


def with_emoji_font(markup):
    """Показывает смайлики шрифтом, в котором они есть."""
    if not Path(FONT).exists():
        return markup
    return re.sub(CHARS, lambda m: f"[font={FONT}]{m[0]}[/font]", markup)
