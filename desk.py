
import sounddevice as sd
import numpy as np
import subprocess
import time

THRESHOLD = 0.12
TAP_GAP = 0.45
COOLDOWN = 0.12

tap_count = 0
last_tap = 0
last_trigger = 0
armed = True


def execute_action(count):
    actions = {
        1: ("ChatGPT", ["open", "https://chatgpt.com"]),
        2: ("Photo Booth", ["open", "-a", "Photo Booth"]),
        3: ("Antigravity IDE", ["open", "-a", "Antigravity IDE"]),
        4: ("Spotify", ["open", "https://open.spotify.com"])
    }

    if count in actions:
        name, command = actions[count]
        try:
            subprocess.Popen(command)
            print(f"🚀 Opening {name}!")
        except Exception as e:
            print(f"❌ Error opening {name}: {e}")
    else:
        print(f"Unknown gesture: {count} taps")


def callback(indata, frames, time_info, status):
    global tap_count, last_tap, last_trigger, armed

    volume = np.sqrt(np.mean(indata ** 2))
    now = time.time()

    if volume > THRESHOLD and armed:
        if now - last_trigger > COOLDOWN:
            tap_count += 1
            last_tap = now
            last_trigger = now
            armed = False
            print(f"👆 Tap {tap_count}")

    if volume < THRESHOLD * 0.4:
        armed = True

print("🎧 Desk Macro Pad Active!")

with sd.InputStream(
    channels=1,
    samplerate=44100,
    callback=callback
):
    while True:
        time.sleep(0.03)

        if tap_count and time.time() - last_tap > TAP_GAP:
            count = tap_count
            tap_count = 0
            execute_action(count)
