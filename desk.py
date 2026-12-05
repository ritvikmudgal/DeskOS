
import sounddevice as sd
import numpy as np
import subprocess
import time
from pathlib import Path

# DESKOS CONFIG
THRESHOLD = 0.12
TAP_GAP = 0.55
MIN_TAP_GAP = 0.12
QUICK_DOUBLE_GAP = 0.28

MODES = ["LAUNCHER", "MEDIA", "MAC CONTROL", "STUDY"]
current_mode = "LAUNCHER"

tap_count = 0
first_tap = 0
last_tap = 0
last_trigger = 0
armed = True


# SYSTEM UTILITIES

def run(command):
    try:
        subprocess.Popen(command)
    except Exception as e:
        print(f"Error: {e}")


def open_url(url):
    run(["open", url])


def open_app(app):
    run(["open", "-a", app])


def speak(message):
    run(["say", message])


# LAUNCHER

def launcher(count):
    actions = {
        1: ("ChatGPT", lambda: open_url("https://chatgpt.com")),
        2: ("Antigravity", lambda: open_app("Antigravity IDE")),
        3: ("Spotify", lambda: open_url("https://open.spotify.com")),
        4: ("Discord", lambda: open_url("https://discord.com/app"))
    }

    if count in actions:
        name, action = actions[count]
        action()
        print(f"Opening {name}")


# MEDIA
# Uses Brave keyboard shortcuts as a provisional approach.
# Browser must be focused and Spotify Web must be active.

def media(count):
    import pyautogui

    actions = {
        1: ("Play/Pause", "space"),
        2: ("Next Track", "shift+n"),
        3: ("Previous Track", "shift+p")
    }

    if count in actions:
        name, key = actions[count]
        try:
            if "+" in key:
                keys = key.split("+")
                pyautogui.hotkey(*keys)
            else:
                pyautogui.press(key)

            print(f"Media: {name}")
        except Exception as e:
            print(f"Media error: {e}")


# MAC CONTROL

def mac_control(count):
    if count == 1:
        run(["osascript", "-e",
             "set volume output volume ((output volume of (get volume settings)) + 10)"])
        print("Volume increased")

    elif count == 2:
        run(["osascript", "-e",
             "set volume output volume ((output volume of (get volume settings)) - 10)"])
        print("Volume decreased")

    elif count == 3:
        filename = f"DeskOS-{int(time.time())}.png"
        path = str(Path.home() / "Desktop" / filename)
        run(["screencapture", "-x", path])
        print(f"Screenshot saved: {filename}")


# STUDY

def study(count):
    actions = {
        1: ("ChatGPT", lambda: open_url("https://chatgpt.com")),
        2: ("Notes", lambda: open_app("Notes")),
        3: ("Reminders", lambda: open_app("Reminders"))
    }

    if count in actions:
        name, action = actions[count]
        action()
        print(f"Study: {name}")


# MODE SWITCH

def switch_mode():
    global current_mode

    index = MODES.index(current_mode)
    current_mode = MODES[(index + 1) % len(MODES)]

    print(f"\nACTIVE MODE: {current_mode}\n")
    speak(current_mode + " mode")


# EXECUTE

def execute_gesture(count):
    print(f"Recognized {count} taps | Mode: {current_mode}")

    if count == 5:
        print("DeskOS shutting down")
        raise KeyboardInterrupt

    if current_mode == "LAUNCHER":
        launcher(count)
    elif current_mode == "MEDIA":
        media(count)
    elif current_mode == "MAC CONTROL":
        mac_control(count)
    elif current_mode == "STUDY":
        study(count)


# MICROPHONE CALLBACK

def callback(indata, frames, time_info, status):
    global tap_count, first_tap
    global last_tap, last_trigger, armed

    volume = np.sqrt(np.mean(indata ** 2))
    now = time.time()

    if volume > THRESHOLD and armed:
        if now - last_trigger > MIN_TAP_GAP:

            if tap_count == 0:
                first_tap = now

            tap_count += 1
            last_tap = now
            last_trigger = now
            armed = False

            print(f"Tap {tap_count}")

    if volume < THRESHOLD * 0.4:
        armed = True


# MAIN

def main():
    global tap_count, first_tap

    print("\nDESKOS v1.2")
    print("Default mode: LAUNCHER")
    print("1: ChatGPT | 2: Antigravity")
    print("3: Spotify | 4: Discord")
    print("Quick double tap: Switch mode")
    print("5 taps: Exit\n")

    speak("DeskOS launcher mode")

    try:
        with sd.InputStream(
            channels=1,
            samplerate=44100,
            callback=callback,
            blocksize=1024
        ):
            while True:
                time.sleep(0.03)

                if tap_count and time.time() - last_tap > TAP_GAP:
                    count = tap_count
                    interval = last_tap - first_tap

                    tap_count = 0
                    first_tap = 0

                    if count == 2 and interval <= QUICK_DOUBLE_GAP:
                        switch_mode()
                    else:
                        execute_gesture(count)

    except KeyboardInterrupt:
        print("\nDeskOS stopped.")

    except Exception as e:
        print(f"\nDeskOS error: {e}")


if __name__ == "__main__":
    main()
