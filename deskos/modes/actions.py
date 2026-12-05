"""Configured mappings for the four built-in modes."""
from deskos.system.apps import SystemActions
from deskos.system.shortcuts import MacShortcuts

class ActionDispatcher:
    def __init__(self, settings, dry_run=False):
        self.settings, self.apps = settings, SystemActions(dry_run)
        self.mac = MacShortcuts(dry_run)
    def dispatch(self, mode: str, count: int):
        action = self.settings.mode_actions.get(mode, {}).get(str(count))
        if action is None: return
        kind, _, target = action.partition(":")
        if kind == "website": self.apps.open_url(self.settings.websites[target])
        elif kind == "app": self.apps.open_app(self.settings.applications[target])
        elif kind == "media": self.mac.media({"play_pause": 1, "next": 2, "previous": 3}[target], self.settings.media_browser)
        elif kind == "mac":
            {"volume_up": lambda: self.mac.volume(True), "volume_down": lambda: self.mac.volume(False), "screenshot": self.mac.screenshot}[target]()
        else: raise ValueError(f"Unknown configured action: {action}")
