# Slides + assembly for the 5-minute 3D video
import os, sys, json, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from script3 import SLIDES, SEGMENTS

IMG3D = sys.argv[1] if len(sys.argv) > 1 else "final3d"
OUT = "build3"; os.makedirs(OUT, exist_ok=True)
W, H = 1080, 1920
F = "/usr/share/fonts/opentype/inter/"
def font(name, size): return ImageFont.truetype(F + name, size)
TEAL1, TEAL2, TEAL3 = (0, 84, 107), (10, 143, 168), (39, 179, 166)
RED = (214, 69, 69); INK = (28, 26, 36); MUTED = (96, 94, 106)

def gradient(w, h, cols, diag=(0.6, 0.4)):
    x = np.linspace(0, 1, w)[None, :]; y = np.linspace(0, 1, h)[:, None]
    t = np.clip(x * diag[0] + y * diag[1], 0, 1)[..., None]
    c0, c1, c2 = [np.array(c, float) for c in cols]
    a = np.where(t < 0.5, c0 + (c1 - c0) * (t * 2), c1 + (c2 - c1) * ((t - 0.5) * 2))
    return Image.fromarray(a.astype("uint8"), "RGB")

def soft_bg():
    bg = gradient(W, H, [(246, 249, 252), (236, 244, 247), (228, 238, 244)], (0.3, 0.7)).convert("RGBA")
    glow = Image.new("RGBA", (W, H)); g = ImageDraw.Draw(glow)
    g.ellipse([-300, 900, 700, 1900], fill=(39, 179, 166, 40)); g.ellipse([600, -200, 1400, 600], fill=(10, 143, 168, 35))
    return Image.alpha_composite(bg, glow.filter(ImageFilter.GaussianBlur(120)))

cache = {}
def scene(name, size):
    key = (name, size)
    if key not in cache:
        im = Image.open(f"{IMG3D}/{name}.png").convert("RGBA")
        a = np.array(im).astype(float); h, w = a.shape[:2]
        yy, xx = np.mgrid[0:h, 0:w]; r = np.hypot((xx - w / 2) / (w / 2), (yy - h / 2) / (h / 2))
        a[..., 3] *= np.clip((1.0 - r) / 0.3, 0, 1) ** 1.5   # fade shadow-catcher edges
        im = Image.fromarray(a.astype("uint8"), "RGBA")
        cache[key] = im.resize((size, size), Image.LANCZOS)
    return cache[key]

def wrap(d, text, f, maxw):
    words, lines, cur = text.split(), [], ""
    for w_ in words:
        t = (cur + " " + w_).strip()
        if d.textlength(t, font=f) <= maxw: cur = t
        else: lines.append(cur); cur = w_
    if cur: lines.append(cur)
    return lines

def chip(d, xy, text, f, fill, color):
    x, y = xy; w = d.textlength(text, font=f)
    d.rounded_rectangle([x, y, x + w + 44, y + 58], 29, fill=fill); d.text((x + 22, y + 10), text, font=f, fill=color)

def footer(d, seg_i, n):
    d.rounded_rectangle([70, H - 120, W - 70, H - 108], 6, fill=(214, 222, 228))
    d.rounded_rectangle([70, H - 120, 70 + int((W - 140) * (seg_i + 1) / n), H - 108], 6, fill=TEAL2)
    d.text((70, H - 90), "MY CPG · Revision aid, check the official CPG", font=font("Inter-Regular.otf", 28), fill=(130, 136, 146))

def title_slide(seg_i, n):
    img = gradient(W, H, [TEAL1, TEAL2, TEAL3]).convert("RGBA")
    halo = Image.new("RGBA", (W, H)); ImageDraw.Draw(halo).ellipse([90, 200, 990, 1100], fill=(255, 255, 255, 70))
    img = Image.alpha_composite(img, halo.filter(ImageFilter.GaussianBlur(90)))
    hero = scene("heart", 980); img.alpha_composite(hero, (50, 140))
    d = ImageDraw.Draw(img)
    d.text((90, 1170), "MY CPG  ·  CARDIOVASCULAR", font=font("Inter-SemiBold.otf", 38), fill=(255, 255, 255, 215))
    d.multiline_text((90, 1235), SLIDES[0][0], font=font("InterDisplay-Bold.otf", 112), fill="white", spacing=10)
    d.text((90, 1525), SLIDES[0][1], font=font("Inter-Medium.otf", 46), fill=(255, 255, 255, 235))
    d.text((90, 1720), "Key points for revision", font=font("Inter-Regular.otf", 36), fill=(255, 255, 255, 205))
    return img.convert("RGB")

def intro_slide(si, seg_i, n):
    title, kicker, sc, bullets = SLIDES[si]
    img = soft_bg(); d = ImageDraw.Draw(img)
    chip(d, (70, 110), f"PART {si} OF {len(SLIDES) - 1}", font("Inter-SemiBold.otf", 32), TEAL2, (255, 255, 255))
    d.text((70 + d.textlength(f"PART {si} OF {len(SLIDES) - 1}", font=font("Inter-SemiBold.otf", 32)) + 70, 120), "HYPERTENSION · 5TH ED. 2018", font=font("Inter-SemiBold.otf", 32), fill=(110, 130, 140))
    img.alpha_composite(scene(sc, 1000), (40, 230))
    d = ImageDraw.Draw(img)
    d.text((70, 1260), title, font=font("InterDisplay-Bold.otf", 120), fill=INK)
    d.text((74, 1405), kicker, font=font("Inter-Medium.otf", 48), fill=TEAL1)
    d.rounded_rectangle([74, 1500, 74 + 140, 1512], 6, fill=RED)
    footer(d, seg_i, n)
    return img.convert("RGB")

def content_slide(si, hi, seg_i, n):
    title, kicker, sc, bullets = SLIDES[si]
    img = soft_bg()
    head = gradient(W, 440, [TEAL1, TEAL2, TEAL3]).convert("RGBA")
    mask = Image.new("L", (W, 440), 0); ImageDraw.Draw(mask).rounded_rectangle([0, -80, W, 439], 70, fill=255)
    img.paste(head, (0, 0), mask)
    d = ImageDraw.Draw(img)
    d.text((70, 110), f"PART {si} OF {len(SLIDES) - 1}", font=font("Inter-SemiBold.otf", 32), fill=(205, 238, 242))
    tf = font("InterDisplay-Bold.otf", 88)
    tl = wrap(d, title, tf, 600)
    d.multiline_text((70, 175), "\n".join(tl), font=tf, fill="white", spacing=4)
    d.text((72, 190 + 96 * len(tl)), kicker, font=font("Inter-Medium.otf", 40), fill=(225, 245, 248))
    # 3D object pops out of the header
    img.alpha_composite(scene(sc, 470), (W - 450, 40))
    d = ImageDraw.Draw(img)
    y = 520
    fb = font("Inter-Medium.otf", 46); fbb = font("Inter-SemiBold.otf", 48)
    for i, b in enumerate(bullets[:hi + 1]):
        cur = i == hi
        f_ = fbb if cur else fb
        lines = wrap(d, b, f_, W - 70 * 2 - 120)
        bh = 54 * len(lines) + 54
        sh = Image.new("RGBA", (W, H)); ImageDraw.Draw(sh).rounded_rectangle([64, y + 10, W - 64, y + bh + 10], 30, fill=(20, 50, 70, 40 if cur else 18))
        img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14))); d = ImageDraw.Draw(img)
        if cur: d.rounded_rectangle([60, y, W - 60, y + bh], 30, fill=(255, 241, 240), outline=RED, width=4)
        else: d.rounded_rectangle([60, y, W - 60, y + bh], 30, fill=(255, 255, 255), outline=(226, 230, 236), width=2)
        d.ellipse([92, y + 35, 118, y + 61], fill=RED if cur else (165, 172, 182))
        d.multiline_text((142, y + 26), "\n".join(lines), font=f_, fill=INK if cur else MUTED, spacing=10)
        y += bh + 24
    footer(d, seg_i, n)
    return img.convert("RGB")

if __name__ == "__main__":
    durs = json.load(open(f"{OUT}/durs.json")); n = len(SEGMENTS)
    only = [int(x) for x in sys.argv[2:]]
    clips = []
    for i, (si, hi, _) in enumerate(SEGMENTS):
        if only and i not in only: continue
        img = title_slide(i, n) if si == 0 else (intro_slide(si, i, n) if hi < 0 else content_slide(si, hi, i, n))
        img.save(f"{OUT}/s{i:02d}.png")
    if only: sys.exit()
    FPS = 30
    for i, (si, hi, _) in enumerate(SEGMENTS):
        d = durs[i]; frames = int(round(d * FPS)); out = f"{OUT}/c{i:02d}.mp4"
        if hi < 0:   # slow push-in on intro / title slides
            vf = (f"scale=2160:3840,zoompan=z='1+0.05*on/{frames}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={frames}:s={W}x{H}:fps={FPS},"
                  f"fade=t=in:st=0:d=0.35")
        else:
            vf = f"fps={FPS}"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-i", f"{OUT}/s{i:02d}.png", "-frames:v", str(frames),
                        "-vf", vf + ",format=yuv420p", "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-r", str(FPS), out], check=True)
        clips.append(out); print("clip", i, frames)
    with open(f"{OUT}/clips.txt", "w") as f:
        for c in clips: f.write(f"file '{os.path.basename(c)}'\n")
    with open(f"{OUT}/audio.txt", "w") as f:
        for i in range(n): f.write(f"file 'a{i:02d}.wav'\n")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-i", f"{OUT}/clips.txt", "-f", "concat", "-i", f"{OUT}/audio.txt",
                    "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "160k",
                    "-movflags", "+faststart", "-shortest", "MY-CPG-Hypertension-5min-3D.mp4"], check=True)
    print("done")
