import os, re, subprocess, numpy as np, soundfile as sf, io
from PIL import Image, ImageDraw, ImageFont
import cairosvg
from kokoro_onnx import Kokoro
import sys
from script2 import SLIDES, SEGMENTS, PRON

OUT = "build2"; os.makedirs(OUT, exist_ok=True)
W, H = 1080, 1920
F = "/usr/share/fonts/opentype/inter/"
def font(name, size): return ImageFont.truetype(F + name, size)
TEAL1, TEAL2, TEAL3 = (0, 84, 107), (10, 143, 168), (39, 179, 166)
RED = (214, 69, 69)
BG = (248, 246, 250)

# --- icon
def icon(path, size, color="#FFFFFF"):
    svg = open(path).read().replace('<path ', f'<path fill="{color}" ')
    png = cairosvg.svg2png(bytestring=svg.encode(), output_width=size, output_height=size)
    return Image.open(io.BytesIO(png)).convert("RGBA")
HEART = icon("/tmp/ms/pkg/package/rounded/cardiology-fill.svg", 96)
HEART_BIG = icon("/tmp/ms/pkg/package/rounded/cardiology-fill.svg", 420, "#FFFFFF")

def gradient(w, h, cols):
    x = np.linspace(0, 1, w)[None, :]; y = np.linspace(0, 1, h)[:, None]
    t = np.clip((x * 0.6 + y * 0.4), 0, 1)
    c0, c1, c2 = [np.array(c, float) for c in cols]
    a = np.where(t[..., None] < 0.5, c0 + (c1 - c0) * (t[..., None] * 2), c1 + (c2 - c1) * ((t[..., None] - 0.5) * 2))
    return Image.fromarray(a.astype("uint8"), "RGB")

def wrap(d, text, f, maxw):
    words, lines, cur = text.split(), [], ""
    for w_ in words:
        t = (cur + " " + w_).strip()
        if d.textlength(t, font=f) <= maxw: cur = t
        else: lines.append(cur); cur = w_
    if cur: lines.append(cur)
    return lines

def title_slide(seg_i, n):
    img = gradient(W, H, [TEAL1, TEAL2, TEAL3]).convert("RGBA")
    ov = Image.new("RGBA", (W, H)); ov.paste(HEART_BIG, (W - 380, H - 600), HEART_BIG)
    ov = Image.fromarray((np.array(ov) * np.array([1, 1, 1, 0.12])).astype("uint8"))
    img = Image.alpha_composite(img, ov)
    d = ImageDraw.Draw(img)
    badge = Image.new("RGBA", (180, 180)); bd = ImageDraw.Draw(badge)
    bd.rounded_rectangle([0, 0, 179, 179], 50, fill=RED); badge.paste(HEART.resize((110, 110)), (35, 35), HEART.resize((110, 110)))
    img.paste(badge, (90, 560), badge)
    d.text((90, 790), "MY CPG  ·  CARDIOVASCULAR", font=font("Inter-SemiBold.otf", 38), fill=(255, 255, 255, 210))
    d.multiline_text((90, 860), SLIDES[0][0], font=font("InterDisplay-Bold.otf", 112), fill="white", spacing=10)
    d.text((90, 1150), SLIDES[0][1], font=font("Inter-Medium.otf", 46), fill=(255, 255, 255, 230))
    d.text((90, 1700), "Key points for revision", font=font("Inter-Regular.otf", 36), fill=(255, 255, 255, 200))
    return img.convert("RGB")

def content_slide(si, hi, seg_i, n):
    title, kicker, bullets = SLIDES[si]
    img = Image.new("RGB", (W, H), BG)
    head = gradient(W, 470, [TEAL1, TEAL2, TEAL3])
    img.paste(head, (0, 0))
    d = ImageDraw.Draw(img)
    badge = Image.new("RGBA", (120, 120)); bd = ImageDraw.Draw(badge)
    bd.rounded_rectangle([0, 0, 119, 119], 34, fill=RED); h = HEART.resize((76, 76)); badge.paste(h, (22, 22), h)
    img.paste(badge, (70, 110), badge)
    d.text((215, 118), "HYPERTENSION · 5TH ED. 2018", font=font("Inter-SemiBold.otf", 32), fill=(220, 240, 245))
    d.text((215, 160), f"Part {si} of {len(SLIDES) - 1}", font=font("Inter-Medium.otf", 32), fill=(200, 230, 235))
    d.text((70, 270), title, font=font("InterDisplay-Bold.otf", 92), fill="white")
    d.text((72, 385), kicker, font=font("Inter-Medium.otf", 40), fill=(225, 245, 248))
    y = 540
    fb = font("Inter-Medium.otf", 46); fbb = font("Inter-SemiBold.otf", 48)
    shown = len(bullets) if hi < 0 and si == len(SLIDES) - 1 and False else (hi + 1 if hi >= 0 else 0)
    for i, b in enumerate(bullets[:shown]):
        cur = i == hi
        f_ = fbb if cur else fb
        lines = wrap(d, b, f_, W - 70 * 2 - 120)
        bh = 52 * len(lines) + 56
        if cur:
            d.rounded_rectangle([60, y, W - 60, y + bh], 30, fill=(253, 236, 236), outline=RED, width=4)
        else:
            d.rounded_rectangle([60, y, W - 60, y + bh], 30, fill=(255, 255, 255), outline=(228, 224, 232), width=2)
        d.ellipse([92, y + 34, 116, y + 58], fill=RED if cur else (170, 170, 180))
        d.multiline_text((140, y + 26), "\n".join(lines), font=f_, fill=(30, 25, 35) if cur else (90, 88, 98), spacing=8)
        y += bh + 22
    # progress
    d.rounded_rectangle([70, H - 120, W - 70, H - 108], 6, fill=(225, 222, 230))
    d.rounded_rectangle([70, H - 120, 70 + int((W - 140) * (seg_i + 1) / n), H - 108], 6, fill=TEAL2)
    d.text((70, H - 90), "MY CPG · Revision aid, check the official CPG", font=font("Inter-Regular.otf", 28), fill=(140, 136, 148))
    return img

# --- audio
k = Kokoro("/opt/kokoro/kokoro-v1.0.onnx", "/opt/kokoro/voices-v1.0.bin")
voice = "bm_george"
LANG = "en-gb"
KEYS = sorted(PRON, key=len, reverse=True)
PAT = re.compile(r"\b(" + "|".join(map(re.escape, KEYS)) + r")\b")
def to_phonemes(text):
    out, pos = [], 0
    for m in PAT.finditer(text):
        if m.start() > pos: out.append(k.tokenizer.phonemize(text[pos:m.start()], LANG))
        out.append(PRON[m.group(1)]); pos = m.end()
    if pos < len(text): out.append(k.tokenizer.phonemize(text[pos:], LANG))
    joined = " ".join(p.strip() for p in out if p.strip())
    return re.sub(r"\s+([,.;:!?])", r"\1", joined)
lines = []
n = len(SEGMENTS)
prev_slide = None
for i, (si, hi, text) in enumerate(SEGMENTS):
    ph = to_phonemes(text)
    print("   ", ph)
    audio, sr = k.create(ph, voice=voice, speed=1.03, lang=LANG, is_phonemes=True)
    pause_after = 1.0 if (i + 1 < n and SEGMENTS[i + 1][0] != si) else 0.45
    lead = 0.35 if i == 0 else 0.0
    audio = np.concatenate([np.zeros(int(sr * lead)), audio, np.zeros(int(sr * pause_after))]).astype("float32")
    sf.write(f"{OUT}/a{i:02d}.wav", audio, sr)
    img = title_slide(i, n) if si == 0 else content_slide(si, hi, i, n)
    img.save(f"{OUT}/s{i:02d}.png")
    dur = len(audio) / sr
    lines.append((f"s{i:02d}.png", dur))
    print(i, round(dur, 1))

with open(f"{OUT}/slides.txt", "w") as f:
    for p, dur in lines: f.write(f"file '{p}'\nduration {dur:.3f}\n")
    f.write(f"file '{lines[-1][0]}'\n")
with open(f"{OUT}/audio.txt", "w") as f:
    for i in range(n): f.write(f"file 'a{i:02d}.wav'\n")
print("total", round(sum(d for _, d in lines), 1))
