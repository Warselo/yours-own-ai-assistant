from pathlib import Path

from kivy.core.clipboard import Clipboard
from kivy.core.window import Window
from kivy.lang import Builder
from kivy.properties import BooleanProperty, StringProperty
from kivy.uix.boxlayout import BoxLayout
from kivy.utils import platform

from app.ui.widgets.selectable_text import SelectableText  # нужен для kv

Builder.load_file(str(Path(__file__).with_suffix(".kv")))


class CodeBlock(BoxLayout):
    code = StringProperty()
    language = StringProperty()
    # на телефоне нет наведения, поэтому кнопка видна всегда
    hovered = BooleanProperty(platform == "android")

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        if platform != "android":
            Window.bind(mouse_pos=self.on_mouse)

    def on_mouse(self, window, pos):
        self.hovered = self.collide_point(*self.to_widget(*pos))

    def copy(self):
        Clipboard.copy(self.code)