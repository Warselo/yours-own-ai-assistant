from pathlib import Path

from kivy.lang import Builder
from kivy.properties import StringProperty
from kivy.uix.boxlayout import BoxLayout

from app.core.config import load, save
from app.core.paid import PROVIDERS, provider_of

Builder.load_file(str(Path(__file__).with_suffix(".kv")))


class KeyRow(BoxLayout):
    """Поле ключа для выбранной платной модели."""

    model = StringProperty()
    provider = StringProperty()
    url = StringProperty()

    def on_model(self, instance, model):
        self.provider = ""  # пока меняем поле, ничего не сохраняем
        provider = provider_of(model)
        if not provider:
            return
        name, self.url = PROVIDERS[provider]
        self.ids.key.text = load().get(name, "")
        self.provider = provider

    def save_key(self, value):
        if self.provider:
            save(PROVIDERS[self.provider][0], value.strip())
