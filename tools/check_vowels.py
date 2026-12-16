"""Check the sustained vowel in each clip. Not a consonant or intelligibility test."""
import wave

import numpy as np
from scipy.linalg import solve_toeplitz
from scipy.signal import correlate, find_peaks, lfilter, resample_poly

from luma16 import ROOT
from tools.sounds import SYLLABLES

# F1/F2 acceptance windows (Hz) for this particular teaching voice.
BANDS = {
    "a": ((680, 980), (1220, 1660)),
    "e": ((390, 600), (1710, 2170)),
    "i": ((190, 380), (2070, 2630)),
    "o": ((450, 670), (680, 1120)),
    "u": ((220, 420), (580, 1080)),
}


def formants(window):
    y = lfilter([1, -0.97], [1], window) * np.hamming(len(window))
    corr = np.correlate(y, y, "full")[len(y)-1:]
    if corr[0] < 1e-9:
        return []
    coeffs = solve_toeplitz(corr[:12], -corr[1:13])
    poles = np.roots(np.r_[1, coeffs])
    return sorted(round(np.angle(p)*5000/np.pi) for p in poles
                  if np.angle(p) > 0.11 and abs(p) > 0.84)[:2]


def inspect(path):
    with wave.open(str(path)) as src:
        samples = np.frombuffer(src.readframes(src.getnframes()), "<i2") / 32768
        audio = resample_poly(samples, 10000, src.getframerate())
    active = np.flatnonzero(np.abs(audio) > 0.01)
    if not len(active):
        return []
    audio = audio[active[0]:active[-1]+1]
    # Include the edges of bare vowels. Skip consonant transitions elsewhere.
    start = 0 if len(path.stem) == 1 else max(0, len(audio)-3200)
    if len(audio)-start < 2600:
        return []
    return [formants(audio[i:i+450]) for i in np.linspace(start, len(audio)-450, 9).astype(int)]


def voiced_pitch(path):
    """Check for a silent fallback to the low default voice on long vowels."""
    with wave.open(str(path)) as src:
        rate = src.getframerate()
        samples = np.frombuffer(src.readframes(src.getnframes()), "<i2").astype(float)
    end = np.flatnonzero(np.abs(samples) > 400)[-1]
    pitches = []
    for start in range(end - 7200, end - 1700, 500):
        frame = samples[start:start+1400]
        corr = correlate(frame, frame)[len(frame)-1:]
        peaks = find_peaks(corr[75:320])[0] + 75
        if len(peaks):
            pitches.append(rate / peaks[np.argmax(corr[peaks])])
    return float(np.median(pitches)) if pitches else 0.0


def main():
    failed = []
    for form in SYLLABLES:
        path = ROOT / "docs/sounds" / (form + ".wav")
        estimates = inspect(path)
        if len(form) == 1 and estimates and not 175 <= voiced_pitch(path) <= 240:
            raise SystemExit(f"Unexpected pitch for {form}: check the installed voice")
        bands = BANDS[form[-1]]
        valid = sum(len(pair) == 2 and all(lo <= f <= hi for f, (lo, hi) in zip(pair, bands))
                    for pair in estimates)
        if valid < 8:
            failed.append(form)
            print(form, estimates)
    if failed:
        raise SystemExit("Review: " + ", ".join(failed))
    print("60 sustained vowels passed (9 windows per recording)")


if __name__ == "__main__":
    main()
