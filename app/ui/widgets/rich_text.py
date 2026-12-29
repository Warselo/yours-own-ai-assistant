from pathlib import Path

from kivy.lang import Builder
from kivy.properties import StringProperty
from kivy.uix.label import Label

from app.ui.markdown import to_markup, to_plain
from app.ui.widgets.selectable_text import SelectableText

Builder.load_file(str(Path(__file__).with_suffix(".kv")))


class RichText(Label):
    source = StringProperty()

    def on_source(self, instance, value):
        self.text = to_markup(value)

    def on_touch_down(self, touch):
        if touch.is_double_tap and self.collide_point(*touch.pos):
            parent = self.parent
            index = parent.children.index(self)
            parent.remove_widget(self)
            parent.add_widget(SelectableText(text=to_plain(self.source)), index)
            return True
        return super().on_touch_down(touch)