"""Склеивает Roboto (буквы) и Noto Emoji (смайлики) в один шрифт.

Нужен для выделяемого текста: TextInput в Kivy умеет только один шрифт.
Запуск из корня проекта: python scripts/make_font.py
"""
from importlib.util import find_spec
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.request import urlretrieve

from fontTools.merge import Merger
from fontTools.ttLib import TTFont
from fontTools.ttLib.scaleUpem import scale_upem
from fontTools.varLib.instancer import instantiateVariableFont

EMOJI_URL = (
    "https://raw.githubusercontent.com/google/fonts/main/"
    "ofl/notoemoji/NotoEmoji%5Bwght%5D.ttf"
)
ROOT = Path(__file__).resolve().parents[1]
KIVY = Path(find_spec("kivy").origin).parent  # без импорта Kivy меньше лишних сообщений
ROBOTO = KIVY / "data" / "fonts" / "Roboto-Regular.ttf"
EMOJI = ROOT / "assets" / "fonts" / "NotoEmoji.ttf"
RESULT = ROOT / "assets" / "fonts" / "RobotoEmoji.ttf"

EMOJI.parent.mkdir(parents=True, exist_ok=True)
if not EMOJI.exists():
    urlretrieve(EMOJI_URL, EMOJI)

letters = TTFont(ROBOTO)
# из изменяемого шрифта берём обычную толщину
emoji = instantiateVariableFont(TTFont(EMOJI), {"wght": 400})
scale_upem(emoji, letters["head"].unitsPerEm)  # склеить можно только в одном масштабе
# эти таблицы для простого показа не нужны и мешают склейке
for font in (letters, emoji):
    for tag in ("GSUB", "GPOS", "GDEF", "STAT", "vhea", "vmtx", "DSIG"):
        if tag in font:
            del font[tag]

with TemporaryDirectory() as folder:
    parts = [str(Path(folder) / "letters.ttf"), str(Path(folder) / "emoji.ttf")]
    letters.save(parts[0])
    emoji.save(parts[1])
    Merger().merge(parts).save(RESULT)  # при совпадениях главнее Roboto
print(f"Готово: {RESULT}")
