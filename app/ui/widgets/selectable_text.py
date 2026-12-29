from pathlib import Path

from kivy.lang import Builder
from kivy.uix.textinput import TextInput

from app.ui.widgets.right_click import RightClickMenu
from app.ui.widgets.shortcuts import Shortcuts

Builder.load_file(str(Path(__file__).with_suffix(".kv")))


class SelectableText(Shortcuts, RightClickMenu, TextInput):
    pass