"""Command line interface."""
import argparse
import logging
import platform
import time
import numpy as np
from deskos.audio.detector import AudioTapDetector
from deskos.audio.gestures import GestureDispatcher, GestureRecognizer
from deskos.config.settings import MODES, load_settings
from deskos.modes.actions import ActionDispatcher

def main():
    parser = argparse.ArgumentParser(prog="deskos", description="Acoustic desk gesture controller")
    parser.add_argument("--dry-run", action="store_true", help="recognize gestures without system actions")
    parser.add_argument("--debug", action="store_true")
    args = parser.parse_args()
    logging.basicConfig(level=logging.DEBUG if args.debug else logging.INFO, format="%(levelname)s %(message)s")
    if platform.system() != "Darwin" and not args.dry_run:
        parser.error("live microphone and macOS actions currently require macOS; use --dry-run elsewhere")
    settings = load_settings(); recognizer = GestureRecognizer(settings.tap_gap, settings.quick_double_gap)
    actions = ActionDispatcher(settings, args.dry_run)
    dispatcher = GestureDispatcher(settings.default_mode, MODES, actions.dispatch)
    detector = AudioTapDetector(settings.sensitivity, settings.min_tap_gap, recognizer.add_tap)
    print(f"DeskOS listening in {dispatcher.mode}. Config: {settings}")
    if args.dry_run: print("Dry-run: actions are printed; tap the desk to exercise recognition.")
    try:
        import sounddevice as sd
        with sd.InputStream(channels=1, samplerate=44100, callback=detector.sounddevice_callback, blocksize=1024):
            while True:
                time.sleep(.03)
                gesture = recognizer.pop_gesture(time.monotonic())
                if gesture:
                    count, quick = gesture
                    if dispatcher.dispatch(count, quick): break
                    print(f"Recognized {count} tap(s); mode: {dispatcher.mode}")
    except KeyboardInterrupt:
        pass
    except Exception as exc:
        logging.error("DeskOS stopped: %s", exc)
        raise SystemExit(1) from exc
    print("DeskOS stopped.")
