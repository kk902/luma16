"""Build pronunciation assets offline. Model files and dependencies: spec/sounds.md."""
import argparse
import json
from pathlib import Path
import wave

import numpy as np
import onnxruntime as ort

from luma16 import ROOT, read_table
from tools.sounds import SYLLABLES

RATE = 24000
VOICE = "if_sara"


def silence(ms):
    return np.zeros(ms * RATE // 1000, dtype=np.float32)


def synth(model, vocab, voice, form):
    phones = form.replace("y", "j").replace("g", "ɡ")
    # Sustain the stressed vowel in isolated syllables, without changing its pitch.
    single = form in SYLLABLES
    first = next(i for i, ch in enumerate(phones) if ch in "aeiou")
    phones = phones[:first] + "ˈ" + phones[first:] + ("ː" if single else "") + "."
    ids = [vocab[p] for p in phones]
    inputs = {"tokens": np.array([[0, *ids, 0]], dtype=np.int64),
              "style": voice[len(ids)].reshape(1, 256),
              "speed": np.array([0.77 if single else 0.85], dtype=np.float32)}
    samples = model.run(None, inputs)[0].flatten()
    if not np.isfinite(samples).all():
        raise ValueError("invalid synthesis " + form)
    active = np.flatnonzero(np.abs(samples) > 0.002)
    if len(active) < RATE // 25:
        raise ValueError("silent output " + form)
    # Retain low-level onsets, especially /h/ and /f/, and fade only the edges.
    samples = samples[max(0, active[0]-1920):active[-1]+1920].copy()
    ramp = np.linspace(0, 1, 120)
    samples[:120] *= ramp
    samples[-120:] *= ramp[::-1]
    rms = np.sqrt(np.mean(samples[samples**2 > 0.000004]**2))
    samples *= min(0.12 / rms, 0.86 / np.max(np.abs(samples)))
    return np.concatenate((silence(120), samples, silence(180)))


def write(path, samples):
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as out:
        out.setparams((1, 2, RATE, 0, "NONE", "NONE"))
        out.writeframes(np.round(samples * 32767).astype("<i2").tobytes())


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("models", type=Path)
    args = cli.parse_args()
    config = json.loads((args.models / "config.json").read_text())
    model = ort.InferenceSession(str(args.models / "kokoro.onnx"), providers=["CPUExecutionProvider"])
    with np.load(args.models / "voices.bin", allow_pickle=False) as voices:
        voice = voices[VOICE]
    track = []
    stimuli = {w for row in read_table("benchmarks/listening.tsv") for w in row.values()}
    for index, form in enumerate(list(SYLLABLES) + sorted(stimuli)):
        data = synth(model, config["vocab"], voice, form)
        print(form, round(len(data)/RATE, 3), flush=True)
        if form in SYLLABLES:
            write(ROOT / "docs/sounds" / (form + ".wav"), data)
            track.extend([data, silence(750 if index % 5 == 4 else 350)])
        else:
            write(ROOT / "docs/drill" / (form + ".wav"), data)
    write(ROOT / "audio/syllables.wav", np.concatenate(track))


if __name__ == "__main__":
    main()
