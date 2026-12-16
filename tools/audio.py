"""Build all recordings using explicit eSpeak NG phones, never text inference."""
import ctypes as c
import shutil
import wave
from pathlib import Path
from tempfile import TemporaryDirectory

import espeakng_loader as loader
import numpy as np
from scipy.signal import resample_poly

from luma16 import ROOT, read_table
from tools.sounds import SYLLABLES

RATE = 24000


def silence(ms):
    return np.zeros(ms * RATE // 1000, dtype=np.float32)


def command(form):
    phones = form.replace("y", "j")
    # eSpeak inline phonemes: stress the initial syllable, sustain isolated vowels.
    length = ":" if form in SYLLABLES else ""
    return ("[['" + phones + length + "]]").encode("ascii")


def normalized(raw, rate):
    source = np.frombuffer(raw, dtype=np.int16).astype(float) / 32768
    samples = resample_poly(source, RATE, rate)
    active = np.flatnonzero(np.abs(samples) > 0.002)
    if len(active) < RATE // 25:
        raise ValueError("silent output")
    samples = samples[max(0, active[0]-1200):active[-1]+1200].copy()
    # Short onset protects stop consonants. Taper the voiced tail without a click.
    samples[:120] *= np.linspace(0, 1, 120)
    end = active[-1] - max(0, active[0]-1200) + 1
    samples[end-1200:end] *= np.cos(np.linspace(0, np.pi/2, 1200))**2
    samples[end:] = 0
    rms = np.sqrt(np.mean(samples[samples**2 > 0.000004]**2))
    samples *= min(0.12 / rms, 0.86 / np.max(np.abs(samples)))
    return np.concatenate((silence(110), samples, silence(120)))


def write(path, samples):
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as out:
        out.setparams((1, 2, RATE, 0, "NONE", "NONE"))
        out.writeframes(np.round(samples * 32767).astype("<i2").tobytes())


def main():
    # Register the local voice in a temporary copy, never edit the installed package.
    with TemporaryDirectory() as tmp:
        data = Path(tmp) / "espeak-ng-data"
        shutil.copytree(loader.get_data_path(), data)
        shutil.copyfile(ROOT / "audio/luma-female", data / "voices/!v/luma")
        generate(data)


def generate(data):
    lib = loader.load_library()
    rate = lib.espeak_Initialize(2, 0, str(data).encode(), 0)
    if rate <= 0 or lib.espeak_SetVoiceByName(b"es+luma"):
        raise RuntimeError("eSpeak initialization failed")
    frames = []

    @c.CFUNCTYPE(c.c_int, c.c_void_p, c.c_int, c.c_void_p)
    def collect(buf, size, events):
        if buf and size:
            frames.append(c.string_at(buf, size * 2))
        return 0

    lib.espeak_SetSynthCallback(collect)

    def synth(form):
        frames.clear()
        text = command(form)
        if lib.espeak_Synth(text, len(text)+1, 0, 1, 0, 0x101, None, None):
            raise RuntimeError(form)
        return normalized(b"".join(frames), rate)

    try:
        lib.espeak_SetParameter(1, 85, 0)
        track = []
        for index, form in enumerate(SYLLABLES):
            clip = synth(form)
            write(ROOT / "docs/sounds" / (form + ".wav"), clip)
            track.extend([clip, silence(750 if index % 5 == 4 else 350)])
        write(ROOT / "audio/syllables.wav", np.concatenate(track))
        lib.espeak_SetParameter(1, 105, 0)
        for form in sorted({w for row in read_table("benchmarks/listening.tsv") for w in row.values()}):
            write(ROOT / "docs/drill" / (form + ".wav"), synth(form))
    finally:
        lib.espeak_Terminate()


if __name__ == "__main__":
    main()
