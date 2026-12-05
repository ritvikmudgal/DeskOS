"""TOML settings with safe defaults and first-run config generation."""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
import tomllib

CONFIG_DIR = Path.home() / ".config" / "deskos"
CONFIG_PATH = CONFIG_DIR / "config.toml"
SAMPLE_CONFIG = '''# DeskOS settings. Times are seconds; sensitivity is an RMS amplitude.\n[general]\ndefault_mode = "LAUNCHER"\n[gestures]\ntap_gap = 0.55\nmin_tap_gap = 0.12\nquick_double_gap = 0.28\n[sound]\nsensitivity = 0.12\n[applications]\nantigravity = "Antigravity IDE"\nnotes = "Notes"\nreminders = "Reminders"\n[websites]\nchatgpt = "https://chatgpt.com"\nspotify = "https://open.spotify.com"\ndiscord = "https://discord.com/app"\n[media]\nbrowser = "Brave Browser"\n\n# Change tap behavior with website:<key>, app:<key>, media:<play_pause|next|previous>,\n# or mac:<volume_up|volume_down|screenshot>.\n[mode_actions.LAUNCHER]\n"1" = "website:chatgpt"\n"2" = "app:antigravity"\n"3" = "website:spotify"\n"4" = "website:discord"\n[mode_actions.MEDIA]\n"1" = "media:play_pause"\n"2" = "media:next"\n"3" = "media:previous"\n[mode_actions."MAC CONTROL"]\n"1" = "mac:volume_up"\n"2" = "mac:volume_down"\n"3" = "mac:screenshot"\n[mode_actions.STUDY]\n"1" = "website:chatgpt"\n"2" = "app:notes"\n"3" = "app:reminders"\n'''
MODES = ("LAUNCHER", "MEDIA", "MAC CONTROL", "STUDY")
DEFAULT_MODE_ACTIONS = {
    "LAUNCHER": {"1": "website:chatgpt", "2": "app:antigravity", "3": "website:spotify", "4": "website:discord"},
    "MEDIA": {"1": "media:play_pause", "2": "media:next", "3": "media:previous"},
    "MAC CONTROL": {"1": "mac:volume_up", "2": "mac:volume_down", "3": "mac:screenshot"},
    "STUDY": {"1": "website:chatgpt", "2": "app:notes", "3": "app:reminders"},
}

@dataclass(frozen=True)
class Settings:
    default_mode: str = "LAUNCHER"
    tap_gap: float = 0.55
    min_tap_gap: float = 0.12
    quick_double_gap: float = 0.28
    sensitivity: float = 0.12
    applications: dict[str, str] = field(default_factory=lambda: {"antigravity": "Antigravity IDE", "notes": "Notes", "reminders": "Reminders"})
    websites: dict[str, str] = field(default_factory=lambda: {"chatgpt": "https://chatgpt.com", "spotify": "https://open.spotify.com", "discord": "https://discord.com/app"})
    media_browser: str = "Brave Browser"
    mode_actions: dict[str, dict[str, str]] = field(default_factory=lambda: {k: v.copy() for k, v in DEFAULT_MODE_ACTIONS.items()})

def load_settings(path: Path | None = None) -> Settings:
    path = path or CONFIG_PATH
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(SAMPLE_CONFIG, encoding="utf-8")
    try:
        raw = tomllib.loads(path.read_text(encoding="utf-8"))
        general, gestures, sound = raw.get("general", {}), raw.get("gestures", {}), raw.get("sound", {})
        result = Settings(
            default_mode=str(general.get("default_mode", "LAUNCHER")).upper(),
            tap_gap=float(gestures.get("tap_gap", .55)), min_tap_gap=float(gestures.get("min_tap_gap", .12)),
            quick_double_gap=float(gestures.get("quick_double_gap", .28)), sensitivity=float(sound.get("sensitivity", .12)),
            applications={**{"antigravity": "Antigravity IDE", "notes": "Notes", "reminders": "Reminders"}, **raw.get("applications", {})},
            websites={**{"chatgpt": "https://chatgpt.com", "spotify": "https://open.spotify.com", "discord": "https://discord.com/app"}, **raw.get("websites", {})},
            media_browser=str(raw.get("media", {}).get("browser", "Brave Browser")),
            mode_actions={**{k: v.copy() for k, v in DEFAULT_MODE_ACTIONS.items()}, **{str(mode).upper(): {**DEFAULT_MODE_ACTIONS.get(str(mode).upper(), {}), **{str(key): str(value) for key, value in mappings.items()}} for mode, mappings in raw.get("mode_actions", {}).items()}},
        )
    except (ValueError, TypeError) as exc:
        raise ValueError(f"Invalid TOML configuration in {path}: {exc}") from exc
    if result.default_mode not in MODES:
        raise ValueError(f"general.default_mode must be one of {', '.join(MODES)}")
    if not (0 < result.min_tap_gap < result.tap_gap) or not (0 < result.quick_double_gap < result.tap_gap):
        raise ValueError("Gesture timings must be positive and quick_double_gap/min_tap_gap less than tap_gap")
    if not (0 < result.sensitivity <= 1):
        raise ValueError("sound.sensitivity must be between 0 and 1")
    return result
