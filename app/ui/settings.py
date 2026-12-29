from pathlib import Path

from kivy.lang import Builder
from kivy.properties import BooleanProperty, ListProperty, StringProperty
from kivy.uix.screenmanager import Screen

from app.core.config import internet_enabled, model_name, set_internet, set_model
from app.core.llm import MODELS

Builder.load_file(str(Path(__file__).with_suffix(".kv")))


class SettingsScreen(Screen):
    internet = BooleanProperty(internet_enabled())
    model = StringProperty(model_name())
    model_names = ListProperty(list(MODELS))

    def toggle_internet(self, enabled):
        self.internet = enabled
        set_internet(enabled)

    def choose_model(self, name):
        self.model = name
        set_model(name)