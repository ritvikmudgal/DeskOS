from unittest.mock import Mock
from deskos.config.settings import Settings
from deskos.modes.actions import ActionDispatcher

def test_action_dispatch_routes_mapping():
    a = ActionDispatcher(Settings(), dry_run=True)
    a.apps = Mock(); a.mac = Mock()
    a.dispatch("LAUNCHER", 4); a.apps.open_url.assert_called_once_with("https://discord.com/app")
    a.dispatch("STUDY", 2); a.apps.open_app.assert_called_once_with("Notes")
    a.dispatch("MAC CONTROL", 1); a.mac.volume.assert_called_once_with(True)
    a.dispatch("MEDIA", 2); a.mac.media.assert_called_once_with(2, "Brave Browser")
