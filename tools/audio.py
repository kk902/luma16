"""Optional audio generation only. Requires espeakng-loader==0.2.4."""
import ctypes as c
from pathlib import Path
import wave

import espeakng_loader as loader
from tools.sounds import SYLLABLES


def main():
    lib = loader.load_library()
    rate = lib.espeak_Initialize(2, 0, loader.get_data_path().encode(), 0)
    if rate <= 0 or lib.espeak_SetVoiceByName(b"es") != 0:
        raise RuntimeError("eSpeak initialization failed")
    parts = []

    @c.CFUNCTYPE(c.c_int, c.c_void_p, c.c_int, c.c_void_p)
    def collect(buf, size, events):
        if buf and size:
            parts.append(c.string_at(buf, size * 2))
        return 0

    lib.espeak_SetSynthCallback(collect)
    lib.espeak_SetParameter(1, 110, 0)
    path = Path(__file__).resolve().parents[1] / "audio/syllables.wav"
    with wave.open(str(path), "wb") as wav:
        wav.setparams((1, 2, rate, 0, "NONE", "NONE"))
        for s in SYLLABLES:
            parts.clear()
            text = ("[['" + s.replace("y", "j") + "]]").encode()
            if lib.espeak_Synth(text, len(text)+1, 0, 1, 0, 0x101, None, None):
                raise RuntimeError(s)
            data = b"".join(parts)
            if not any(data):
                raise RuntimeError("silent output " + s)
            wav.writeframes(data + bytes(rate // 4 * 2))
    lib.espeak_Terminate()


if __name__ == "__main__":
    main()
