from pathlib import Path

from kivy.lang import Builder
from kivy.uix.textinput import TextInput

from app.ui.widgets.right_click import RightClickMenu
from app.ui.widgets.shortcuts import Shortcuts

Builder.load_file(str(Path(__file__).with_suffix(".kv")))


# шрифт с буквами и смайликами, создаётся скриптом scripts/make_font.py
EMOJI_FONT = Path(__file__).resolve().parents[3] / "assets" / "fonts" / "RobotoEmoji.ttf"


class SelectableText(Shortcuts, RightClickMenu, TextInput):
    def __init__(self, **kwargs):
        if EMOJI_FONT.exists():
            kwargs.setdefault("font_name", str(EMOJI_FONT))
        super().__init__(**kwargs)