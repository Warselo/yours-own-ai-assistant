from pathlib import Path

from kivy.lang import Builder
from kivy.uix.textinput import TextInput

Builder.load_file(str(Path(__file__).with_suffix(".kv")))


class SelectableText(TextInput):
    pass