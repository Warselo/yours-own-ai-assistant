import re
from pathlib import Path

from kivy.lang import Builder
from kivy.uix.label import Label

from app.ui.markdown import to_markup

Builder.load_file(str(Path(__file__).with_suffix(".kv")))


class LiveMessage(Label):
    """Ответ, который ещё пишется."""

    def show(self, text):
        text = text[-3000:]
        self.text = to_markup(re.sub(r"(?m)^\s*```.*$\n?", "", text))
