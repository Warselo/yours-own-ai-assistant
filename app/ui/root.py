from pathlib import Path

from kivy.lang import Builder
from kivy.properties import ListProperty
from kivy.uix.boxlayout import BoxLayout

from app.core.config import hidden_sections
from app.ui.settings import SettingsScreen  # нужен для kv

Builder.load_file(str(Path(__file__).with_suffix(".kv")))


class RootView(BoxLayout):
    hidden = ListProperty()  # разделы, скрытые в настройках

    def on_kv_post(self, base_widget):
        self.update_sections()
        if "chat" in self.hidden:  # при запуске открываем то, что не скрыто
            self.ids.screens.current = "settings"
            self.ids.chat_button.state = "normal"
            self.ids.settings_button.state = "down"

    def update_sections(self):
        self.hidden = hidden_sections()