"""Small, injectable macOS application and URL launcher."""
import platform
import subprocess
from urllib.parse import urlparse

class SystemActions:
    def __init__(self, dry_run: bool = False): self.dry_run = dry_run
    def _run(self, command: list[str]) -> None:
        if self.dry_run:
            print("[dry-run]", " ".join(command)); return
        subprocess.run(command, check=True)
    def open_app(self, name: str) -> None:
        self._require_macos(); self._run(["open", "-a", name])
    def open_url(self, url: str) -> None:
        if urlparse(url).scheme not in {"http", "https"}: raise ValueError("Only http(s) URLs are allowed")
        self._require_macos(); self._run(["open", url])
    def _require_macos(self) -> None:
        if platform.system() != "Darwin": raise OSError("DeskOS system actions currently require macOS")
