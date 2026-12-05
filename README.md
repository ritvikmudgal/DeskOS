# DeskOS

**Your desk. Your commands. Your control.**

DeskOS is an open-source acoustic gesture controller that transforms ordinary desk surfaces into programmable shortcuts. It listens for sharp sounds through the built-in microphone and maps tap counts to actions on macOS.

> **Status:** early release. DeskOS has been exercised with automated tests, but live microphone calibration and every macOS permission flow still need validation on each user's Mac.

## Features

- Four modes: Launcher, Media, Mac Control, and Study.
- Single through five-tap mappings, including quick double-tap mode switching.
- Editable TOML config generated at `~/.config/deskos/config.toml` on first launch.
- `--dry-run` for gesture recognition without running actions.
- No recording storage, telemetry, or network requests.

## How it works

The audio callback computes the root-mean-square amplitude of each microphone buffer. A threshold crossing is registered as a tap, with a quiet interval re-arming the detector. Once the tap sequence has been quiet for the configured gesture window, the gesture recognizer distinguishes a quick double tap from a normal two-tap action. The dispatcher selects the current mode and invokes a small macOS system adapter.

## Install

DeskOS requires Python 3.11 or newer. Live microphone and system actions currently require macOS. On macOS:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install deskos
deskos
```

Run `deskos --help` for options. To install from a source checkout, use `python -m pip install .`.

## Gestures

| Gesture | Launcher | Media | Mac Control | Study |
|---|---|---|---|---|
| 1 tap | Open ChatGPT | Play/Pause | Increase volume | Open ChatGPT |
| 2 slow taps | Open Antigravity IDE | Next track | Decrease volume | Open Notes |
| 2 quick taps | Switch to next mode | Switch to next mode | Switch to next mode | Switch to next mode |
| 3 taps | Open Spotify Web | Previous track | Screenshot to Desktop | Open Reminders |
| 4 taps | Open Discord Web | — | — | — |
| 5 taps | Exit DeskOS | Exit DeskOS | Exit DeskOS | Exit DeskOS |

Mode order: Launcher → Media → Mac Control → Study → Launcher. Tap grouping ends after `tap_gap`; a quick double tap means its interval is at most `quick_double_gap`.

## Configuration

The first run creates `~/.config/deskos/config.toml`. Example:

```toml
[general]
default_mode = "LAUNCHER"

[gestures]
tap_gap = 0.55
min_tap_gap = 0.12
quick_double_gap = 0.28

[sound]
sensitivity = 0.12

[applications]
antigravity = "Antigravity IDE"
notes = "Notes"
reminders = "Reminders"

[websites]
chatgpt = "https://chatgpt.com"
spotify = "https://open.spotify.com"
discord = "https://discord.com/app"

[media]
browser = "Brave Browser"

[mode_actions.LAUNCHER]
"1" = "website:chatgpt"
"2" = "app:antigravity"
"3" = "website:spotify"
"4" = "website:discord"

[mode_actions."MAC CONTROL"]
"1" = "mac:volume_up"
"2" = "mac:volume_down"
"3" = "mac:screenshot"
```

Sensitivity is RMS amplitude from 0 to 1. Lower it if desk taps do not register; raise it if room noise triggers taps. Keep `min_tap_gap` and `quick_double_gap` below `tap_gap`. Per-mode action keys accept `website:<website-key>`, `app:<application-key>`, `media:play_pause`, `media:next`, `media:previous`, `mac:volume_up`, `mac:volume_down`, and `mac:screenshot`.

## Permissions and known limitations

- macOS may ask for microphone permission. Enable it in System Settings → Privacy & Security → Microphone.
- Media gestures send Spotify Web keyboard shortcuts to Brave through Apple System Events. Brave and the Spotify tab must be available, and the Spotify tab must have focus for reliable handling. Grant Accessibility permission to the terminal or Python host if macOS blocks simulated keystrokes. Browser focus can make media controls less reliable than native media key integration; DeskOS does not control the native Spotify app.
- Volume and screenshots use `osascript` and `screencapture`; macOS privacy settings can affect them.
- Acoustic thresholds depend on the desk, microphone, and room. The detector is amplitude-based, not a trained classifier, so loud non-tap sounds may be recognized.
- Live actions are macOS-only. Linux and Windows support, GUI dashboard, custom profiles, spatial detection, and plugins are future work. Spatial detection is not implemented.
- A `.app`/`.dmg` is feasible later with PyInstaller or Briefcase, but would need microphone permission metadata, macOS signing/notarization, and real-device testing. It is not needed for the Python package.

## Troubleshooting

- **No taps detected:** check microphone permission, select a working input device, and reduce `sound.sensitivity`.
- **False taps:** raise sensitivity and increase physical distance from fans/speakers.
- **Spotify shortcut missed:** focus the Spotify Web tab in Brave and confirm Accessibility permission for the running host.
- **Command missing:** verify Python 3.11+ and that the active environment contains the `deskos` install.
- **Unsupported OS:** use `deskos --dry-run`; live system integrations currently need macOS.

## Development

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[dev]'
pytest
python -m build
```

The package separates audio detection, pure gesture recognition, mode dispatch, configuration, and operating-system actions. Tests mock macOS commands. `desk.py.legacy` preserves the original prototype for reference; the old virtual environment is intentionally not part of source distributions.

## Release preparation

GitHub Actions runs tests and builds sdist/wheel artifacts. For a GitHub release, review the changelog, run tests and `python -m build`, create a version tag (for example `v0.1.0`), push the tag, then attach the generated `dist/*` files to a GitHub Release. For PyPI, verify the project name is available, configure Trusted Publishing or a scoped token, then run `python -m twine upload dist/*` (or use the trusted publishing workflow you configure). Never upload credentials to the repository. No publish, repository creation, push, or release has been performed by this preparation.

The Python distribution name `deskos` was not found in targeted PyPI web search results on 2026-12-05; PyPI availability is ultimately determined at upload time and should be checked again before publishing.

## Download statistics and privacy

PyPI and GitHub provide aggregate package/release download counts in their project interfaces. DeskOS makes no opt-in or default usage analytics requests. It never uploads microphone audio or usage events.

## Demo

<!-- Add a short demo recording or screenshot after validating on a supported Mac. -->

## License

MIT. See [LICENSE](LICENSE).
