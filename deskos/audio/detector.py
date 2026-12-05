"""Microphone RMS tap detector."""
import logging
import time
import numpy as np

log = logging.getLogger(__name__)

class AudioTapDetector:
    def __init__(self, sensitivity: float, minimum_gap: float, callback):
        self.sensitivity, self.minimum_gap, self.callback = sensitivity, minimum_gap, callback
        self.armed, self.last_tap = True, 0.0
    def process(self, samples, now: float | None = None):
        now = time.monotonic() if now is None else now
        level = float(np.sqrt(np.mean(np.square(samples))))
        if level > self.sensitivity and self.armed and now - self.last_tap >= self.minimum_gap:
            self.armed, self.last_tap = False, now
            self.callback(now)
        elif level < self.sensitivity * .4:
            self.armed = True
    def sounddevice_callback(self, indata, frames, time_info, status):
        if status:
            log.warning("Audio stream: %s", status)
        self.process(indata)
