from pathlib import Path

from kivy.clock import Clock
from kivy.core.clipboard import Clipboard
from kivy.core.window import Window
from kivy.lang import Builder
from kivy.properties import BooleanProperty, StringProperty
from kivy.uix.boxlayout import BoxLayout

from app.core.timefmt import ago

Builder.load_file(str(Path(__file__).with_suffix(".kv")))


class MessageActions(BoxLayout):
    """Строка под сообщением: время и кнопки. Видна, пока на нём курсор."""

    info = StringProperty()
    mine = BooleanProperty(False)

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
                continue  # ход работы и живой ответ
            x, y = message.to_widget(*pos)
            if body.x <= x <= body.right and message.y <= y <= message.top:
                return message
        return None

    def hide(self, *args):
        if self.parent:
            Window.remove_widget(self)

    def repeat(self):
        if self.chat.busy:
            self.info = "Дождитесь ответа"
            return
        field = self.chat.ids.input
        draft = field.text  # набранное в поле не теряем
        field.text = self.message.text
        self.chat.send()
        field.text = draft
        self.hide()

    def edit(self):
        field = self.chat.ids.input
        field.text = self.message.text
        # фокус чуть позже, иначе это же нажатие сразу его снимет
        Clock.schedule_once(lambda dt: setattr(field, "focus", True), 0.1)

    def copy(self):
        Clipboard.copy(self.message.text)
        self.info = "Скопировано"
