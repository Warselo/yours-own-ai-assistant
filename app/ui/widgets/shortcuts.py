from kivy.core.window import Window

# номера физических клавиш A, C, V, X, Z: от раскладки не зависят
ACTIONS = {4: "select_all", 6: "copy", 25: "paste", 27: "cut", 29: "do_undo"}


class Shortcuts:
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        Window.bind(on_key_down=self.on_shortcut)

    def on_shortcut(self, window, key, scancode, codepoint, modifiers):
        action = ACTIONS.get(scancode)
        command = "meta" in modifiers or "ctrl" in modifiers
        if not (self.focus and command and action):
            return False
        # в ответах модели текст менять нельзя
        if not (self.readonly and action in ("paste", "cut", "do_undo")):
            getattr(self, action)()
        return True