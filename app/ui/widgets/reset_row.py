import os
import sys
from pathlib import Path

from kivy.app import App
from kivy.lang import Builder
from kivy.properties import BooleanProperty
from kivy.uix.boxlayout import BoxLayout

from app.core.reset import factory_reset

Builder.load_file(str(Path(__file__).with_suffix(".kv")))


class ResetRow(BoxLayout):
    """Кнопка сброса с подтверждением."""

    asking = BooleanProperty(False)

    def on_kv_post(self, base_widget):
        self.panel = self.ids.panel.__self__
        self.remove_widget(self.panel)

    def on_asking(self, instance, asking):
        if asking:
            self.add_widget(self.panel)
        else:
            self.remove_widget(self.panel)

    def reset(self, everything):
        factory_reset(everything)
        app = App.get_running_app()
        if app.desktop:  # перезапускаем, чтобы все экраны перечитали настройки
            os.execv(sys.executable, [sys.executable, *sys.argv])
        app.stop()
