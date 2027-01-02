from threading import Thread
from time import time
from app.core.voice import Voice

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
from app.ui.widgets.rich_text import RichText
from app.ui.widgets.input_field import InputField
from app.ui.widgets.mode_spinner import ModeSpinner  # нужен для kv
from app.core.config import custom_prompt
from app.ui.widgets.live_message import LiveMessage
from app.core import trace
from app.ui.widgets.activity import ActivityView
from app.core.llm import MODELS, ask
from app.core.memory import load_history, save_history
from app.ui.root import RootView
from app.ui.widgets.message_actions import MessageActions
from app.core.config import model_name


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
    sent = NumericProperty(0)  # когда был запрос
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
                block = RichText(source=content)  # здесь изменение
            self.ids.body.add_widget(block)


class ChatRoot(BoxLayout):
    model_names = ListProperty(list(MODELS))
    busy = BooleanProperty(False)
    recording = BooleanProperty(False)
    recognizing = BooleanProperty(False)
    status = StringProperty("")

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.voice = Voice()
        self.live = None
        self.partial = ""
        self.refresh = Clock.create_trigger(self.show_partial, 0.1)
        self.history = load_history()

    def on_kv_post(self, base_widget):
        for message in self.history[-20:]:
            self.add_message(message["content"], message["role"] == "user", message.get("time", 0))
        if App.get_running_app().desktop:  # на телефоне нет курсора
            self.actions = MessageActions(self)

    def add_message(self, text, mine, sent=None):
        sent = time() if sent is None else sent
        self.ids.messages.add_widget(Message(text=text, mine=mine, sent=sent))
        Clock.schedule_once(lambda dt: setattr(self.ids.scroll, "scroll_y", 0), 0.1)

    def send(self):
        text = self.ids.input.text.strip()
        if not text or self.busy:
            return
        self.ids.input.text = ""
        self.busy = True
        self.partial = ""
        self.sent_at = time()
        self.add_message(text, True, self.sent_at)
        trace.start()
        self.activity = ActivityView()
        self.ids.messages.add_widget(self.activity)
        Thread(target=self.think, args=(text, model_name(), trace.current), daemon=True).start()

    def set_status(self, message):
        trace.check()
        # вызывается из фонового потока, а окно меняем только из главного
        Clock.schedule_once(lambda dt: setattr(self, "status", message))

    def stop(self):
        # окно освобождаем сразу, а опоздавший ответ потом отбросим
        trace.stop()
        self.remove_live()
        self.activity.finish()
        self.add_message("Ответ остановлен.", False)
        self.status = ""
        self.busy = False

    def set_partial(self, text):
        trace.check()
        self.partial = text
        self.refresh()  # обновляем окно не чаще 10 раз в секунду

    def show_partial(self, dt):
        if not self.busy:
            return
        if not self.partial:
            self.remove_live()
            return
        follow = self.ids.scroll.scroll_y < 0.05  # не мешаем читать выше
        if self.live is None:
            self.live = LiveMessage()
            self.ids.messages.add_widget(self.live)
            follow = True
        self.status = "Пишу ответ…"
        self.live.show(self.partial)
        if follow:
            Clock.schedule_once(lambda dt: setattr(self.ids.scroll, "scroll_y", 0))

    def remove_live(self):
        if self.live:
            self.ids.messages.remove_widget(self.live)
            self.live = None

    def think(self, text, model, number):
        trace.bind(number)
        try:
            answer, ok = ask(self.history, text, model, self.set_status, self.set_partial), True
        except Exception as error:
            answer, ok = f"Ошибка: {error}", False

        def finish(dt):
            if number == trace.current and not trace.stopping:
                self.show(text, answer, ok)

        Clock.schedule_once(finish)

    def show(self, text, answer, ok):
        self.remove_live()
        self.activity.finish()
        self.add_message(answer, False, self.sent_at)
        if ok:
            self.history += [
                {"role": "user", "content": text, "prompt": custom_prompt(), "time": self.sent_at},
                {"role": "assistant", "content": answer, "prompt": custom_prompt(), "time": self.sent_at},
            ]
            save_history(self.history)
        self.status = ""
        self.busy = False

    def toggle_mic(self):
        try:
            if not self.recording:
                self.before = self.ids.input.text  # что уже было набрано
                self.voice.start(self.on_heard)
                self.recording = True
                return
            self.recording = False
            self.voice.stop()
            self.recognizing = True
            Thread(target=self.listen, daemon=True).start()
        except Exception as error:
            self.add_message(f"Ошибка микрофона: {error}", False)

    def on_heard(self, text):
        Clock.schedule_once(lambda dt: self.show_heard(text))

    def show_heard(self, text):
        if self.recording:
            self.ids.input.text = f"{self.before} {text}".strip()

    def listen(self):
        try:
            text, error = self.voice.recognize(), ""
        except Exception as exception:
            text, error = "", f"Ошибка распознавания: {exception}"
        Clock.schedule_once(lambda dt: self.put_text(text, error))

    def put_text(self, text, error):
        self.recognizing = False
        if error:
            self.add_message(error, False)
        elif text:
            self.ids.input.text = f"{self.before} {text}".strip()


class ChatApp(App):
    title = "Мой ассистент"
    desktop = platform != "android"

    def build(self):
        return RootView()