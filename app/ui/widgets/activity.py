from kivy.clock import Clock
from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label

from app.core import trace
from app.core.timefmt import duration
from app.ui.widgets.selectable_text import SelectableText


class Column(BoxLayout):
    def __init__(self, **kwargs):
        kwargs.setdefault("size_hint_y", None)
        super().__init__(orientation="vertical", spacing=dp(4), **kwargs)
        self.bind(minimum_height=self.setter("height"))


class Expander(Column):
    """Строка, которую можно раскрыть."""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.title, self.content, self.body = "", None, None
        self.header = Button(
            size_hint_y=None, height=dp(30), halign="left", valign="middle",
            shorten=True, shorten_from="right", padding=(dp(12), 0),
            font_size="13sp", color=(0.65, 0.67, 0.73, 1),
            background_normal="", background_color=(0.09, 0.1, 0.13, 1),
        )
        self.header.bind(size=self.header.setter("text_size"), on_release=self.toggle)
        self.add_widget(self.header)

    def show(self, title, content):
        """content: текст или список пар (название, подробности)."""
        self.title, self.content = title, content
        self.header.text = f"{title}  {'−' if self.body else '+'}"
        if isinstance(self.body, SelectableText):
            if self.body.text != content:
                self.body.text = content
        elif self.body:
            while len(self.body.children) < len(content):
                self.body.add_widget(Expander())
            for child, item in zip(reversed(self.body.children), content):
                child.show(*item)

    def toggle(self, *args):
        if self.body:
            self.remove_widget(self.body)
            self.body = None
        else:
            if isinstance(self.content, str):
                self.body = SelectableText(
                    readonly=True, size_hint_y=None, font_size="13sp"
                )
                self.body.bind(minimum_height=self.body.setter("height"))
            else:
                self.body = Column(padding=(dp(16), 0, 0, 0))
            self.add_widget(self.body)
        self.show(self.title, self.content)


def note_label():
    label = Label(size_hint_y=None, halign="left", font_size="14sp")
    label.bind(
        width=lambda w, v: setattr(w, "text_size", (v, None)),
        texture_size=lambda w, v: setattr(w, "height", v[1]),
    )
    return label


def blocks():
    """Команды, идущие подряд, объединяет в одну группу."""
    result = []
    for event in trace.events:
        if event["kind"] == "tool" and result and result[-1][0] == "tool":
            result[-1][1].append(event)
        else:
            result.append((event["kind"], [event]))
    return result


class ActivityView(Column):
    """Живой ход работы над одним ответом."""

    def __init__(self, **kwargs):
        super().__init__(size_hint_x=0.85, **kwargs)
        self.items, self.total = [], None
        self.timer = Clock.schedule_interval(self.refresh, 0.3)

    def refresh(self, *args, done=False):
        if not trace.events and trace.seconds() < 3:
            return  # простой вопрос: ничего лишнего не показываем
        if self.total is None:
            self.total = note_label()
            self.add_widget(self.total)
        for number, (kind, events) in enumerate(blocks()):
            shape = (kind, len(events) > 1)
            if number == len(self.items):
                self.items.append((None, None))
            old_shape, widget = self.items[number]
            if old_shape != shape:
                if widget:
                    self.remove_widget(widget)
                widget = note_label() if kind == "note" else Expander()
                self.add_widget(widget, 1)  # над строкой с общим временем
                self.items[number] = (shape, widget)
            first = events[0]
            if kind == "note":
                widget.text = first["text"]
            elif kind == "think":
                time = int(first["end"] - first["start"])
                line = first["text"].strip().split("\n")[0].strip("*# ")
                widget.show(f"Размышление: {duration(time)} · {line[:60]}", first["text"][-4000:])
            elif len(events) == 1:
                widget.show(first["title"], first["details"])
            else:
                widget.show(f"Выполнено команд: {len(events)}",
                            [(e["title"], e["details"]) for e in events])
        word = "Готово" if done else "Работаю"
        self.total.text = f"{word}: {duration(trace.seconds())}"

    def finish(self):
        self.timer.cancel()
        self.refresh(done=True)
        if not self.children and self.parent:
            self.parent.remove_widget(self)
