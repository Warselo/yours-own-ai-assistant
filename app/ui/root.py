from pathlib import Path

from kivy.lang import Builder
from kivy.uix.boxlayout import BoxLayout

from app.ui.settings import SettingsScreen  # нужен для kv

Builder.load_file(str(Path(__file__).with_suffix(".kv")))


class RootView(BoxLayout):
    pass