import os

import gi

gi.require_version("Gtk", "3.0")
gi.require_version("Vte", "2.91")
from gi.repository import Gdk, GLib, Gtk, Vte


class OutputWindow(Gtk.Window):
    """A window running a command in a terminal. Closing it only hides it."""

    def __init__(self):
        super().__init__(title="Flatpak Update")
        self.set_default_size(700, 400)
        self.connect("delete-event", lambda window, _event: window.hide_on_delete())

        self._on_exit = None
        self._argv = []
        self._terminal = Vte.Terminal()
        self._terminal.set_input_enabled(False)
        self._terminal.set_colors(_rgba("#D4D4D4"), _rgba("#1E1E1E"), None)
        self._terminal.connect("child-exited", self._child_exited)

        css = Gtk.CssProvider()
        css.load_from_data(b"vte-terminal { padding: 12px; }")
        self._terminal.get_style_context().add_provider(
            css, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
        )

        scrolled = Gtk.ScrolledWindow()
        scrolled.add(self._terminal)
        self.add(scrolled)

    def run(self, argv, on_exit):
        """Show the window and run argv in it.

        on_exit is called with an error message, or None if the command succeeded.
        """
        self._argv = argv
        self._on_exit = on_exit
        # ESC c is the terminal "full reset" sequence. It clears the screen and
        # scrollback so each run starts blank. Terminal.reset() doesn't do this.
        self._terminal.feed(b"\x1bc")
        self.show_all()
        self.present()
        self._terminal.spawn_async(
            Vte.PtyFlags.DEFAULT,
            None,
            argv,
            None,
            GLib.SpawnFlags.SEARCH_PATH,
            None,
            None,
            -1,
            None,
            self._spawned,
        )

    def _spawned(self, _terminal, _pid, error):
        if error:
            self._finish(error.message)

    def _child_exited(self, _terminal, status):
        code = os.waitstatus_to_exitcode(status)
        self._finish(None if code == 0 else f"{self._argv[0]} exited with {code}")

    def _finish(self, error):
        if error:
            message = f"\x1b[31mFailed: {error}\x1b[0m"
        else:
            message = "\x1b[32mFinished successfully\x1b[0m"
        self._terminal.feed(f"\r\n{message}\r\n".encode())
        self._on_exit(error)


def _rgba(color):
    rgba = Gdk.RGBA()
    rgba.parse(color)
    return rgba
