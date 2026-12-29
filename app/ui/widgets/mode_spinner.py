from pathlib import Path

from kivy.core.window import Window
from kivy.factory import Factory
from kivy.lang import Builder
from kivy.metrics import dp
from kivy.uix.spinner import Spinner

Builder.load_file(str(Path(__file__).with_suffix(".kv")))

HINTS = {
    "Быстрый": "Отвечает сразу, без размышления. Для простых вопросов.",
    "Средний": "Сначала думает, потом отвечает. Для обычных задач.",
    "Глубокий": "Сравнивает варианты, проверяет черновик и переписывает ответ. Самый медленный.",
}


class ModeSpinner(Spinner):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.tip = Factory.ModeTip()
        Window.bind(mouse_pos=self.show_hint)

    def show_hint(self, window, pos):
        target = None
        if self.get_root_window():  # кнопка сейчас на экране
            options = self._dropdown.container.children if self.is_open else []
            for widget in [*options, self]:
                if widget.collide_point(*widget.to_widget(*pos)):
                    target = widget
                    break
        if target is None:
            window.remove_widget(self.tip)
            return
        self.tip.text = f"{target.text}: {HINTS[target.text]}"
        self.tip.texture_update()
        self.tip.size = self.tip.texture_size
        x, y = target.to_window(target.x, target.y)
        self.tip.pos = max(x - self.tip.width - dp(8), 0), y
        if self.tip.parent is None:
            window.add_widget(self.tip)