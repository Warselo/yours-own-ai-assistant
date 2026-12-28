from threading import Thread

from kivy.app import App
from kivy.clock import Clock
from kivy.properties import BooleanProperty, ListProperty, NumericProperty, StringProperty
from kivy.uix.anchorlayout import AnchorLayout
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.core.text import Label as CoreLabel
from kivy.metrics import dp, sp
from kivy.utils import platform

from app.ui.markdown import split_blocks
from app.ui.widgets.code_block import CodeBlock
from app.ui.widgets.selectable_text import SelectableText
from app.core.llm import MODELS, ask
from app.core.memory import load_history, save_history


class ChatBubble(Label):
    max_width = NumericProperty(400)

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        refit = Clock.create_trigger(self.fit, -1)
        self.bind(text=refit, max_width=refit, font_size=refit)
        refit()

    def fit(self, *args):
        self.text_size = (None, None)
        self.texture_update()
        if self.texture_size[0] > self.max_width:
            self.text_size = (self.max_width, None)
            self.texture_update()
        self.size = self.texture_size


class Message(AnchorLayout):
    text = StringProperty()
    mine = BooleanProperty(False)
    has_code = BooleanProperty(False)
    natural_width = NumericProperty(0)

    def on_kv_post(self, base_widget):
        label = CoreLabel(font_size=sp(15))
        widest = max(label.get_extents(line)[0] for line in self.text.split("\n"))
        self.natural_width = widest + dp(34)
        for is_code, language, content in split_blocks(self.text):
            if is_code:
                self.has_code = True
                block = CodeBlock(code=content, language=language)
            else:
                block = SelectableText(text=content)
            self.ids.body.add_widget(block)


class ChatRoot(BoxLayout):
    model_names = ListProperty(list(MODELS))
    busy = BooleanProperty(False)

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.history = load_history()
        for message in self.history[-20:]:
            self.add_message(message["content"], message["role"] == "user")

    def add_message(self, text, mine):
        self.ids.messages.add_widget(Message(text=text, mine=mine))
        Clock.schedule_once(lambda dt: setattr(self.ids.scroll, "scroll_y", 0), 0.1)

    def send(self):
        text = self.ids.input.text.strip()
        if not text or self.busy:
            return
        self.ids.input.text = ""
        self.busy = True
        self.add_message(text, True)
        Thread(target=self.think, args=(text, self.ids.model.text), daemon=True).start()

    def think(self, text, model):
        try:
            answer, ok = ask(self.history, text, model), True
        except Exception as error:
            answer, ok = f"Ошибка: {error}", False
        Clock.schedule_once(lambda dt: self.show(text, answer, ok))

    def show(self, text, answer, ok):
        self.add_message(answer, False)
        if ok:
            self.history += [
                {"role": "user", "content": text},
                {"role": "assistant", "content": answer},
            ]
            save_history(self.history)
        self.busy = False


class ChatApp(App):
    title = "Мой ассистент"
    desktop = platform != "android"

    def build(self):
        return ChatRoot()