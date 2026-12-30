"""Voice level and direction from the computer's own microphones."""
import math

import numpy as np

SPEED_OF_SOUND = 343.0


def direction(left, right, rate, spacing):
    """Angle of the sound in degrees (+ = left, - = right), from the delay between 2 mics."""
    n = 2 * len(left)
    A, B = np.fft.rfft(left, n), np.fft.rfft(right, n)
    X = A * np.conj(B)
    f = np.fft.rfftfreq(n, 1 / rate)
    X = np.where((f > 200) & (f < 4000), X / (np.abs(X) + 1e-12), 0)
    up = 16  # finer than one audio sample
    cc = np.fft.irfft(X, n * up)
    m = max(1, int(spacing / SPEED_OF_SOUND * rate * up))
    cc = np.concatenate([cc[-m:], cc[:m + 1]])
    delay = (int(np.argmax(cc)) - m) / (rate * up)  # negative: reached the left mic first
    return math.degrees(math.asin(max(-1.0, min(1.0, -delay * SPEED_OF_SOUND / spacing))))


class Voice:
    def __init__(self, spacing=0.10, device=None):
        self.spacing = spacing
        self.level_db = -80.0
        self.angle = None      # None until a direction is known
        self.detected = False
        self.stereo = False
        self._floor = -50.0
        self._hold = 0
        self.error = ""
        self._stream = None
        try:
            import sounddevice as sd
            info = sd.query_devices(device, "input")
            channels = min(2, info["max_input_channels"])
            self.stereo = channels == 2
            self._rate = int(info["default_samplerate"])
            self._stream = sd.InputStream(device=device, channels=channels,
                                          samplerate=self._rate,
                                          blocksize=self._rate // 12, callback=self._on_audio)
            self._stream.start()
        except Exception as e:  # no microphone or no PortAudio: the arms still work
            self.error = f"No microphone: {e}"

    def _on_audio(self, data, frames, time_info, status):
        self.process(data)

    def process(self, data):
        x = data - data.mean(axis=0)
        db = 10 * math.log10(float(np.mean(x ** 2)) + 1e-9)
        self.level_db = db
        self._floor += (db - self._floor) * (0.2 if db < self._floor else 0.005)
        if db > self._floor + 10 and db > -60:
            self._hold = 6
            if x.shape[1] == 2:
                a = direction(x[:, 0], x[:, 1], self._rate, self.spacing)
                self.angle = a if self.angle is None else self.angle + 0.4 * (a - self.angle)
        else:
            self._hold = max(0, self._hold - 1)
        self.detected = self._hold > 0

    def close(self):
        if self._stream:
            self._stream.close()
