"""Rebuild local listening stimuli with espeakng-loader==0.2.4."""
import ctypes as c
import wave

import espeakng_loader as loader
from luma16 import ROOT, read_table


def main():
    lib = loader.load_library()
    rate = lib.espeak_Initialize(2, 0, loader.get_data_path().encode(), 0)
    if rate <= 0 or lib.espeak_SetVoiceByName(b"es"):
        raise RuntimeError("eSpeak initialization failed")
    frames = []

    @c.CFUNCTYPE(c.c_int, c.c_void_p, c.c_int, c.c_void_p)
    def collect(buf, size, events):
        if buf and size:
            frames.append(c.string_at(buf, size * 2))
        return 0

    lib.espeak_SetSynthCallback(collect)
    lib.espeak_SetParameter(1, 125, 0)
    dest = ROOT / "docs/drill"
    dest.mkdir(exist_ok=True)
    items = read_table("benchmarks/listening.tsv")
    for form in sorted({w for row in items for w in row.values()}):
        frames.clear()
        text = ("[['" + form + "]]").encode()
        if lib.espeak_Synth(text, len(text)+1, 0, 1, 0, 0x101, None, None):
            raise RuntimeError(form)
        sound = b"".join(frames)
        if not any(sound):
            raise RuntimeError("silent output " + form)
        with wave.open(str(dest / (form + ".wav")), "wb") as wav:
            wav.setparams((1, 2, rate, 0, "NONE", "NONE"))
            wav.writeframes(sound)
    lib.espeak_Terminate()


if __name__ == "__main__":
    main()
