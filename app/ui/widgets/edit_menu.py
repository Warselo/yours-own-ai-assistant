from pathlib import Path

from kivy.core.window import Window
from kivy.lang import Builder
from kivy.properties import BooleanProperty, ObjectProperty
from kivy.uix.modalview import ModalView

Builder.load_file(str(Path(__file__).with_suffix(".kv")))


class EditMenu(ModalView):
    target = ObjectProperty()
    readonly = BooleanProperty(False)

    def open_at(self, target):
        self.target = target
        self.readonly = target.readonly
        self.selected = (target.selection_from, target.selection_to)
        x, y = Window.mouse_pos
        self.pos = min(x, Window.width - self.width), max(y - self.height, 0)
        self.open()

    def _align_center(self, *args):
        pass  # не даём Kivy переносить меню в центр окна

    def run(self, action):
        start, end = self.selected
        if start is not None and start != end:
            self.target.select_text(min(start, end), max(start, end))
        getattr(self.target, action)()
        self.dismiss()