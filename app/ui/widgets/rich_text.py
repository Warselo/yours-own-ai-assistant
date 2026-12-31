from pathlib import Path

from kivy.lang import Builder
from kivy.properties import StringProperty
from kivy.uix.label import Label

from app.ui.markdown import to_markup, to_plain
from app.ui.widgets.selectable_text import SelectableText

Builder.load_file(str(Path(__file__).with_suffix(".kv")))


class RichText(Label):
    source = StringProperty()
    opened = None  # (обычный текст, оформленный), открытые сейчас для выделения

    def on_source(self, instance, value):
        self.text = to_markup(value)

    def on_touch_down(self, touch):
        # колесо и тачпад тоже присылают нажатия, их пропускаем
        button = getattr(touch, "button", "")
        if button in ("left", "right") and self.collide_point(*touch.pos):
            return self.make_selectable().dispatch("on_touch_down", touch)
        return super().on_touch_down(touch)

    def make_selectable(self):
        if RichText.opened:
            swap(*RichText.opened)  # прошлому блоку возвращаем оформление
        plain = SelectableText(
            text=to_plain(self.source), size_hint_y=None,
            pos=self.pos, size=self.size,
        )
        swap(self, plain)
        plain._refresh_text(plain.text)  # разложить строки до обработки нажатия
        RichText.opened = (plain, self)
        return plain


def swap(old, new):
    parent = old.parent
    if parent:
        index = parent.children.index(old)
        parent.remove_widget(old)
        parent.add_widget(new, index)
