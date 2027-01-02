from pathlib import Path

from kivy.app import App
from kivy.factory import Factory
from kivy.lang import Builder
from kivy.properties import BooleanProperty
from kivy.uix.boxlayout import BoxLayout

from app.core.config import hidden_sections, set_section_visible
from app.ui.sections import SECTIONS

Builder.load_file(str(Path(__file__).with_suffix(".kv")))


class SectionList(BoxLayout):
    """Пункт «Разделы», который раскрывается в список."""

    opened = BooleanProperty(False)

    def toggle_list(self):
        self.opened = not self.opened
        rows = self.ids.rows
        rows.clear_widgets()
        if not self.opened:
            return
        hidden = hidden_sections()
        for name, title in SECTIONS.items():
            row = Factory.SectionRow()
            row.title = title
            row.ids.switch.active = name not in hidden
            row.ids.switch.bind(active=lambda switch, on, name=name: self.show_section(name, on))
            rows.add_widget(row)

    def show_section(self, name, visible):
        set_section_visible(name, visible)
        App.get_running_app().root.update_sections()
