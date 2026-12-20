import gi

gi.require_version("Gtk", "3.0")
from gi.repository import Gtk


class OutputWindow(Gtk.Window):
    """A window showing streamed command output. Closing it only hides it."""

    def __init__(self):
        super().__init__(title="Flatpak Update")
        self.set_default_size(700, 400)
        self.connect("delete-event", lambda window, _event: window.hide_on_delete())

        self._view = Gtk.TextView(
            editable=False,
            cursor_visible=False,
            monospace=True,
        )
        for side in ("left", "right", "top", "bottom"):
            getattr(self._view, f"set_{side}_margin")(12)

        css = Gtk.CssProvider()
        css.load_from_data(
            b"textview, textview text { background: #1E1E1E; color: #D4D4D4; }"
        )
        self._view.get_style_context().add_provider(
            css, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
        )

        scrolled = Gtk.ScrolledWindow()
        scrolled.add(self._view)
        self.add(scrolled)

    def start(self):
        self._view.get_buffer().set_text("")
        self.show_all()
        self.present()

    def append(self, text):
        buf = self._view.get_buffer()
        buf.insert(buf.get_end_iter(), text)
        self._view.scroll_mark_onscreen(buf.get_insert())
