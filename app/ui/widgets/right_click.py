from app.ui.widgets.edit_menu import EditMenu


class RightClickMenu:
    def on_touch_down(self, touch):
        right = getattr(touch, "button", "") == "right"
        if right and self.collide_point(*touch.pos):
            EditMenu().open_at(self)
            return True
        return super().on_touch_down(touch)