from pathlib import Path

from kivy.clock import Clock
from kivy.core.clipboard import Clipboard
from kivy.core.window import Window
from kivy.lang import Builder
from kivy.properties import BooleanProperty, NumericProperty, StringProperty
from kivy.uix.boxlayout import BoxLayout

from app.core.feedback import rate
from app.core.memory import save_history
from app.core.timefmt import ago

Builder.load_file(str(Path(__file__).with_suffix(".kv")))


class MessageActions(BoxLayout):
    """Строка под сообщением: время, кнопки и версии. Видна, пока на нём курсор."""

    info = StringProperty()
    mine = BooleanProperty(False)
    count = NumericProperty(0)  # сколько версий запроса
    number = NumericProperty(1)  # какая из них на экране
    rating = NumericProperty(0)  # 1 хороший ответ, -1 плохой
    rateable = BooleanProperty(False)

    def __init__(self, chat, **kwargs):
        super().__init__(**kwargs)
        self.chat, self.message = chat, None
        self.edge = 0  # у этого края сообщения стоит строка
        self.bind(minimum_width=self.place)  # ширина известна не сразу
        Window.bind(mouse_pos=self.follow, on_cursor_leave=self.hide)
        chat.ids.scroll.bind(scroll_y=self.hide)

    def follow(self, window, pos):
        if self.parent and self.collide_point(*pos) and self.chat.get_parent_window():
            return  # курсор на самих кнопках
        message = self.message_at(pos)
        if message is None:
            self.hide()
            return
        if message is not self.message or not self.parent:
            self.message, self.mine = message, message.mine
            self.info = ago(message.sent)
            entry = message.entry or {}
            self.count = len(entry.get("versions", [])) if message.mine else 0
            self.number = entry.get("version", 0) + 1
            self.rating = entry.get("rating", 0)
            # ошибки и остановленные ответы не оцениваем
            self.rateable = not message.mine and message.entry is not None
        body = message.ids.body
        left, bottom = message.to_window(body.x, message.y)
        right = message.to_window(body.right, message.y)[0]
        self.edge, self.y = right if message.mine else left, bottom
        self.place()
        scroll = self.chat.ids.scroll
        if bottom < scroll.to_window(*scroll.pos)[1]:
            self.hide()  # низ сообщения ушёл за край переписки
        elif not self.parent:
            Window.add_widget(self)

    def place(self, *args):
        # свои сообщения справа, ответы слева
        self.x = self.edge - self.minimum_width if self.mine else self.edge

    def message_at(self, pos):
        scroll = self.chat.ids.scroll
        # открыт другой раздел или курсор вне переписки
        if not self.chat.get_parent_window() or not scroll.collide_point(*scroll.parent.to_widget(*pos)):
            return None
        for message in self.chat.ids.messages.children:
            body = message.ids.get("body")
            if not body or not hasattr(message, "sent"):
                continue  # ход работы, живой ответ и поле правки
            x, y = message.to_widget(*pos)
            if body.x <= x <= body.right and message.y <= y <= message.top:
                return message
        return None

    def hide(self, *args):
        if self.parent:
            Window.remove_widget(self)

    def request(self):
        """Ваш запрос: само сообщение или тот, на который дан этот ответ."""
        messages = self.chat.ids.messages.children  # от новых к старым
        for message in messages[messages.index(self.message):]:
            if getattr(message, "mine", False):
                return message
        return None

    def act(self, action):
        """Общее для повтора и правки: нужен запрос и свободный агент."""
        request = self.request()
        if self.chat.busy:
            self.info = "Дождитесь ответа"
        elif request:
            self.hide()
            action(request)

    def repeat(self):
        self.act(lambda request: self.chat.start(request.text))

    def edit(self):
        self.act(self.chat.edit_message)

    def switch(self, step):
        if self.chat.busy:
            self.info = "Дождитесь ответа"
            return
        self.hide()
        self.chat.switch_version(self.message, step)
        # после перерисовки возвращаем строку, если курсор всё ещё на запросе
        Clock.schedule_once(lambda dt: self.follow(Window, Window.mouse_pos), 0.4)

    def rate(self, value):
        entry = self.message.entry
        value = 0 if entry.get("rating", 0) == value else value  # повторное нажатие снимает
        request = self.request()
        rate(request.text if request else "", self.message.text, value)
        entry["rating"] = self.rating = value
        save_history(self.chat.history)

    def copy(self):
        Clipboard.copy(self.message.text)
        self.info = "Скопировано"
