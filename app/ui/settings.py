from pathlib import Path

from kivy.lang import Builder
from kivy.properties import BooleanProperty, ListProperty, StringProperty
from kivy.uix.screenmanager import Screen

from app.core.config import (
    assistant_name, internet_enabled, model_name, save,
    set_internet, set_model, user_name,
)
from app.core.llm import MODELS
from app.ui.widgets.reset_row import ResetRow  # нужен для kv
from app.core.config import files_enabled
from app.core.paid import PAID_MODELS
from app.ui.widgets.key_row import KeyRow  # нужен для kv
from app.ui.widgets.section_list import SectionList  # нужен для kv
from app.core.config import emoji_enabled, save
from app.core.config import load
from app.core.config import custom_prompt
from app.ui.widgets.input_field import InputField  # нужен для kv

Builder.load_file(str(Path(__file__).with_suffix(".kv")))


class SettingsScreen(Screen):
    internet = BooleanProperty(internet_enabled())
    model = StringProperty(model_name())
    model_names = ListProperty([
        "Бесплатные", *[name for name in MODELS if name not in PAID_MODELS],
        "Платные", *PAID_MODELS,
    ])
    user_name = StringProperty(user_name())
    assistant_name = StringProperty(assistant_name())

    def toggle_internet(self, enabled):
        self.internet = enabled
        set_internet(enabled)

    def choose_model(self, name):
        self.model = name
        set_model(name)

    custom_prompt = StringProperty(custom_prompt())

    gemini_key = StringProperty(load().get("gemini_key", ""))

    groq_key = StringProperty(load().get("groq_key", ""))
    openrouter_key = StringProperty(load().get("openrouter_key", ""))

    emoji = BooleanProperty(emoji_enabled())

    def toggle_emoji(self, enabled):
        self.emoji = enabled
        save("emoji", enabled)

    files_access = BooleanProperty(files_enabled())

    def toggle_files(self, enabled):
        self.files_access = enabled
        save("files", enabled)

    def save_name(self, key, value):
        save(key, value.strip())