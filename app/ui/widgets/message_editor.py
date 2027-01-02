from pathlib import Path

from kivy.clock import Clock
from kivy.lang import Builder
from kivy.properties import BooleanProperty
from kivy.uix.boxlayout import BoxLayout

from app.ui.widgets.input_field import InputField  # нужен для kv

Builder.load_file(str(Path(__file__).with_suffix(".kv")))


class MessageEditor(BoxLayout):
    """Правка запроса прямо на месте сообщения."""

    changed = BooleanProperty(False)

    def __init__(self, message, on_save, on_cancel, **kwargs):
        super().__init__(**kwargs)
        self.message, self.save_text, self.cancel = message, on_save, on_cancel
        field = self.ids.field
        field.text = message.text
        field.saved = []  # отмена не должна стирать исходный текст
        Clock.schedule_once(lambda dt: setattr(field, "focus", True), 0.1)

    def check(self, text):
        message = getattr(self, "message", None)
        self.changed = bool(message) and text.strip() not in ("", message.text)

    def submit(self):
        if self.changed:
            self.save_text(self.ids.field.text.strip())
