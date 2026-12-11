# Narration for the 5-minute video: bm_george (British), IPA overrides for medical terms
import os, re, sys, json, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
from script3 import SEGMENTS, PRON

OUT = "build3"; os.makedirs(OUT, exist_ok=True)
SPEED = float(sys.argv[1]) if len(sys.argv) > 1 else 1.0
k = Kokoro("/opt/kokoro/kokoro-v1.0.onnx", "/opt/kokoro/voices-v1.0.bin")
VOICE, LANG = "bm_george", "en-gb"
KEYS = sorted(PRON, key=len, reverse=True)
PAT = re.compile(r"(?<![\w-])(" + "|".join(map(re.escape, KEYS)) + r")(?![\w])")
def to_phonemes(text):
    out, pos = [], 0
    for m in PAT.finditer(text):
        if m.start() > pos: out.append(k.tokenizer.phonemize(text[pos:m.start()], LANG))
        out.append(PRON[m.group(1)]); pos = m.end()
    if pos < len(text): out.append(k.tokenizer.phonemize(text[pos:], LANG))
    joined = " ".join(p.strip() for p in out if p.strip())
    return re.sub(r"\s+([,.;:!?])", r"\1", joined)

durs = []; n = len(SEGMENTS)
for i, (si, hi, text) in enumerate(SEGMENTS):
    ph = to_phonemes(text)
    audio, sr = k.create(ph, voice=VOICE, speed=SPEED, lang=LANG, is_phonemes=True)
    new_section = i + 1 < n and SEGMENTS[i + 1][0] != si
    pause_after = 1.1 if new_section else (0.6 if hi == -1 else 0.5)
    lead = 0.5 if i == 0 else 0.0
    tail = 1.5 if i == n - 1 else 0.0
    audio = np.concatenate([np.zeros(int(sr * lead)), audio, np.zeros(int(sr * (pause_after + tail)))]).astype("float32")
    sf.write(f"{OUT}/a{i:02d}.wav", audio, sr)
    durs.append(len(audio) / sr)
    print(i, round(durs[-1], 1), ph if "ˌiː" in ph or "ɪdˈiːmə" in ph else "")
json.dump(durs, open(f"{OUT}/durs.json", "w"))
print("total", round(sum(durs), 1))
