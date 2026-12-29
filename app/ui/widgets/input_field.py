from time import monotonic

from kivy.uix.textinput import TextInput

from app.ui.widgets.right_click import RightClickMenu
from app.ui.widgets.shortcuts import Shortcuts


class InputField(Shortcuts, RightClickMenu, TextInput):
    def __init__(self, **kwargs):
        self.saved = []
        self.previous = ""
        self.kind = None
        self.changed = 0
        self.restoring = False
        super().__init__(**kwargs)

    def on_text(self, instance, value):
        if not self.restoring:
            kind = "add" if len(value) > len(self.previous) else "delete"
            if kind != self.kind or monotonic() - self.changed > 1:
                self.saved.append(self.previous)
            self.kind, self.changed = kind, monotonic()
        self.previous = value

    def do_undo(self):
        if not self.saved:
            return
        self.restoring = True
        self.cancel_selection()
        self.text = self.saved.pop()
        self.cursor = self.get_cursor_from_index(len(self.text))
        self.restoring = False
        self.kind = None