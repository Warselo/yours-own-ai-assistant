from threading import Thread

from kivy.app import App
from kivy.clock import Clock
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView
from kivy.uix.spinner import Spinner
from kivy.uix.textinput import TextInput
from kivy.utils import escape_markup
from kivy.metrics import dp

from app.core.llm import MODELS, ask
from app.core.memory import load_history, save_history


class ChatApp(App):
    title = "Мой ассистент"

    def build(self):
        self.history = load_history()
        root = BoxLayout(orientation="vertical", padding=dp(10), spacing=dp(10))

        self.model = Spinner(text="gemma", values=list(MODELS), size_hint_y=None, height=dp(44))
        root.add_widget(self.model)

        scroll = ScrollView()
        self.messages = BoxLayout(orientation="vertical", size_hint_y=None, spacing=dp(12))
        self.messages.bind(minimum_height=self.messages.setter("height"))
        scroll.add_widget(self.messages)
        self.scroll = scroll
        root.add_widget(scroll)

        row = BoxLayout(size_hint_y=None, height=dp(44), spacing=dp(10))
        self.input = TextInput(multiline=False, hint_text="Напишите сообщение")
        self.input.bind(on_text_validate=self.send)
        self.button = Button(text="Отправить", size_hint_x=None, width=dp(130))
        self.button.bind(on_release=self.send)
        row.add_widget(self.input)
        row.add_widget(self.button)
        root.add_widget(row)

        for message in self.history[-20:]:
            name = "Вы" if message["role"] == "user" else "Агент"
            self.add_message(name, message["content"])
        return root

    def add_message(self, name, text):
        label = Label(
            text=f"[b]{name}:[/b] {escape_markup(text)}",
            markup=True, size_hint_y=None, halign="left", valign="top",
        )
        label.bind(width=lambda w, width: setattr(w, "text_size", (width, None)))
        label.bind(texture_size=lambda w, size: setattr(w, "height", size[1]))
        self.messages.add_widget(label)
        Clock.schedule_once(lambda dt: setattr(self.scroll, "scroll_y", 0), 0.1)

    def send(self, *args):
        text = self.input.text.strip()
        if not text or self.button.disabled:
            return
        self.input.text = ""
        self.button.disabled = True
        self.add_message("Вы", text)
        Thread(target=self.think, args=(text, self.model.text), daemon=True).start()

    def think(self, text, model):
        try:
            answer, ok = ask(self.history, text, model), True
        except Exception as error:
            answer, ok = f"Ошибка: {error}", False
        Clock.schedule_once(lambda dt: self.show(text, answer, ok))

    def show(self, text, answer, ok):
        self.add_message("Агент", answer)
        if ok:
            self.history += [
                {"role": "user", "content": text},
                {"role": "assistant", "content": answer},
            ]
            save_history(self.history)
        self.button.disabled = False