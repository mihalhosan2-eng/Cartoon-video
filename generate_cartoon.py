import argparse
import math
import os
import random
import re
import subprocess

import imageio_ffmpeg
import numpy as np
from PIL import Image, ImageDraw

from textrender import BengaliRenderer

W, H, FPS = 1920, 1080, 30
LW, LH = 1280, 720
S = W / LW
GROUND = 560
SUB_TOP, SUB_BOTTOM = 596, 712
ROOT = os.path.dirname(os.path.abspath(__file__))
FONT_BOLD = os.path.join(ROOT, "assets/fonts/HindSiliguri-Bold.ttf")
FONT_REG = os.path.join(ROOT, "assets/fonts/HindSiliguri-Regular.ttf")
AUDIO = os.path.join(ROOT, "assets/voiceover.mp3")
SRT = os.path.join(ROOT, "assets/story.srt")
OUT = os.path.join(ROOT, "maholla_golpo_cartoon.mp4")
XFADE = 0.6
DURATION = 165.09

SKIN = (242, 196, 158)
SKIN2 = (222, 172, 132)
RIAN_SHIRT = (38, 132, 255)
TRISHA_SHIRT = (255, 110, 160)
GRANDPA_ROBE = (146, 104, 66)
MOTHER_HIJAB = (126, 87, 194)
FATHER_SHIRT = (38, 166, 154)
SHOPKEEPER_SHIRT = (245, 158, 11)
ACCENT = (255, 193, 7)

GT = 0.0
_GROUND_COLOR = (70, 130, 90)


def clamp(v, a=0.0, b=1.0):
    return max(a, min(b, v))


def lerp(a, b, t):
    return a + (b - a) * t


def ease_out(t):
    t = clamp(t)
    return 1 - (1 - t) ** 3


def ease_in_out(t):
    t = clamp(t)
    return t * t * (3 - 2 * t)


def ease_back(t):
    t = clamp(t)
    c = 1.70158
    return 1 + (c + 1) * (t - 1) ** 3 + c * (t - 1) ** 2


def parse_time(s):
    h, m, rest = s.split(":")
    sec, ms = rest.split(",")
    return int(h) * 3600 + int(m) * 60 + int(sec) + int(ms) / 1000


def load_captions():
    raw = open(SRT, encoding="utf-8").read()
    pat = re.compile(r"\d+\n(\d{2}:\d{2}:\d{2},\d{3}) --> (\d{2}:\d{2}:\d{2},\d{3})\n(.*?)(?=\n\n|\Z)", re.S)
    caps = []
    for start, end, text in pat.findall(raw):
        text = " ".join(text.strip().split("\n"))
        caps.append({"start": parse_time(start), "end": parse_time(end), "text": text})
    return caps


SCENES = [
    (0.0, 12.121, (255, 183, 94), (255, 120, 90), 0.0),
    (12.121, 27.222, (255, 171, 96), (240, 110, 96), 0.0),
    (27.222, 45.084, (255, 160, 102), (226, 100, 110), 0.05),
    (45.084, 58.484, (250, 146, 110), (206, 92, 128), 0.15),
    (58.484, 67.525, (244, 140, 120), (186, 92, 140), 0.25),
    (67.525, 82.007, (255, 196, 120), (240, 140, 110), 0.1),
    (82.007, 89.548, (255, 186, 116), (226, 128, 116), 0.2),
    (89.548, 116.569, (94, 84, 160), (210, 120, 140), 0.55),
    (116.569, 134.070, (23, 32, 84), (58, 62, 130), 1.0),
    (134.070, 155.453, (16, 24, 66), (46, 50, 116), 1.0),
    (155.453, 166.0, (12, 18, 52), (38, 42, 104), 1.0),
]

BOLD = BengaliRenderer(FONT_BOLD)
REG = BengaliRenderer(FONT_REG)
CAPTIONS = load_captions()


class SD:
    def __init__(self, img):
        self.d = ImageDraw.Draw(img)

    def _box(self, box):
        return [v * S for v in box]

    def _pts(self, pts):
        return [(x * S, y * S) for x, y in pts]

    def _kw(self, kw):
        kw = dict(kw)
        if kw.get("width") is not None:
            kw["width"] = max(1, int(kw["width"] * S))
        if kw.get("radius") is not None:
            kw["radius"] = kw["radius"] * S
        return kw

    def rectangle(self, box, **kw):
        self.d.rectangle(self._box(box), **self._kw(kw))

    def rounded_rectangle(self, box, **kw):
        self.d.rounded_rectangle(self._box(box), **self._kw(kw))

    def ellipse(self, box, **kw):
        self.d.ellipse(self._box(box), **self._kw(kw))

    def polygon(self, pts, **kw):
        self.d.polygon(self._pts(pts), **self._kw(kw))

    def line(self, pts, **kw):
        self.d.line(self._pts(pts), **self._kw(kw))

    def arc(self, box, a, b, **kw):
        self.d.arc(self._box(box), a, b, **self._kw(kw))

    def pieslice(self, box, a, b, **kw):
        self.d.pieslice(self._box(box), a, b, **self._kw(kw))


def wrap_text(text, size, max_width, renderer=BOLD):
    words = text.split(" ")
    lines, current = [], ""
    for word in words:
        trial = (current + " " + word).strip()
        if renderer.text_size(trial, size)[0] <= max_width or not current:
            current = trial
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def render_text_block(lines, size, color, renderer=BOLD, spacing=1.25):
    psize = size * S
    rendered = []
    for line in lines:
        line_img, _, _ = renderer.render_line(line, psize, color)
        bbox = line_img.getbbox()
        if bbox:
            line_img = line_img.crop(bbox)
        rendered.append(line_img)
    width = max(i.width for i in rendered)
    gap = int(spacing * psize * 0.35)
    height = sum(i.height for i in rendered) + gap * (len(rendered) - 1)
    img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    y = 0
    for line_img in rendered:
        img.paste(line_img, (0, y), line_img)
        y += line_img.height + gap
    return img


def with_backdrop(txt, alpha=150, radius=24):
    k = 2
    w = txt.width + int(60 * S)
    h = txt.height + int(36 * S)
    b = Image.new("RGBA", (w * k, h * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(b)
    d.rounded_rectangle([0, 0, w * k - 1, h * k - 1], radius=int(radius * S) * k, fill=(8, 14, 34, alpha))
    b = b.resize((w, h), Image.LANCZOS)
    b.paste(txt, (int(30 * S), int(18 * S)), txt)
    return b


def make_subtitle_band(cap):
    text = cap["text"]
    english = None
    m = re.match(r"^(\(.*?\))\s*(.*)$", text)
    if m:
        english, text = m.group(1), m.group(2)
    lines = wrap_text(text, 32 * S, 1180 * S)
    blocks = []
    if english:
        blocks.append(render_text_block([english], 20, (255, 214, 130, 255), REG))
    blocks.append(render_text_block(lines, 32, (255, 255, 255, 255)))
    band_w = W
    band_h = int((SUB_BOTTOM - SUB_TOP) * S)
    gap = int(6 * S)
    total_h = sum(b.height for b in blocks) + gap * (len(blocks) - 1)
    k = 2
    band = Image.new("RGBA", (band_w * k, band_h * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(band)
    d.rectangle([0, 0, band_w * k - 1, band_h * k - 1], fill=(8, 14, 34, 208))
    d.rectangle([0, 0, band_w * k - 1, int(4 * S) * k], fill=ACCENT + (255,))
    band = band.resize((band_w, band_h), Image.LANCZOS)
    y = (band_h - total_h) // 2
    for b in blocks:
        band.paste(b, ((band_w - b.width) // 2, y), b)
        y += b.height + gap
    return band


for cap in CAPTIONS:
    cap["band"] = make_subtitle_band(cap)

TITLE_MAIN = with_backdrop(render_text_block(["ছোট্ট মহল্লার গল্প"], 60, (255, 255, 255, 255)))
TITLE_SUB = with_backdrop(render_text_block(["একটি নৈতিক শিক্ষামূলক কার্টুন"], 28, (255, 236, 190, 255), REG), alpha=120)
WATERMARK = render_text_block(["ছোট্ট মহল্লার গল্প"], 24, (255, 255, 255, 255))
BISMILLAH = render_text_block(["বিসমিল্লাহ!"], 32, (120, 80, 20, 255))
TAKA = render_text_block(["৳"], 30, (110, 80, 20, 255))
SHOP_SIGN = render_text_block(["মুদি দোকান"], 30, (255, 244, 214, 255))
AZAAN_TEXT = render_text_block(["আসসালাতু খাইরুম মিনান নাওম"], 24, (120, 80, 20, 255), REG)
DUA_TEXT = render_text_block(["আল্লাহুম্মা, আমিন!"], 28, (120, 80, 20, 255))
MORAL_0 = with_backdrop(render_text_block(["একটাই শিক্ষা"], 56, (255, 236, 190, 255)))
MORAL_1 = with_backdrop(render_text_block(["ভালো কথা, সৎ কাজ"], 48, (255, 255, 255, 255)))
MORAL_2 = with_backdrop(render_text_block(["আর সুন্দর ব্যবহার"], 48, (255, 255, 255, 255)))
MORAL_3 = with_backdrop(render_text_block(["মানুষকে সত্যিকারের বড় করে।"], 40, (255, 214, 130, 255)))

_GRAD_CACHE = {}


def gradient(top, bottom, key):
    if key not in _GRAD_CACHE:
        y = np.linspace(0, 1, H)[:, None, None]
        arr = (np.array(top, dtype=float)[None, None, :] * (1 - y) + np.array(bottom, dtype=float)[None, None, :] * y)
        arr = np.repeat(arr.astype(np.uint8), W, axis=1)
        _GRAD_CACHE[key] = Image.fromarray(arr, "RGB").convert("RGBA")
    return _GRAD_CACHE[key].copy()


def new_layer(size=(W, H)):
    return Image.new("RGBA", size, (0, 0, 0, 0))


def star_points(x, y, r, rot=0):
    pts = []
    for i in range(10):
        ang = rot + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((x + rr * math.cos(ang), y + rr * math.sin(ang)))
    return pts


def draw_cloud(layer, x, y, s=1.0, alpha=170):
    d = SD(layer)
    color = (255, 255, 255, alpha)
    for dx, dy, r in [(-45, 8, 30), (0, -6, 40), (45, 8, 28), (10, 14, 34)]:
        d.ellipse([x + (dx - r) * s, y + (dy - r) * s, x + (dx + r) * s, y + (dy + r) * s], fill=color)


def draw_sun(layer, x, y, r, t):
    d = SD(layer)
    for i in range(12):
        ang = t * 0.15 + i * math.pi / 6
        d.line([(x + math.cos(ang) * (r + 12), y + math.sin(ang) * (r + 12)),
                (x + math.cos(ang) * (r + 34), y + math.sin(ang) * (r + 34))], fill=(255, 236, 170, 220), width=6)
    d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 224, 130, 255))
    d.ellipse([x - r * 0.6, y - r * 0.6, x + r * 0.6, y + r * 0.6], fill=(255, 238, 176, 255))


def draw_moon(layer, x, y, r):
    d = SD(layer)
    d.ellipse([x - r * 1.6, y - r * 1.6, x + r * 1.6, y + r * 1.6], fill=(240, 240, 210, 30))
    d.ellipse([x - r, y - r, x + r, y + r], fill=(248, 244, 214, 255))
    d.ellipse([x - r * 0.45, y - r * 0.3, x - r * 0.05, y + r * 0.1], fill=(226, 220, 190, 255))
    d.ellipse([x + r * 0.15, y + r * 0.25, x + r * 0.5, y + r * 0.6], fill=(226, 220, 190, 255))


def draw_birds(layer, t):
    d = SD(layer)
    for i in range(3):
        x = ((160 + i * 400 + t * (14 + i * 5)) % (LW + 200)) - 100
        y = 110 + i * 42 + 8 * math.sin(t * 1.4 + i)
        d.line([(x - 11, y - 6), (x, y + 3), (x + 11, y - 6)], fill=(70, 60, 80, 190), width=3)


_rng = random.Random(7)
STARS = [(_rng.uniform(20, LW - 20), _rng.uniform(20, 400), _rng.uniform(1.5, 3.5), _rng.uniform(0, 6.28)) for _ in range(70)]


def draw_stars(layer, t, alpha=255):
    d = SD(layer)
    for x, y, r, ph in STARS:
        a = int(alpha * (0.45 + 0.55 * (0.5 + 0.5 * math.sin(t * 2.2 + ph))))
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 250, 220, a))
        if r > 3:
            d.polygon(star_points(x, y, r * 2.6, t * 0.3), fill=(255, 250, 220, int(a * 0.5)))


def blink_eye(gt, eye):
    if eye != "open":
        return eye
    return "blink" if (gt + 0.9) % 3.6 < 0.12 else "open"


def person(shirt, skin=SKIN, hair=(42, 32, 32), pants=(52, 64, 98), hijab=None,
           beard=False, eye="open", mouth="smile", brow="normal", arm_l=12, arm_r=12,
           leg_phase=0.0, flip=False):
    k = 3
    img = Image.new("RGBA", (240 * k, 420 * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    def E(box):
        return [int(v * k) for v in box]

    def line(points, fill, width):
        d.line([int(c * k) for p in points for c in p], fill=fill, width=max(1, int(width * k)))

    def ellipse(box, fill):
        d.ellipse(E(box), fill=fill)

    swing = 26 * math.sin(leg_phase)
    for hip_x, ang in [(85, swing), (135, -swing)]:
        rad = math.radians(ang)
        foot = (hip_x - 118 * math.sin(rad), 262 + 118 * math.cos(rad))
        line([(hip_x, 262), foot], pants, 26)
        ellipse([foot[0] - 20, foot[1] - 8, foot[0] + 20, foot[1] + 12], (40, 42, 54))

    d.rounded_rectangle(E([62, 138, 178, 272]), radius=32 * k, fill=shirt)
    d.rectangle(E([98, 112, 142, 148]), fill=skin)

    for shoulder, ang, side in [((68, 168), arm_l, -1), ((172, 168), arm_r, 1)]:
        rad = math.radians(ang)
        hand = (shoulder[0] + side * 88 * math.sin(rad), shoulder[1] + 88 * math.cos(rad))
        mid = ((shoulder[0] + hand[0]) / 2, (shoulder[1] + hand[1]) / 2)
        line([shoulder, mid], shirt, 24)
        line([mid, hand], skin, 18)
        ellipse([hand[0] - 12, hand[1] - 12, hand[0] + 12, hand[1] + 12], skin)

    if hijab:
        ellipse([52, 24, 168, 150], hijab)
        d.rounded_rectangle(E([52, 110, 86, 190]), radius=14 * k, fill=hijab)
        d.rounded_rectangle(E([134, 110, 168, 190]), radius=14 * k, fill=hijab)
    elif beard:
        ellipse([58, 30, 162, 96], hair)

    ellipse([64, 36, 156, 128], skin)
    ellipse([56, 74, 70, 92], skin)
    ellipse([150, 74, 164, 92], skin)

    if hijab:
        d.pieslice(E([52, 20, 168, 140]), 180, 360, fill=hijab)
        d.pieslice(E([64, 30, 156, 122]), 180, 360, fill=hijab)
        ellipse([70, 52, 150, 130], skin)
    else:
        d.pieslice(E([62, 30, 158, 118]), 180, 360, fill=hair)
        ellipse([62, 52, 84, 84], hair)
        ellipse([136, 52, 158, 84], hair)

    if beard:
        d.pieslice(E([68, 78, 152, 162]), 0, 180, fill=hair)
        ellipse([86, 86, 134, 128], skin)
        d.pieslice(E([86, 104, 134, 150]), 0, 180, fill=hair)

    for ex in (92, 128):
        if eye == "blink":
            line([(ex - 8, 82), (ex + 8, 82)], (40, 32, 32), 4)
        elif eye == "happy":
            d.arc(E([ex - 10, 72, ex + 10, 90]), 180, 360, fill=(40, 32, 32), width=4 * k)
        elif eye == "wide":
            ellipse([ex - 11, 70, ex + 11, 94], (255, 255, 255))
            ellipse([ex - 5, 76, ex + 5, 88], (40, 32, 32))
        else:
            ellipse([ex - 9, 71, ex + 9, 93], (255, 255, 255))
            ellipse([ex - 4, 77, ex + 4, 88], (40, 32, 32))
            ellipse([ex - 1, 78, ex + 2, 81], (255, 255, 255))

    if brow == "worried":
        line([(80, 58), (102, 66)], hair, 5)
        line([(118, 66), (140, 58)], hair, 5)
    elif brow == "raise":
        line([(80, 56), (102, 52)], hair, 5)
        line([(118, 52), (140, 56)], hair, 5)
    else:
        line([(80, 60), (102, 60)], hair, 5)
        line([(118, 60), (140, 60)], hair, 5)

    line([(110, 88), (106, 102), (114, 102)], (214, 160, 124), 3)

    if mouth == "open":
        ellipse([96, 106, 124, 132], (150, 60, 60))
        ellipse([100, 108, 120, 116], (255, 255, 255))
    elif mouth == "flat":
        line([(98, 118), (122, 118)], (150, 80, 70), 4)
    else:
        d.arc(E([92, 100, 128, 130]), 20, 160, fill=(150, 80, 70), width=4 * k)

    ellipse([74, 96, 90, 108], (244, 178, 150))
    ellipse([130, 96, 146, 108], (244, 178, 150))

    img = img.resize((int(240 * S), int(420 * S)), Image.LANCZOS)
    if flip:
        img = img.transpose(Image.FLIP_LEFT_RIGHT)
    return img


def place(base, p, x, ground=GROUND, scale=1.0, bounce=0.0, flip=False):
    if flip:
        p = p.transpose(Image.FLIP_LEFT_RIGHT)
    if ground >= GROUND - 5:
        d = SD(base)
        sw = 95 * scale
        c1 = tuple(int(v * 0.72) for v in _GROUND_COLOR)
        c2 = tuple(int(v * 0.85) for v in _GROUND_COLOR)
        d.ellipse([x - sw, ground - 9, x + sw, ground + 9], fill=c1 + (255,))
        d.ellipse([x - sw * 0.7, ground - 6, x + sw * 0.7, ground + 6], fill=c2 + (255,))
    bounce = bounce + 1.5 * math.sin(GT * 2.4 + x * 0.02)
    pw, ph = max(1, int(p.width * scale)), max(1, int(p.height * scale))
    if (pw, ph) != p.size:
        p = p.resize((pw, ph), Image.LANCZOS)
    px = x * S - pw / 2
    py = ground * S - 410 * S * scale + bounce * S
    base.paste(p, (int(px), int(py)), p)


def make_tree():
    k = 3
    img = Image.new("RGBA", (360 * k, 400 * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    def E(box):
        return [int(v * k) for v in box]

    d.polygon([int(150 * k), int(400 * k), int(210 * k), int(400 * k), int(196 * k), int(170 * k), int(164 * k), int(170 * k)], fill=(122, 86, 54))
    d.line([int(180 * k), int(220 * k), int(110 * k), int(140 * k)], fill=(122, 86, 54), width=16 * k)
    d.line([int(180 * k), int(200 * k), int(260 * k), int(120 * k)], fill=(122, 86, 54), width=16 * k)
    blobs = [(180, 90, 78), (100, 130, 58), (262, 122, 62), (180, 30, 56), (120, 60, 48), (246, 56, 50)]
    for i, (x, y, r) in enumerate(blobs):
        color = (46 + i * 4, 125 + i * 5, 66 + i * 3)
        d.ellipse(E((x - r, y - r, x + r, y + r)), fill=color)
    for x, y, r in [(150, 70, 22), (220, 100, 18), (110, 120, 16)]:
        d.ellipse(E((x - r, y - r, x + r, y + r)), fill=(88, 170, 90))
    return img.resize((int(360 * S), int(400 * S)), Image.LANCZOS)


def make_house(w, h, wall, roof, lit=False):
    k = 2
    img = Image.new("RGBA", (w * k, h * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    def E(box):
        return [int(v * k) for v in box]

    d.rectangle(E((10, 70, w - 10, h)), fill=wall)
    d.polygon([int(0), int(74 * k), int(w / 2 * k), int(6 * k), int(w * k), int(74 * k)], fill=roof)
    d.rectangle(E((w / 2 - 22, h - 70, w / 2 + 22, h)), fill=(70, 48, 40))
    for wx in (30, w - 66):
        d.rectangle(E((wx, 96, wx + 36, 136)), fill=(255, 214, 130) if lit else (120, 140, 170))
        d.line([int((wx + 18) * k), int(96 * k), int((wx + 18) * k), int(136 * k)], fill=wall, width=3 * k)
    return img.resize((int(w * S), int(h * S)), Image.LANCZOS)


def make_shop():
    w, h = 400, 330
    k = 2
    img = Image.new("RGBA", (w * k, h * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    def E(box):
        return [int(v * k) for v in box]

    d.rectangle(E((10, 90, w - 10, h)), fill=(250, 224, 178))
    d.rectangle(E((0, 0, w, 96)), fill=(226, 90, 90))
    for i in range(8):
        x0 = i * (w / 8)
        d.polygon([int(x0 * k), int(96 * k), int((x0 + w / 16) * k), int(96 * k),
                   int((x0 + w / 16 + 10) * k), int(130 * k), int((x0 + 10) * k), int(130 * k)],
                  fill=(255, 250, 240) if i % 2 == 0 else (226, 90, 90))
    d.rectangle(E((90, 20, w - 90, 76)), fill=(120, 70, 40))
    d.rectangle(E((30, 180, w - 30, 250)), fill=(150, 100, 60))
    d.rectangle(E((30, 168, w - 30, 184)), fill=(180, 130, 84))
    for i, cx in enumerate((70, 130, 190, 250, 310)):
        d.ellipse(E((cx - 14, 140, cx + 14, 168)), fill=[(230, 80, 80), (250, 190, 60), (90, 170, 90)][i % 3])
    d.rectangle(E((140, 260, 260, h)), fill=(120, 80, 50))
    img = img.resize((int(w * S), int(h * S)), Image.LANCZOS)
    img.paste(SHOP_SIGN, (int(img.width / 2 - SHOP_SIGN.width / 2), int(24 * S)), SHOP_SIGN)
    return img


def make_mosque():
    w, h = 300, 260
    k = 2
    img = Image.new("RGBA", (w * k, h * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    def E(box):
        return [int(v * k) for v in box]

    color = (40, 44, 84)
    d.rectangle(E((60, 120, 240, h)), fill=color)
    d.pieslice(E((80, 40, 220, 180)), 180, 360, fill=color)
    d.rectangle(E((146, 10, 154, 46)), fill=color)
    d.ellipse(E((142, 4, 158, 20)), fill=color)
    d.rectangle(E((20, 60, 44, h)), fill=color)
    d.pieslice(E((14, 30, 50, 74)), 180, 360, fill=color)
    d.rectangle(E((256, 60, 280, h)), fill=color)
    d.pieslice(E((250, 30, 286, 74)), 180, 360, fill=color)
    d.pieslice(E((130, 170, 170, 220)), 180, 360, fill=(255, 214, 130))
    return img.resize((int(w * S), int(h * S)), Image.LANCZOS)


TREE = make_tree()
SHOP = make_shop()
MOSQUE = make_mosque()
HOUSES_DAY = [make_house(190, 210, (176, 110, 120), (120, 66, 84)),
              make_house(150, 170, (150, 120, 140), (96, 70, 100)),
              make_house(210, 230, (190, 130, 110), (130, 76, 70)),
              make_house(160, 190, (166, 140, 120), (110, 84, 70))]


def paste_asset(base, asset, x, ground=GROUND, scale=1.0, center=True):
    a = asset
    if scale != 1.0:
        a = a.resize((int(a.width * scale), int(a.height * scale)), Image.LANCZOS)
    px = x * S - (a.width / 2 if center else 0)
    base.paste(a, (int(px), int(ground * S - a.height)), a)


def build_village():
    layer = new_layer()
    d = SD(layer)
    d.rectangle([0, GROUND, LW, LH], fill=(70, 130, 90))
    d.rectangle([0, GROUND, LW, GROUND + 10], fill=(58, 112, 76))
    d.rectangle([0, GROUND + 34, LW, GROUND + 64], fill=(196, 158, 110))
    for hx, hi in zip([10, 240, 480, 730], HOUSES_DAY):
        paste_asset(layer, hi, hx, center=False)
    paste_asset(layer, TREE, 120, scale=0.55)
    paste_asset(layer, TREE, 640, scale=0.7)
    paste_asset(layer, TREE, 1020, scale=1.0)
    paste_asset(layer, TREE, 1235, scale=0.5)
    for bx, br in [(60, 22), (200, 18), (380, 24), (560, 18), (700, 22), (860, 18), (1140, 22)]:
        d.ellipse([bx - br, GROUND - br * 0.8, bx + br, GROUND + br * 0.4], fill=(56, 140, 74))
    for fx in range(0, 320, 42):
        d.rectangle([fx, GROUND - 34, fx + 8, GROUND], fill=(150, 110, 70))
    d.rectangle([0, GROUND - 26, 320, GROUND - 18], fill=(150, 110, 70))
    d.rectangle([0, GROUND - 10, 320, GROUND - 4], fill=(150, 110, 70))
    flower_colors = [(255, 120, 150), (255, 214, 90), (240, 240, 250)]
    for i, fx in enumerate(range(30, LW, 97)):
        c = flower_colors[i % 3]
        d.ellipse([fx - 5, GROUND + 12, fx + 5, GROUND + 22], fill=c)
    return layer


_VILLAGE_DAY = None
_VILLAGE_VARIANTS = {}


def village_variant(bucket):
    global _VILLAGE_DAY
    if bucket in _VILLAGE_VARIANTS:
        return _VILLAGE_VARIANTS[bucket]
    if _VILLAGE_DAY is None:
        _VILLAGE_DAY = build_village()
    night = bucket / 4.0
    if night == 0:
        out = _VILLAGE_DAY
    else:
        arr = np.array(_VILLAGE_DAY).astype(np.float32)
        arr[..., :3] *= (1 - 0.5 * night)
        arr[..., 2] += 26 * night
        arr[..., :3] = np.clip(arr[..., :3], 0, 255)
        out = Image.fromarray(arr.astype(np.uint8), "RGBA")
    _VILLAGE_VARIANTS[bucket] = out
    return out


def ball_layer(r=22):
    k = 4
    img = Image.new("RGBA", ((2 * r + 8) * k, (2 * r + 8) * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    def E(box):
        return [int(v * k) for v in box]

    d.ellipse(E((4, 4, 4 + 2 * r, 4 + 2 * r)), fill=(244, 124, 46), outline=(180, 80, 30), width=2 * k)
    d.arc(E((4 - r * 0.4, 4 + r * 0.1, 4 + 2 * r + r * 0.4, 4 + 2 * r - r * 0.1)), 300, 60, fill=(255, 240, 220), width=4 * k)
    d.arc(E((4 + r * 0.1, 4 - r * 0.4, 4 + 2 * r - r * 0.1, 4 + 2 * r + r * 0.4)), 120, 240, fill=(255, 240, 220), width=4 * k)
    d.ellipse(E((4 + r * 0.35, 4 + r * 0.3, 4 + r * 0.75, 4 + r * 0.7)), fill=(255, 190, 140))
    return img.resize((int((2 * r + 8) * S), int((2 * r + 8) * S)), Image.LANCZOS)


BALL = ball_layer()


def paste_center(img, layer, x, y, scale=1.0, angle=0):
    if scale != 1.0:
        layer = layer.resize((max(1, int(layer.width * scale)), max(1, int(layer.height * scale))), Image.LANCZOS)
    if angle:
        layer = layer.rotate(angle, expand=True, resample=Image.BICUBIC)
    img.paste(layer, (int(x * S - layer.width / 2), int(y * S - layer.height / 2)), layer)


def bag_layer():
    k = 4
    img = Image.new("RGBA", (90 * k, 100 * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    def E(box):
        return [int(v * k) for v in box]

    d.ellipse(E((10, 26, 80, 96)), fill=(52, 52, 66), outline=(30, 30, 40), width=2 * k)
    d.polygon([int(30 * k), int(34 * k), int(60 * k), int(34 * k), int(54 * k), int(12 * k), int(36 * k), int(12 * k)], fill=(70, 70, 86))
    d.line([int(30 * k), int(30 * k), int(60 * k), int(30 * k)], fill=(240, 200, 90), width=5 * k)
    d.ellipse(E((30, 44, 60, 80)), fill=(240, 200, 90))
    img = img.resize((int(90 * S), int(100 * S)), Image.LANCZOS)
    img.paste(TAKA, (int(45 * S - TAKA.width / 2), int(60 * S - TAKA.height / 2)), TAKA)
    return img


BAG = bag_layer()


def icecream_layer():
    k = 4
    img = Image.new("RGBA", (80 * k, 120 * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    def E(box):
        return [int(v * k) for v in box]

    d.polygon([int(24 * k), int(56 * k), int(56 * k), int(56 * k), int(40 * k), int(112 * k)], fill=(222, 170, 90))
    d.ellipse(E((14, 22, 46, 58)), fill=(250, 150, 170))
    d.ellipse(E((34, 22, 66, 58)), fill=(250, 230, 150))
    d.ellipse(E((24, 4, 56, 36)), fill=(150, 210, 250))
    d.ellipse(E((36, 0, 44, 8)), fill=(220, 60, 60))
    return img.resize((int(80 * S), int(120 * S)), Image.LANCZOS)


ICECREAM = icecream_layer()


def chocolate_layer():
    k = 4
    img = Image.new("RGBA", (70 * k, 46 * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    def E(box):
        return [int(v * k) for v in box]

    d.rounded_rectangle(E((2, 2, 68, 44)), radius=6 * k, fill=(130, 80, 44), outline=(90, 54, 30), width=2 * k)
    for i in range(1, 3):
        d.line([int(i * 22 * k), int(4 * k), int(i * 22 * k), int(42 * k)], fill=(90, 54, 30), width=2 * k)
    d.line([int(4 * k), int(23 * k), int(66 * k), int(23 * k)], fill=(90, 54, 30), width=2 * k)
    d.rectangle(E((2, 14, 68, 32)), fill=(220, 60, 90))
    return img.resize((int(70 * S), int(46 * S)), Image.LANCZOS)


CHOCO = chocolate_layer()


def bubble(img, text_img, x, y, scale=1.0, alpha=255):
    pad_x, pad_y = int(22 * S), int(14 * S)
    tail = int(16 * S)
    bw = text_img.width + 2 * pad_x
    bh = text_img.height + 2 * pad_y + tail
    k = 2
    b = Image.new("RGBA", (bw * k, bh * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(b)
    d.rounded_rectangle([0, 0, bw * k - 1, (bh - tail) * k - 1], radius=int(20 * S) * k, fill=(255, 255, 255, 245))
    d.polygon([int(30 * S * k), int((bh - tail) * k), int(54 * S * k), int((bh - tail) * k), int(34 * S * k), int(bh * k)], fill=(255, 255, 255, 245))
    b = b.resize((bw, bh), Image.LANCZOS)
    b.paste(text_img, (pad_x, pad_y), text_img)
    if alpha < 255:
        b.putalpha(b.getchannel("A").point([int(i * alpha / 255) for i in range(256)]))
    paste_center(img, b, x, y, scale)


def speaker_at(t):
    for cap in CAPTIONS:
        if cap["start"] <= t <= cap["end"]:
            text = cap["text"]
            if text.startswith("রিয়ান"):
                return "rian"
            if text.startswith("তৃষা"):
                return "trisha"
            if text.startswith("দাদাভাই"):
                return "grandpa"
            if text.startswith("মা"):
                return "mother"
            if text.startswith("বাবা"):
                return "father"
            if text.startswith("দোকানদার"):
                return "shopkeeper"
            return None
    return None


def talkmouth(speaker, name, t, base="smile"):
    if speaker == name and int(t * 5) % 2 == 0:
        return "open"
    return base


def rian(eye="open", mouth="smile", brow="normal", arm_l=12, arm_r=12, leg_phase=0.0, flip=False):
    return person(RIAN_SHIRT, eye=blink_eye(GT, eye), mouth=mouth, brow=brow, arm_l=arm_l, arm_r=arm_r, leg_phase=leg_phase, flip=flip)


def trisha(eye="open", mouth="smile", brow="normal", arm_l=12, arm_r=12, leg_phase=0.0, flip=False):
    return person(TRISHA_SHIRT, hijab=(236, 64, 122), eye=blink_eye(GT, eye), mouth=mouth, brow=brow, arm_l=arm_l, arm_r=arm_r, leg_phase=leg_phase, flip=flip)


def grandpa(arm_l=12, arm_r=12, eye="open", mouth="smile", brow="normal", leg_phase=0.0, flip=False):
    return person(GRANDPA_ROBE, skin=SKIN2, hair=(238, 238, 238), pants=(90, 70, 54), beard=True,
                  eye=blink_eye(GT, eye), mouth=mouth, brow=brow, arm_l=arm_l, arm_r=arm_r, leg_phase=leg_phase, flip=flip)


def mother(arm_l=12, arm_r=12, eye="open", mouth="smile", leg_phase=0.0, flip=False):
    return person(MOTHER_HIJAB, hijab=MOTHER_HIJAB, pants=MOTHER_HIJAB, eye=blink_eye(GT, eye), mouth=mouth, arm_l=arm_l, arm_r=arm_r, leg_phase=leg_phase, flip=flip)


def father(arm_l=12, arm_r=12, eye="open", mouth="smile", brow="normal", flip=False):
    return person(FATHER_SHIRT, hair=(30, 26, 30), eye=blink_eye(GT, eye), mouth=mouth, brow=brow, arm_l=arm_l, arm_r=arm_r, flip=flip)


def shopkeeper(arm_l=12, arm_r=12, eye="open", mouth="smile", brow="normal", flip=False):
    return person(SHOPKEEPER_SHIRT, skin=SKIN2, hair=(60, 50, 46), eye=blink_eye(GT, eye), mouth=mouth, brow=brow, arm_l=arm_l, arm_r=arm_r, flip=flip)


def base_scene(idx, t):
    global _GROUND_COLOR
    start, end, top, bottom, night = SCENES[idx]
    p = clamp((t - start) / max(0.01, end - start))
    key = idx
    if idx == 7:
        night = lerp(0.35, 1.0, ease_in_out(p))
        top = tuple(int(lerp(a, b, night)) for a, b in zip((94, 84, 160), (16, 24, 66)))
        bottom = tuple(int(lerp(a, b, night)) for a, b in zip((210, 120, 140), (46, 50, 116)))
        key = ("s7", int(night * 20))
    img = gradient(top, bottom, key)
    overlay = new_layer()
    if night > 0.45:
        draw_stars(overlay, t, int(255 * clamp((night - 0.45) * 2)))
        draw_moon(overlay, 1080, 110, 46)
    else:
        draw_sun(overlay, 170, 150, 54, t)
        draw_birds(overlay, t)
    for i, (cx, cy, s) in enumerate([(300, 130, 1.0), (760, 90, 0.8), (1120, 190, 0.9)]):
        draw_cloud(overlay, ((cx + t * (8 + i * 3)) % (LW + 320)) - 160, cy, s, alpha=int(150 * (1 - night)))
    img = Image.alpha_composite(img, overlay)
    bucket = int(round(night * 4))
    img = Image.alpha_composite(img, village_variant(bucket))
    _GROUND_COLOR = tuple(int(lerp(a, b, night)) for a, b in zip((70, 130, 90), (30, 48, 70)))
    return img, night


def scene0(t, gt):
    img, night = base_scene(0, t)
    speaker = speaker_at(gt)
    hop = abs(math.sin(t * 3))
    place(img, rian(mouth=talkmouth(speaker, "rian", gt), leg_phase=t * 6, arm_r=40 + 30 * hop), 430 + 40 * math.sin(t * 0.8), scale=0.72, bounce=-26 * hop)
    place(img, trisha(mouth=talkmouth(speaker, "trisha", gt), leg_phase=t * 6 + 2, arm_l=40 + 30 * hop, flip=True), 700 - 40 * math.sin(t * 0.8), scale=0.72, bounce=-26 * abs(math.sin(t * 3 + 1.6)))
    bx = 565 + 90 * math.sin(t * 1.6)
    by = GROUND - 24 - abs(math.sin(t * 3.2)) * 90
    paste_center(img, BALL, bx, by)
    if 0.4 < t < 6.2:
        a = int(255 * clamp(min((t - 0.4) / 0.6, (6.2 - t) / 0.8)))
        sc = max(0.01, ease_back((t - 0.4) / 0.8))
        for txt, y in [(TITLE_MAIN, 120), (TITLE_SUB, 205)]:
            layer = txt.copy()
            if a < 255:
                layer.putalpha(layer.getchannel("A").point([int(i * a / 255) for i in range(256)]))
            paste_center(img, layer, LW / 2, y, scale=sc)
    return img


def scene1(t, gt):
    img, night = base_scene(1, t)
    speaker = speaker_at(gt)
    paste_center(img, BALL, 1090 + 6 * math.sin(t * 4), 300, angle=20 * math.sin(t * 4))
    worry = gt < 15.5
    place(img, rian(eye="wide" if worry else "open", mouth=talkmouth(speaker, "rian", gt, "flat" if worry else "smile"),
                    brow="worried" if worry else "normal", arm_r=150 if gt < 15.5 else 12), 700, scale=0.72, flip=True)
    clap = abs(math.sin(t * 9)) * 50 if 15.561 < gt < 18.782 else 20
    place(img, trisha(eye="happy" if 15.561 < gt < 18.782 else "open", mouth="open" if 15.561 < gt < 18.782 else talkmouth(speaker, "trisha", gt),
                      arm_l=30 + clap, arm_r=30 + clap), 480, scale=0.72)
    if gt > 17.381:
        x = lerp(-80, 300, ease_out((gt - 17.381) / 3.0))
        place(img, grandpa(arm_r=150 if gt > 24.181 else 12, mouth=talkmouth(speaker, "grandpa", gt), leg_phase=t * 6 if gt < 20.4 else 0), x, scale=1.0)
    return img


def ball_fall_y(gt):
    t0, y0, g, ground_y = 30.202, 300, 3400.0, GROUND - 26
    dt = gt - t0
    if dt < 0:
        return y0
    y, v = y0, 0.0
    step = 1 / 120
    while dt > 0:
        h = min(step, dt)
        v += g * h
        y += v * h
        dt -= h
        if y >= ground_y:
            y = ground_y
            v = -v * 0.45
            if abs(v) < 60:
                return ground_y
    return y


def scene2(t, gt):
    img, night = base_scene(2, t)
    speaker = speaker_at(gt)
    if gt < 30.202:
        paste_center(img, BALL, 1090, 300 + 4 * math.sin(t * 8))
    else:
        paste_center(img, BALL, 1090 - 30 * ease_out((gt - 30.202) / 1.2), ball_fall_y(gt))
    shake = math.sin(t * 22) * 24 if 27.222 < gt < 30.2 else 0
    place(img, grandpa(arm_r=70 + shake, arm_l=30, mouth=talkmouth(speaker, "grandpa", gt), brow="raise" if 27.5 < gt < 30 else "normal"), 850, scale=1.0, flip=True)
    jumping = 31.682 < gt < 34.5
    bounce = -abs(math.sin((gt - 31.682) * 7)) * 46 if jumping else 0
    place(img, rian(eye="happy" if jumping else "open", mouth="open" if jumping else talkmouth(speaker, "rian", gt),
                    arm_l=150 if jumping else 12, arm_r=150 if jumping else 12), 640, scale=0.72, bounce=bounce)
    place(img, trisha(eye="happy" if jumping else "open", mouth=talkmouth(speaker, "trisha", gt), arm_l=60 if jumping else 20, arm_r=60 if jumping else 20), 420, scale=0.72)
    return img


def scene3(t, gt):
    img, night = base_scene(3, t)
    speaker = speaker_at(gt)
    run = ease_in_out((t - 0.2) / 4.0)
    rx = lerp(620, 430, run)
    tx = lerp(760, 560, run)
    moving = t < 4.4
    place(img, rian(mouth=talkmouth(speaker, "rian", gt), leg_phase=t * 10 if moving else 0), rx, scale=0.72, bounce=-6 * abs(math.sin(t * 10)) if moving else 0)
    place(img, trisha(eye="wide" if 4.4 < t < 7.5 else "open", mouth="open" if 4.4 < t < 7.5 else talkmouth(speaker, "trisha", gt),
                      leg_phase=t * 10 + 2 if moving else 0, flip=True), tx, scale=0.72, bounce=-40 * abs(math.sin((t - 4.4) * 6)) if 4.4 < t < 6.4 else 0)
    paste_center(img, BALL, rx + 40, GROUND - 150)
    shine = 0.5 + 0.5 * math.sin(t * 5)
    paste_center(img, BAG, 220, GROUND - 40, scale=1 + 0.06 * shine)
    if t > 4.4:
        d = SD(img)
        for i in range(3):
            ang = t * 2 + i * 2.1
            x, y = 220 + math.cos(ang) * 70, GROUND - 70 + math.sin(ang) * 30
            d.polygon(star_points(x, y, 8), fill=(255, 236, 150, 220))
    if t > 12.3:
        paste_center(img, ICECREAM, 640, 300, scale=max(0.01, ease_back((t - 12.3) / 0.4)))
    return img


def scene4(t, gt):
    img, night = base_scene(4, t)
    speaker = speaker_at(gt)
    no = t < 1.6
    place(img, rian(eye="open", mouth=talkmouth(speaker, "rian", gt), brow="worried" if no else "normal",
                    arm_r=120 if no else 12, leg_phase=t * 8 if t > 4.4 else 0, flip=True),
          lerp(430, 330, ease_in_out((t - 4.4) / 3.0)) if t > 4.4 else 430, scale=0.72)
    place(img, trisha(mouth=talkmouth(speaker, "trisha", gt), leg_phase=t * 8 + 2 if t > 4.4 else 0),
          lerp(560, 460, ease_in_out((t - 4.4) / 3.0)) if t > 4.4 else 560, scale=0.72)
    paste_center(img, BAG, lerp(220, 300, ease_in_out(t / 4.4)) if t < 4.4 else 340, GROUND - 40)
    if t < 1.6:
        paste_center(img, ICECREAM, 620, 300)
        d = SD(img)
        d.line([(570, 240), (670, 360)], fill=(230, 50, 50), width=16)
        d.line([(670, 240), (570, 360)], fill=(230, 50, 50), width=16)
    return img


def scene5(t, gt):
    img, night = base_scene(5, t)
    img.paste(SHOP, (int(40 * S), int(GROUND * S - SHOP.height)), SHOP)
    speaker = speaker_at(gt)
    surprised = t < 6.5
    place(img, shopkeeper(eye="wide" if surprised else "open", mouth="open" if surprised else talkmouth(speaker, "shopkeeper", gt),
                          brow="raise" if surprised else "normal", arm_l=100 if t > 6.6 else 12, arm_r=100 if t > 6.6 else 12),
          250, ground=GROUND - 60, scale=0.85)
    hand_over = ease_in_out((t - 1.0) / 2.5)
    place(img, rian(mouth=talkmouth(speaker, "rian", gt), arm_l=110 if t < 4 else 12), 500, scale=0.72, flip=True)
    place(img, trisha(mouth=talkmouth(speaker, "trisha", gt), arm_r=110 if t < 4 else 12), 640, scale=0.72, flip=True)
    bx = lerp(470, 330, hand_over)
    by = lerp(GROUND - 150, GROUND - 130, hand_over)
    paste_center(img, BAG, bx, by)
    return img


def scene6(t, gt):
    img, night = base_scene(6, t)
    img.paste(SHOP, (int(40 * S), int(GROUND * S - SHOP.height)), SHOP)
    speaker = speaker_at(gt)
    place(img, shopkeeper(mouth=talkmouth(speaker, "shopkeeper", gt), eye="happy", arm_r=110), 250, ground=GROUND - 60, scale=0.85)
    place(img, rian(eye="happy", mouth=talkmouth(speaker, "rian", gt)), 500, scale=0.72, flip=True)
    place(img, trisha(eye="happy", mouth="open" if int(t * 4) % 2 == 0 else "smile", arm_r=130), 640, scale=0.72, flip=True)
    give = ease_in_out((t - 5.0) / 1.5)
    paste_center(img, CHOCO, lerp(330, 600, give), lerp(GROUND - 130, GROUND - 170, give), angle=20 * math.sin(t * 3))
    d = SD(img)
    for i in range(6):
        ang = t * 1.6 + i * 1.05
        x, y = 560 + math.cos(ang) * (90 + 10 * math.sin(t * 3 + i)), 320 + math.sin(ang) * 60
        d.polygon(star_points(x, y, 9 + 3 * math.sin(t * 4 + i)), fill=(255, 236, 150, 230))
    return img


def scene7(t, gt):
    img, night = base_scene(7, t)
    speaker = speaker_at(gt)
    if t < 3.6:
        mx = 900
        img.paste(MOSQUE, (int(mx * S - MOSQUE.width / 2), int(GROUND * S - MOSQUE.height)), MOSQUE)
        d = SD(img)
        for i in range(3):
            r = 40 + ((t * 60 + i * 40) % 120)
            a = int(200 * (1 - (r - 40) / 120))
            d.arc([mx - 160 - r, 300 - r, mx - 160 + r, 300 + r], 300, 60, fill=(255, 236, 190, a), width=5)
        bubble(img, AZAAN_TEXT, 620, 110, alpha=int(255 * clamp(min(t / 0.6, (3.6 - t) / 0.6))))
        place(img, rian(eye="happy"), 420, scale=0.72)
        place(img, trisha(eye="happy"), 560, scale=0.72)
        return img
    d = SD(img)
    d.ellipse([330, GROUND - 60, 950, GROUND + 70], fill=(150, 100, 66))
    d.ellipse([350, GROUND - 52, 930, GROUND + 50], fill=(190, 140, 96))
    for px in (450, 640, 830):
        d.ellipse([px - 42, GROUND - 40, px + 42, GROUND + 6], fill=(240, 240, 235))
        d.ellipse([px - 24, GROUND - 30, px + 24, GROUND - 2], fill=(210, 170, 110))
    place(img, mother(arm_r=140 if 10 < t < 13 else 30, mouth=talkmouth(speaker, "mother", gt)), 1010, scale=0.95, flip=True)
    fast = 6.7 < t < 10.0
    place(img, rian(mouth="open" if fast and int(t * 8) % 2 == 0 else talkmouth(speaker, "rian", gt),
                    arm_r=140 if fast else 30, eye="open"), 450, scale=0.72)
    place(img, trisha(mouth=talkmouth(speaker, "trisha", gt), arm_r=40), 640, scale=0.72, flip=True)
    place(img, father(mouth=talkmouth(speaker, "father", gt)), 830, scale=0.95, flip=True)
    if 13.1 < t < 17.1:
        bubble(img, BISMILLAH, 450, 110, scale=max(0.01, ease_back((t - 13.1) / 0.5)))
    if 12.4 < t < 15.4:
        d.ellipse([500, GROUND - 190, 560, GROUND - 130], outline=ACCENT, width=5)
    return img


def scene8(t, gt):
    img, night = base_scene(8, t)
    speaker = speaker_at(gt)
    d = SD(img)
    d.rectangle([0, 120, 520, GROUND], fill=(46, 48, 92))
    d.rectangle([120, 170, 400, 420], fill=(90, 110, 170))
    d.rectangle([120, 170, 400, 420], outline=(30, 32, 66), width=12)
    d.line([(260, 170), (260, 420)], fill=(30, 32, 66), width=10)
    d.line([(120, 295), (400, 295)], fill=(30, 32, 66), width=10)
    place(img, rian(eye="happy", mouth=talkmouth(speaker, "rian", gt), arm_l=30), 300, ground=GROUND, scale=0.8)
    if t > 6.4:
        x = lerp(700, 560, ease_out((t - 6.4) / 2.0))
        place(img, father(mouth=talkmouth(speaker, "father", gt), arm_r=60 if t > 12 else 12), x, scale=0.95, flip=True)
    return img


def scene9(t, gt):
    img, night = base_scene(9, t)
    speaker = speaker_at(gt)
    pat = 9.5 < t < 13.0
    place(img, rian(eye="happy" if t > 12.6 else "open", mouth="open" if pat else talkmouth(speaker, "rian", gt),
                    arm_l=40 if t > 12.6 else 12), 520, scale=0.8)
    place(img, father(mouth=talkmouth(speaker, "father", gt), arm_r=150 if pat else 30, eye="happy" if t > 12.6 else "open"),
          760, scale=0.95, flip=True)
    if pat:
        d = SD(img)
        for i in range(3):
            ang = t * 3 + i * 2.1
            d.polygon(star_points(520 + math.cos(ang) * 70, 250 + math.sin(ang) * 30, 8), fill=(255, 236, 150, 220))
    if t > 14.6:
        bubble(img, DUA_TEXT, 520, 110, scale=max(0.01, ease_back((t - 14.6) / 0.5)))
    return img


def scene10(t, gt):
    img, night = base_scene(10, t)
    d = SD(img)
    items = [(MORAL_0, 2.84, 170), (MORAL_1, 4.72, 280), (MORAL_2, 6.54, 370), (MORAL_3, 8.26, 460)]
    for txt, start, y in items:
        if t >= start:
            a = int(255 * clamp((t - start) / 0.5))
            layer = txt.copy()
            if a < 255:
                layer.putalpha(layer.getchannel("A").point([int(i * a / 255) for i in range(256)]))
            paste_center(img, layer, LW / 2, y, scale=max(0.01, ease_back((t - start) / 0.6)))
            d.polygon(star_points(170, y, 14, t), fill=(255, 214, 130, a))
            d.polygon(star_points(1110, y, 14, -t), fill=(255, 214, 130, a))
    return img


SCENE_FUNCS = [scene0, scene1, scene2, scene3, scene4, scene5, scene6, scene7, scene8, scene9, scene10]


def scene_index_at(gt):
    for i, (start, end, *_rest) in enumerate(SCENES):
        if start <= gt < end:
            return i
    return len(SCENES) - 1


def render_scene(idx, gt):
    start = SCENES[idx][0]
    return SCENE_FUNCS[idx](max(0.0, gt - start), gt)


def add_subtitle(img, gt):
    for cap in CAPTIONS:
        if cap["start"] - 0.12 <= gt <= cap["end"] + 0.12:
            band = cap["band"]
            a = 255
            if gt < cap["start"]:
                a = int(255 * clamp((gt - (cap["start"] - 0.12)) / 0.12))
            elif gt > cap["end"]:
                a = int(255 * clamp(((cap["end"] + 0.12) - gt) / 0.12))
            if a < 255:
                band = band.copy()
                band.putalpha(band.getchannel("A").point([int(i * a / 255) for i in range(256)]))
            img.paste(band, (0, int(SUB_TOP * S)), band)
            return


def add_overlays(img, gt, duration):
    overlay = new_layer()
    d = ImageDraw.Draw(overlay)
    d.rectangle([0, 0, W, int(6 * S)], fill=(255, 255, 255, 40))
    d.rectangle([0, 0, int(W * clamp(gt / duration)), int(6 * S)], fill=ACCENT + (255,))
    wm_w = WATERMARK.width + int(70 * S)
    d.rounded_rectangle([int(18 * S), int(18 * S), int(18 * S) + wm_w, int(66 * S)], radius=int(18 * S), fill=(8, 14, 34, 110))
    d.ellipse([int(32 * S), int(30 * S), int(56 * S), int(54 * S)], fill=ACCENT + (255,))
    img = Image.alpha_composite(img, overlay)
    img.paste(WATERMARK, (int(66 * S), int(30 * S)), WATERMARK)
    return img


def render_frame(gt, duration=DURATION):
    global GT
    GT = gt
    idx = scene_index_at(gt)
    end = SCENES[idx][1]
    img = render_scene(idx, gt)
    if idx < len(SCENES) - 1 and gt > end - XFADE:
        next_img = render_scene(idx + 1, gt)
        img = Image.blend(img, next_img, ease_in_out((gt - (end - XFADE)) / XFADE))
    add_subtitle(img, gt)
    img = add_overlays(img, gt, duration)
    fade = 1.0
    if gt < 0.5:
        fade = gt / 0.5
    if gt > duration - 0.8:
        fade = min(fade, (duration - gt) / 0.8)
    if fade < 1.0:
        img = Image.blend(Image.new("RGBA", (W, H), (0, 0, 0, 255)), img, clamp(fade))
    return img.convert("RGB")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stills", type=str, default=None)
    ap.add_argument("--out", type=str, default=OUT)
    args = ap.parse_args()
    if args.stills:
        os.makedirs("/tmp/stills2", exist_ok=True)
        for t in [float(x) for x in args.stills.split(",")]:
            render_frame(t).save(f"/tmp/stills2/frame_{t:06.2f}.png")
            print("still", t, flush=True)
        return
    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    cmd = [ffmpeg, "-y", "-hide_banner", "-loglevel", "error",
           "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "pipe:0",
           "-i", AUDIO,
           "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-b:a", "96k", "-shortest", "-movflags", "+faststart", args.out]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    total = int(DURATION * FPS)
    try:
        for n in range(total):
            frame = render_frame(n / FPS)
            proc.stdin.write(frame.tobytes())
            if n % 150 == 0:
                print(f"frame {n}/{total}", flush=True)
    finally:
        proc.stdin.close()
        proc.wait()
    print("done:", args.out, "rc=", proc.returncode, flush=True)


if __name__ == "__main__":
    main()
