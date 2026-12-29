from pathlib import Path

from kivy.lang import Builder
from kivy.properties import BooleanProperty
from kivy.uix.screenmanager import Screen

from app.core.config import internet_enabled, set_internet

Builder.load_file(str(Path(__file__).with_suffix(".kv")))


class SettingsScreen(Screen):
    internet = BooleanProperty(internet_enabled())

    def toggle_internet(self, enabled):
        self.internet = enabled
        set_internet(enabled)