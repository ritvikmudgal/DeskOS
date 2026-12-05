"""macOS controls and browser-focused Spotify Web shortcuts."""
from pathlib import Path
import platform
import subprocess
import time

class MacShortcuts:
    def __init__(self, dry_run=False): self.dry_run = dry_run
    def _run(self, command):
        if self.dry_run: print("[dry-run]", " ".join(command)); return
        subprocess.run(command, check=True)
    def _mac(self):
        if platform.system() != "Darwin": raise OSError("DeskOS system controls require macOS")
    def volume(self, increase: bool):
        self._mac(); delta = "+ 10" if increase else "- 10"
        self._run(["osascript", "-e", f"set volume output volume ((output volume of (get volume settings)) {delta})"])
    def screenshot(self):
        self._mac(); path = Path.home() / "Desktop" / f"DeskOS-{int(time.time())}.png"
        self._run(["screencapture", "-x", str(path)]); return path
    def media(self, count: int, browser: str):
        self._mac()
        # Spotify Web shortcuts are sent to the browser; the Spotify tab must be focused.
        keys = {1: "space", 2: "shift+n", 3: "shift+p"}
        if count not in keys: return
        key = keys[count]
        script = f'tell application "System Events" to tell process "{browser}" to keystroke "{key}"'
        if "+" in key:
            modifier, letter = key.split("+")
            script = f'tell application "System Events" to tell process "{browser}" to keystroke "{letter}" using {modifier} down'
        self._run(["osascript", "-e", script])
