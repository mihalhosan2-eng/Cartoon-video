import html
import math
import os
import random
import re

ROOT = os.path.dirname(os.path.abspath(__file__))
DURATION = 165.09
GROUND = 560


def parse_time(s):
    h, m, rest = s.split(":")
    sec, ms = rest.split(",")
    return int(h) * 3600 + int(m) * 60 + int(sec) + int(ms) / 1000


raw = open(f"{ROOT}/assets/story.srt", encoding="utf-8").read()
pat = re.compile(r"\d+\n(\d{2}:\d{2}:\d{2},\d{3}) --> (\d{2}:\d{2}:\d{2},\d{3})\n(.*?)(?=\n\n|\Z)", re.S)
CAPS = []
for start, end, text in pat.findall(raw):
    CAPS.append({"start": parse_time(start), "end": parse_time(end), "text": " ".join(text.strip().split("\n"))})


def esc(s):
    return html.escape(s, quote=False)


def character(cid, shirt, skin, hair, pants, hijab=None, beard=False):
    p = []
    shoe = "#282A36"
    for side, hip in (("L", 85), ("R", 135)):
        p.append(f'<g id="{cid}-leg{side}"><line x1="{hip}" y1="262" x2="{hip}" y2="378" stroke="{pants}" stroke-width="26" stroke-linecap="round"/><ellipse cx="{hip}" cy="386" rx="20" ry="11" fill="{shoe}"/></g>')
    p.append(f'<rect x="62" y="138" width="116" height="134" rx="32" fill="{shirt}"/>')
    p.append(f'<rect x="98" y="112" width="44" height="36" fill="{skin}"/>')
    for side, sx in (("L", 68), ("R", 172)):
        p.append(f'<g id="{cid}-arm{side}"><line x1="{sx}" y1="168" x2="{sx}" y2="252" stroke="{skin}" stroke-width="18" stroke-linecap="round"/><line x1="{sx}" y1="168" x2="{sx}" y2="208" stroke="{shirt}" stroke-width="24" stroke-linecap="round"/><circle cx="{sx}" cy="256" r="12" fill="{skin}"/></g>')
    if hijab:
        p.append(f'<ellipse cx="110" cy="84" rx="60" ry="66" fill="{hijab}"/>')
        p.append(f'<ellipse cx="110" cy="82" rx="48" ry="52" fill="{hijab}"/>')
        p.append(f'<ellipse cx="110" cy="92" rx="40" ry="42" fill="{skin}"/>')
    else:
        p.append(f'<circle cx="110" cy="82" r="46" fill="{skin}"/>')
        p.append(f'<path d="M64 82 A46 46 0 0 1 156 82 Z" fill="{hair}"/>')
        p.append(f'<ellipse cx="70" cy="66" rx="10" ry="15" fill="{hair}"/>')
        p.append(f'<ellipse cx="150" cy="66" rx="10" ry="15" fill="{hair}"/>')
    if not hijab:
        p.append('<circle cx="63" cy="82" r="7" fill="%s"/><circle cx="157" cy="82" r="7" fill="%s"/>' % (skin, skin))
    if beard:
        p.append(f'<ellipse cx="110" cy="122" rx="40" ry="30" fill="{hair}"/>')
        p.append(f'<ellipse cx="110" cy="102" rx="22" ry="14" fill="{skin}"/>')
    p.append(f'<g id="{cid}-eyes"><ellipse cx="92" cy="82" rx="9" ry="11" fill="#fff"/><circle cx="92" cy="83" r="4.5" fill="#282020"/><circle cx="94" cy="80" r="1.6" fill="#fff"/><ellipse cx="128" cy="82" rx="9" ry="11" fill="#fff"/><circle cx="128" cy="83" r="4.5" fill="#282020"/><circle cx="130" cy="80" r="1.6" fill="#fff"/></g>')
    p.append(f'<g id="{cid}-eyesHappy" opacity="0"><path d="M82 86 Q92 72 102 86" stroke="#282020" stroke-width="4" fill="none" stroke-linecap="round"/><path d="M118 86 Q128 72 138 86" stroke="#282020" stroke-width="4" fill="none" stroke-linecap="round"/></g>')
    p.append(f'<g id="{cid}-brow"><path d="M80 60 L102 60 M118 60 L140 60" stroke="{hair}" stroke-width="5" stroke-linecap="round"/></g>')
    p.append(f'<g id="{cid}-browWorried" opacity="0"><path d="M80 58 L102 66 M118 66 L140 58" stroke="{hair}" stroke-width="5" stroke-linecap="round"/></g>')
    p.append('<path d="M110 88 L106 102 L114 102" stroke="#D6A07C" stroke-width="3" fill="none" stroke-linecap="round"/>')
    p.append('<path d="M92 112 Q110 132 128 112" stroke="#96504 6" stroke-width="4" fill="none" stroke-linecap="round"/>'.replace("#96504 6", "#965046"))
    p.append(f'<g id="{cid}-mouthOpen" opacity="0"><ellipse cx="110" cy="118" rx="14" ry="12" fill="#963C3C"/><rect x="100" y="108" width="20" height="8" rx="4" fill="#fff"/></g>')
    p.append('<ellipse cx="82" cy="102" rx="8" ry="6" fill="#F4B296"/><ellipse cx="138" cy="102" rx="8" ry="6" fill="#F4B296"/>')
    return f'<g id="{cid}" class="char">' + "".join(p) + "</g>"


def tree(tid, x, sc):
    blobs = [(180, 90, 78, "#2E7D42"), (100, 130, 58, "#358A48"), (262, 122, 62, "#3B974E"), (180, 30, 56, "#2A7540"), (120, 60, 48, "#328045"), (246, 56, 50, "#3A9150")]
    p = [f'<g id="{tid}" transform="translate({x - 180 * sc},{GROUND - 400 * sc}) scale({sc})">']
    p.append('<polygon points="150,400 210,400 196,170 164,170" fill="#7A5636"/>')
    p.append('<path d="M180 220 L110 140 M180 200 L260 120" stroke="#7A5636" stroke-width="16" stroke-linecap="round"/>')
    p.append(f'<g id="{tid}-leaves">')
    for cx, cy, r, c in blobs:
        p.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{c}"/>')
    for cx, cy, r in [(150, 70, 22), (220, 100, 18), (110, 120, 16)]:
        p.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#58AA5A"/>')
    p.append("</g></g>")
    return "".join(p)


def house(hid, x, w, h, wall, roof):
    p = [f'<g id="{hid}" transform="translate({x},{GROUND - h})">']
    p.append(f'<rect x="10" y="70" width="{w - 20}" height="{h - 70}" fill="{wall}"/>')
    p.append(f'<polygon points="0,74 {w / 2},6 {w},74" fill="{roof}"/>')
    p.append(f'<rect x="{w / 2 - 22}" y="{h - 70}" width="44" height="70" fill="#463028"/>')
    for wx in (30, w - 66):
        p.append(f'<rect x="{wx}" y="96" width="36" height="40" fill="#788CAA"/>')
    p.append("</g>")
    p.append(f'<g id="{hid}-lights" opacity="0">')
    for wx in (30, w - 66):
        p.append(f'<rect x="{x + wx}" y="{GROUND - h + 96}" width="36" height="40" fill="#FFD682"/>')
    p.append("</g>")
    return "".join(p)


def cloud(cid, x, y, s):
    p = [f'<g id="{cid}" transform="translate({x},{y}) scale({s})" opacity="0.85">']
    for dx, dy, r in [(-45, 8, 30), (0, -6, 40), (45, 8, 28), (10, 14, 34)]:
        p.append(f'<circle cx="{dx}" cy="{dy}" r="{r}" fill="#ffffff"/>')
    p.append("</g>")
    return "".join(p)


def village_svg():
    p = ['<svg id="stage" viewBox="0 0 1280 720" width="1920" height="1080" data-layout-ignore>']
    p.append('''<defs>
<linearGradient id="gDay" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFB75E"/><stop offset="1" stop-color="#FF785A"/></linearGradient>
<linearGradient id="gSunset" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FA926E"/><stop offset="1" stop-color="#CE5C80"/></linearGradient>
<linearGradient id="gDusk" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#5E54A0"/><stop offset="1" stop-color="#D2788C"/></linearGradient>
<linearGradient id="gNight" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#101842"/><stop offset="1" stop-color="#2E3274"/></linearGradient>
</defs>''')
    p.append('<rect id="skyDay" x="0" y="0" width="1280" height="720" fill="url(#gDay)"/>')
    p.append('<rect id="skySunset" x="0" y="0" width="1280" height="720" fill="url(#gSunset)" opacity="0"/>')
    p.append('<rect id="skyDusk" x="0" y="0" width="1280" height="720" fill="url(#gDusk)" opacity="0"/>')
    p.append('<rect id="skyNight" x="0" y="0" width="1280" height="720" fill="url(#gNight)" opacity="0"/>')
    p.append('<g id="sun" transform="translate(170,150)"><circle r="54" fill="#FFE082"/><circle r="32" fill="#FFEEB0"/>')
    for i in range(12):
        a = i * math.pi / 6
        p.append(f'<line x1="{math.cos(a) * 66:.1f}" y1="{math.sin(a) * 66:.1f}" x2="{math.cos(a) * 88:.1f}" y2="{math.sin(a) * 88:.1f}" stroke="#FFECAA" stroke-width="6" stroke-linecap="round"/>')
    p.append("</g>")
    p.append('<g id="moon" transform="translate(1080,110)" opacity="0"><circle r="70" fill="#F0F0D2" opacity="0.12"/><circle r="46" fill="#F8F4D6"/><circle cx="-18" cy="-10" r="10" fill="#E2DCBE"/><circle cx="16" cy="20" r="12" fill="#E2DCBE"/></g>')
    rng = random.Random(7)
    for gi in range(3):
        p.append(f'<g id="stars{gi}" opacity="0">')
        for _ in range(24):
            x = rng.uniform(20, 1260)
            y = rng.uniform(20, 400)
            r = rng.uniform(1.5, 3.2)
            p.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r:.1f}" fill="#FFFADC"/>')
        p.append("</g>")
    p.append(cloud("cloud0", 300, 130, 1.0))
    p.append(cloud("cloud1", 760, 90, 0.8))
    p.append(cloud("cloud2", 1120, 190, 0.9))
    for i in range(3):
        p.append(f'<path id="bird{i}" d="M-11 -6 Q0 3 11 -6" stroke="#463C50" stroke-width="3" fill="none" stroke-linecap="round" transform="translate({200 + i * 380},{110 + i * 42})"/>')
    p.append('<rect x="0" y="560" width="1280" height="160" fill="#46825A"/>')
    p.append('<rect x="0" y="560" width="1280" height="10" fill="#3A704C"/>')
    p.append(house("house0", 10, 190, 210, "#B06E78", "#784254"))
    p.append(house("house1", 240, 150, 170, "#96789C", "#604664"))
    p.append(house("house2", 480, 210, 230, "#BE826E", "#824C46"))
    p.append(house("house3", 730, 160, 190, "#A68C78", "#6E5446"))
    p.append(tree("tree0", 120, 0.55))
    p.append(tree("tree1", 640, 0.7))
    p.append(tree("tree2", 1020, 1.0))
    p.append(tree("tree3", 1235, 0.5))
    for bx, br in [(60, 22), (200, 18), (380, 24), (560, 18), (700, 22), (860, 18), (1140, 22)]:
        p.append(f'<ellipse cx="{bx}" cy="{GROUND - br * 0.4}" rx="{br}" ry="{br * 0.6}" fill="#388C4A"/>')
    for fx in range(0, 320, 42):
        p.append(f'<rect x="{fx}" y="{GROUND - 34}" width="8" height="34" fill="#966E46"/>')
    p.append(f'<rect x="0" y="{GROUND - 26}" width="320" height="8" fill="#966E46"/><rect x="0" y="{GROUND - 10}" width="320" height="6" fill="#966E46"/>')
    p.append('<g id="shop" opacity="0" transform="translate(40,230)"><rect x="10" y="90" width="380" height="240" fill="#FAE0B2"/><rect x="0" y="0" width="400" height="96" fill="#E25A5A"/>')
    for i in range(8):
        x0 = i * 50
        p.append(f'<polygon points="{x0},96 {x0 + 25},96 {x0 + 35},130 {x0 + 10},130" fill="{"#FFFAF0" if i % 2 == 0 else "#E25A5A"}"/>')
    p.append('<rect x="90" y="20" width="220" height="56" fill="#784628"/>')
    p.append('<text x="200" y="58" text-anchor="middle" font-family="Hind Siliguri" font-weight="700" font-size="30" fill="#FFF4D6">মুদি দোকান</text>')
    p.append('<rect x="30" y="180" width="340" height="70" fill="#96643C"/><rect x="30" y="168" width="340" height="16" fill="#B48254"/>')
    for i, cx in enumerate((70, 130, 190, 250, 310)):
        p.append(f'<circle cx="{cx}" cy="154" r="14" fill="{["#E65050", "#FABE3C", "#5AAA5A"][i % 3]}"/>')
    p.append('<rect x="140" y="260" width="120" height="70" fill="#785032"/></g>')
    p.append('<g id="mosque" opacity="0" transform="translate(750,300)"><rect x="60" y="120" width="180" height="140" fill="#282C54"/><path d="M80 120 A70 70 0 0 1 220 120 Z" fill="#282C54"/><rect x="146" y="10" width="8" height="36" fill="#282C54"/><circle cx="150" cy="12" r="8" fill="#282C54"/><rect x="20" y="60" width="24" height="200" fill="#282C54"/><path d="M14 60 A18 22 0 0 1 50 60 Z" fill="#282C54"/><rect x="256" y="60" width="24" height="200" fill="#282C54"/><path d="M250 60 A18 22 0 0 1 286 60 Z" fill="#282C54"/><path d="M130 220 A20 25 0 0 1 170 220 Z" fill="#FFD682"/></g>')
    p.append('<g id="azaanWaves" opacity="0"><path d="M700 300 A60 60 0 0 1 700 380" stroke="#FFECBE" stroke-width="5" fill="none"/><path d="M670 280 A90 90 0 0 1 670 400" stroke="#FFECBE" stroke-width="5" fill="none" opacity="0.6"/></g>')
    p.append('<g id="dinner" opacity="0"><ellipse cx="640" cy="550" rx="310" ry="65" fill="#966442"/><ellipse cx="640" cy="545" rx="290" ry="50" fill="#BE8C60"/>')
    for px in (450, 640, 830):
        p.append(f'<ellipse cx="{px}" cy="{GROUND - 16}" rx="42" ry="23" fill="#F0F0EB"/><ellipse cx="{px}" cy="{GROUND - 16}" rx="24" ry="14" fill="#D2AA6E"/>')
    p.append("</g>")
    p.append('<g id="room" opacity="0"><rect x="0" y="120" width="520" height="440" fill="#2E305C"/><rect x="120" y="170" width="280" height="250" fill="#5A6EAA"/><rect x="120" y="170" width="280" height="250" fill="none" stroke="#1E2042" stroke-width="12"/><path d="M260 170 L260 420 M120 295 L400 295" stroke="#1E2042" stroke-width="10"/></g>')
    p.append(character("rian", "#2684FF", "#F2C49E", "#2A2020", "#344064"))
    p.append(character("trisha", "#FF6E9F", "#F2C49E", "#2A2020", "#344064", hijab="#EC407A"))
    p.append(character("grandpa", "#926842", "#DEAC84", "#EEEEEE", "#5A4636", beard=True))
    p.append(character("shopkeeper", "#F59E0B", "#DEAC84", "#3C322E", "#344064"))
    p.append(character("mother", "#7E57C2", "#F2C49E", "#2A2020", "#7E57C2", hijab="#7E57C2"))
    p.append(character("father", "#26A69A", "#F2C49E", "#1E1A1E", "#344064"))
    p.append('<g id="ball"><circle r="22" fill="#F47C2E" stroke="#B4501E" stroke-width="2"/><path d="M-26 -6 A28 28 0 0 1 26 -6" stroke="#FFF0DC" stroke-width="4" fill="none"/><path d="M-6 -26 A28 28 0 0 1 -6 26" stroke="#FFF0DC" stroke-width="4" fill="none"/><ellipse cx="-8" cy="-8" rx="6" ry="5" fill="#FFBE8C"/></g>')
    p.append('<g id="bag" opacity="0"><ellipse cx="0" cy="14" rx="35" ry="35" fill="#343442" stroke="#1E1E28" stroke-width="2"/><polygon points="-15,-16 15,-16 9,-38 -9,-38" fill="#464656"/><path d="M-15 -20 L15 -20" stroke="#F0C85A" stroke-width="5"/><ellipse cx="0" cy="14" rx="15" ry="18" fill="#F0C85A"/><text x="0" y="26" text-anchor="middle" font-family="Hind Siliguri" font-weight="700" font-size="30" fill="#6E5014">৳</text></g>')
    p.append('<g id="icecream" opacity="0"><polygon points="-16,-4 16,-4 0,52" fill="#DEAA5A"/><circle cx="-8" cy="-18" r="16" fill="#FA96AA"/><circle cx="8" cy="-18" r="16" fill="#FAE696"/><circle cx="0" cy="-36" r="16" fill="#96D2FA"/><circle cx="4" cy="-40" r="4" fill="#DC3C3C"/></g>')
    p.append('<g id="iceCross" opacity="0"><path d="M-50 -60 L50 60 M50 -60 L-50 60" stroke="#E63232" stroke-width="16" stroke-linecap="round"/></g>')
    p.append('<g id="choco" opacity="0"><rect x="-35" y="-23" width="70" height="46" rx="6" fill="#82502C" stroke="#5A361E" stroke-width="2"/><path d="M-22 -21 L-22 21 M0 -21 L0 21 M22 -21 L22 21 M-33 0 L33 0" stroke="#5A361E" stroke-width="2"/><rect x="-33" y="-9" width="66" height="18" fill="#DC3C5A"/></g>')
    p.append('<g id="sparkles" opacity="0">')
    for i in range(6):
        p.append(f'<path id="spark{i}" d="M0 -10 L3 -3 L10 0 L3 3 L0 10 L-3 3 L-10 0 L-3 -3 Z" fill="#FFEC96" transform="translate({500 + i * 30},{300 + (i % 3) * 40})"/>')
    p.append("</g>")
    p.append('<circle id="handRing" cx="487" cy="449" r="30" fill="none" stroke="#FFC107" stroke-width="5" opacity="0"/>')
    p.append('<rect id="nightTint" x="0" y="0" width="1280" height="720" fill="#0B1230" opacity="0"/>')
    p.append('<rect id="fade" x="0" y="0" width="1280" height="720" fill="#000000" opacity="1"/>')
    p.append("</svg>")
    return "".join(p)


js = []


def to(sel, vars, t):
    js.append(f"tl.to({sel!r},{{{vars}}},{round(t, 3)});")


def fromto(sel, f, v, t):
    js.append(f"tl.fromTo({sel!r},{{{f}}},{{{v}}},{round(t, 3)});")


def setv(sel, vars, t):
    js.append(f"tl.set({sel!r},{{{vars}}},{round(t, 3)});")


def base_xy(X, G, sc):
    return X - sc * 120, G - sc * 410


def char_init(cid, X, G, sc, visible):
    a, b = base_xy(X, G, sc)
    fromto(f"#{cid}", f"x:{a},y:{b},scale:{sc},opacity:0", f"x:{a},y:{b},scale:{sc},opacity:{1 if visible else 0},duration:0.01", 0)
    setv(f"#{cid}-eyes", 'svgOrigin:"110 82"', 0)
    setv(f"#{cid}-armL", 'svgOrigin:"68 168"', 0)
    setv(f"#{cid}-armR", 'svgOrigin:"172 168"', 0)
    setv(f"#{cid}-legL", 'svgOrigin:"85 262"', 0)
    setv(f"#{cid}-legR", 'svgOrigin:"135 262"', 0)


def char_move(cid, t, dur, X, G, sc, ease="power1.inOut"):
    a, b = base_xy(X, G, sc)
    to(f"#{cid}", f"x:{a},y:{b},scale:{sc},duration:{dur},ease:\"{ease}\"", t)


def char_opacity(cid, t, val, dur=0.4):
    to(f"#{cid}", f"opacity:{val},duration:{dur}", t)


def char_jump(cid, t, height, G, sc, up=0.28, down=0.28):
    _, b = base_xy(0, G, sc)
    to(f"#{cid}", f"y:{b - height},duration:{up},ease:\"power2.out\"", t)
    to(f"#{cid}", f"y:{b},duration:{down},ease:\"power2.in\"", t + up)


def char_walk(cid, t, dur, X0, X1, G, sc):
    a, _ = base_xy(X1, G, sc)
    to(f"#{cid}", f"x:{a},scale:{sc},duration:{dur},ease:\"power1.inOut\"", t)
    to(f"#{cid}-legL", f"rotation:22,duration:0.24,repeat:{max(1, int(dur / 0.24) - 1)},yoyo:true,ease:\"sine.inOut\"", t)
    to(f"#{cid}-legR", f"rotation:-22,duration:0.24,repeat:{max(1, int(dur / 0.24) - 1)},yoyo:true,ease:\"sine.inOut\"", t)
    n = int(dur / 0.6)
    _, b = base_xy(0, G, sc)
    for i in range(n):
        tt = t + i * 0.6
        to(f"#{cid}", f"y:{b - 4},duration:0.3,ease:\"sine.out\"", tt)
        to(f"#{cid}", f"y:{b},duration:0.3,ease:\"sine.in\"", tt + 0.3)


def char_blinks(cid, t0, t1, phase):
    t = t0 + phase
    while t < t1 - 0.2:
        to(f"#{cid}-eyes", "scaleY:0.08,duration:0.06", t)
        to(f"#{cid}-eyes", "scaleY:1,duration:0.08", t + 0.06)
        t += 3.6


def char_talk(cid, intervals):
    for s, e in intervals:
        t = s
        while t < e - 0.1:
            to(f"#{cid}-mouthOpen", "opacity:1,duration:0.01", t)
            to(f"#{cid}-mouthOpen", "opacity:0,duration:0.01", t + 0.1)
            t += 0.2


def arm(cid, side, angle, t, dur=0.3, ease="back.out(1.7)"):
    to(f"#{cid}-arm{side}", f"rotation:{angle},duration:{dur},ease:\"{ease}\"", t)


def arm_osc(cid, side, angle, amp, t, dur, period=0.24):
    to(f"#{cid}-arm{side}", f"rotation:{angle + amp},duration:{period},repeat:{max(1, int(dur / period) - 1)},yoyo:true,ease:\"sine.inOut\"", t)


def show_group(sel, t0, t1, fade=0.4):
    fromto(sel, "opacity:0", f"opacity:1,duration:{fade}", t0)
    to(sel, f"opacity:0,duration:{fade}", t1 - fade)


CHAR_DEFS = {
    "rian": dict(X=430, G=GROUND, sc=0.72, vis=True),
    "trisha": dict(X=700, G=GROUND, sc=0.72, vis=True),
    "grandpa": dict(X=-80, G=GROUND, sc=1.0, vis=False),
    "shopkeeper": dict(X=250, G=500, sc=0.85, vis=False),
    "mother": dict(X=1010, G=GROUND, sc=0.95, vis=False),
    "father": dict(X=830, G=GROUND, sc=0.95, vis=False),
}
for cid, d in CHAR_DEFS.items():
    char_init(cid, d["X"], d["G"], d["sc"], d["vis"])

SPEAK_MAP = [("রিয়ান", "rian"), ("তৃষা", "trisha"), ("দাদাভাই", "grandpa"), ("মা", "mother"), ("বাবা", "father"), ("দোকানদার", "shopkeeper")]
speech = {cid: [] for cid in CHAR_DEFS}
for cap in CAPS:
    for prefix, cid in SPEAK_MAP:
        if cap["text"].startswith(prefix):
            speech[cid].append((cap["start"], cap["end"]))
            break

VIS = {
    "rian": [(0, 155.453)],
    "trisha": [(0, 116.569)],
    "grandpa": [(17.381, 45.084)],
    "shopkeeper": [(67.525, 89.548)],
    "mother": [(93.0, 116.569)],
    "father": [(96.0, 116.569), (122.971, 155.453)],
}
for cid, intervals in VIS.items():
    for i, (s, e) in enumerate(intervals):
        if i > 0 or not CHAR_DEFS[cid]["vis"]:
            char_opacity(cid, s, 1)
        char_opacity(cid, e, 0)
    char_blinks(cid, 0.9, 155.0, 0.0 if cid in ("rian", "trisha") else 1.3)
    char_talk(cid, speech[cid])

char_move("rian", 0, 3, 470, GROUND, 0.72)
char_move("rian", 3, 3, 390, GROUND, 0.72)
char_move("rian", 6, 3, 470, GROUND, 0.72)
char_move("rian", 9, 3.121, 430, GROUND, 0.72)
char_move("trisha", 0, 3, 660, GROUND, 0.72)
char_move("trisha", 3, 3, 740, GROUND, 0.72)
char_move("trisha", 6, 3, 660, GROUND, 0.72)
char_move("trisha", 9, 3.121, 700, GROUND, 0.72)
to("#ball", "x:565,y:536,duration:0.01", 0)
for i in range(18):
    t = i * 0.64
    to("#ball", f"x:{565 + 90 * math.sin((t + 0.32) * 1.6):.1f},duration:0.64,ease:\"none\"", t)
    to("#ball", "y:446,duration:0.32,ease:\"power2.out\"", t)
    to("#ball", "y:536,duration:0.32,ease:\"power2.in\"", t + 0.32)

char_move("rian", 12.121, 0.01, 700, GROUND, 0.72)
char_move("trisha", 12.121, 0.01, 480, GROUND, 0.72)
to("#ball", "x:1090,y:300,duration:0.01", 12.121)
to("#ball", "rotation:15,duration:0.25,repeat:70,yoyo:true,ease:\"sine.inOut\"", 12.121)
arm("rian", "R", 140, 12.5, 0.4)
arm("rian", "R", 12, 15.5, 0.4)
to("#rian-browWorried", "opacity:1,duration:0.2", 12.121)
to("#rian-browWorried", "opacity:0,duration:0.2", 15.561)
arm_osc("trisha", "L", 45, 25, 15.561, 3.221)
arm_osc("trisha", "R", -45, -25, 15.561, 3.221)
to("#trisha-eyesHappy", "opacity:1,duration:0.2", 15.561)
to("#trisha-eyes", "opacity:0,duration:0.2", 15.561)
to("#trisha-eyesHappy", "opacity:0,duration:0.2", 18.782)
to("#trisha-eyes", "opacity:1,duration:0.2", 18.782)
char_walk("grandpa", 17.381, 3.0, -80, 300, GROUND, 1.0)
arm("grandpa", "R", -140, 24.181, 0.4)

char_move("grandpa", 27.222, 0.01, 850, GROUND, 1.0)
arm_osc("grandpa", "R", -70, 20, 27.222, 2.98)
arm("grandpa", "R", 12, 30.202, 0.3)
to("#grandpa-browWorried", "opacity:0,duration:0.1", 27.5)
char_move("rian", 27.222, 0.01, 640, GROUND, 0.72)
char_move("trisha", 27.222, 0.01, 420, GROUND, 0.72)
to("#ball", "rotation:0,duration:0.01", 30.202)
fall_t = 30.202
y, v = 300.0, 0.0
g = 3400.0
while y < GROUND - 26 or abs(v) > 60:
    dt = 0.05
    v += g * dt
    y += v * dt
    if y >= GROUND - 26:
        y = GROUND - 26
        v = -v * 0.45
        if abs(v) < 60:
            break
    to("#ball", f"y:{y:.1f},duration:0.05,ease:\"none\"", fall_t)
    fall_t += 0.05
to("#ball", f"y:{GROUND - 26},duration:0.05", fall_t)
to("#ball", "x:1060,duration:1.2,ease:\"power1.out\"", 30.202)
arm("rian", "L", 150, 31.682, 0.2)
arm("rian", "R", -150, 31.682, 0.2)
for i in range(4):
    char_jump("rian", 31.682 + i * 0.56, 46, GROUND, 0.72)
to("#rian-eyesHappy", "opacity:1,duration:0.2", 31.682)
to("#rian-eyes", "opacity:0,duration:0.2", 31.682)
to("#rian-eyesHappy", "opacity:0,duration:0.2", 34.5)
to("#rian-eyes", "opacity:1,duration:0.2", 34.5)
arm("rian", "L", 12, 34.5, 0.3)
arm("rian", "R", 12, 34.5, 0.3)
to("#trisha-eyesHappy", "opacity:1,duration:0.2", 31.682)
to("#trisha-eyes", "opacity:0,duration:0.2", 31.682)
to("#trisha-eyesHappy", "opacity:0,duration:0.2", 34.5)
to("#trisha-eyes", "opacity:1,duration:0.2", 34.5)
arm("trisha", "L", 60, 31.682, 0.2)
arm("trisha", "R", -60, 31.682, 0.2)
arm("trisha", "L", 12, 34.5, 0.3)
arm("trisha", "R", 12, 34.5, 0.3)

char_walk("rian", 45.284, 4.0, 620, 430, GROUND, 0.72)
char_walk("trisha", 45.284, 4.0, 760, 560, GROUND, 0.72)
to("#ball", "x:660,y:410,duration:0.01", 45.084)
to("#ball", "x:470,duration:4.0,ease:\"power1.inOut\"", 45.284)
show_group("#bag", 45.084, 89.548)
to("#bag", "x:220,y:520,duration:0.01", 45.084)
to("#bag", "scale:1.06,duration:0.5,repeat:80,yoyo:true,ease:\"sine.inOut\"", 45.094)
to("#bag", "x:300,duration:4.4,ease:\"power1.inOut\"", 45.084)
char_jump("trisha", 49.444, 40, GROUND, 0.72)
char_jump("trisha", 50.4, 40, GROUND, 0.72)
to("#trisha-eyesHappy", "opacity:0,duration:0.1", 49.444)
to("#trisha-eyes", "opacity:1,duration:0.1", 49.444)
setv("#icecream", "x:640,y:300,scale:0.01", 57.465 - 0.01)
to("#icecream", "scale:1,duration:0.3,ease:\"back.out(1.7)\"", 57.465)
to("#iceCross", "opacity:1,duration:0.2", 58.484)
setv("#iceCross", "x:620,y:300", 58.483)
to("#icecream", "opacity:0,duration:0.2", 60.084)
to("#iceCross", "opacity:0,duration:0.2", 60.084)
to("#rian-browWorried", "opacity:1,duration:0.2", 58.484)
arm("rian", "R", 120, 58.484, 0.3)
arm("rian", "R", 12, 60.084, 0.3)
to("#rian-browWorried", "opacity:0,duration:0.2", 60.084)
char_walk("rian", 62.884, 3.0, 430, 330, GROUND, 0.72)
char_walk("trisha", 62.884, 3.0, 560, 460, GROUND, 0.72)
to("#ball", "x:370,duration:3.0,ease:\"power1.inOut\"", 62.884)
to("#ball", "opacity:0,duration:0.4", 67.525)
to("#bag", "x:340,duration:3.0,ease:\"power1.inOut\"", 62.884)

char_move("rian", 67.525, 0.01, 500, GROUND, 0.72)
char_move("trisha", 67.525, 0.01, 640, GROUND, 0.72)
to("#bag", "x:470,y:410,duration:0.01", 67.525)
to("#bag", "x:330,y:430,duration:2.5,ease:\"power1.inOut\"", 68.525)
arm("rian", "L", 110, 67.525, 0.3)
arm("trisha", "R", -110, 67.525, 0.3)
arm("rian", "L", 12, 71.525, 0.3)
arm("trisha", "R", 12, 71.525, 0.3)
to("#shopkeeper-eyesHappy", "opacity:0,duration:0.1", 67.525)
arm("shopkeeper", "L", 100, 74.165, 0.3)
arm("shopkeeper", "R", -100, 74.165, 0.3)
arm("shopkeeper", "L", 12, 82.007, 0.3)
arm("shopkeeper", "R", -110, 82.007, 0.3)
to("#shopkeeper-eyesHappy", "opacity:1,duration:0.2", 74.165)
to("#shopkeeper-eyes", "opacity:0,duration:0.2", 74.165)
arm("trisha", "R", -130, 87.246, 0.3)
to("#choco", "opacity:1,duration:0.2", 82.007)
to("#choco", "x:330,y:430,duration:0.01", 82.007)
to("#choco", "x:600,y:390,duration:1.5,ease:\"power1.inOut\"", 87.246)
show_group("#sparkles", 82.007, 89.548)
to("#sparkles", "rotation:360,duration:7.5,ease:\"none\",svgOrigin:\"560 330\"", 82.007)
to("#shop", "opacity:0,duration:0.4", 89.148)
fromto("#shop", "opacity:0", "opacity:1,duration:0.4", 67.525)
to("#choco", "opacity:0,duration:0.4", 89.148)

char_move("rian", 89.548, 0.01, 420, GROUND, 0.72)
char_move("trisha", 89.548, 0.01, 560, GROUND, 0.72)
fromto("#mosque", "opacity:0", "opacity:1,duration:0.4", 89.548)
to("#mosque", "opacity:0,duration:0.4", 92.748)
fromto("#bubAzaan", "opacity:0,scale:0.6", "opacity:1,scale:1,duration:0.4,ease:\"back.out(1.7)\"", 89.548)
to("#bubAzaan", "opacity:0,duration:0.3", 92.848)
fromto("#azaanWaves", "opacity:0", "opacity:1,duration:0.3", 89.548)
to("#azaanWaves", "opacity:0,duration:0.3", 93.148)
to("#azaanWaves", "scale:1.3,duration:1.2,repeat:2,yoyo:true,ease:\"sine.inOut\",svgOrigin:\"700 340\"", 89.548)
fromto("#dinner", "opacity:0", "opacity:1,duration:0.4", 93.148)
to("#dinner", "opacity:0,duration:0.4", 116.169)
char_move("rian", 93.148, 0.01, 450, GROUND, 0.72)
char_move("trisha", 93.148, 0.01, 640, GROUND, 0.72)
char_move("mother", 93.148, 0.01, 1010, GROUND, 0.95)
char_move("father", 96.0, 0.01, 830, GROUND, 0.95)
arm("mother", "R", -140, 99.548, 0.3)
arm("mother", "R", 30, 102.629, 0.3)
arm_osc("rian", "R", 135, 10, 96.248, 3.3, 0.2)
arm("rian", "R", 30, 99.548, 0.3)
fromto("#bubBismillah", "opacity:0,scale:0.6", "opacity:1,scale:1,duration:0.4,ease:\"back.out(1.7)\"", 102.629)
to("#bubBismillah", "opacity:0,duration:0.3", 106.648)
to("#handRing", "opacity:1,duration:0.2", 101.948)
to("#handRing", "opacity:0,duration:0.2", 104.948)

char_move("rian", 116.569, 0.01, 300, GROUND, 0.8)
char_walk("father", 122.971, 2.0, 700, 560, GROUND, 0.95)
fromto("#room", "opacity:0", "opacity:1,duration:0.4", 116.569)
to("#room", "opacity:0,duration:0.4", 133.670)
char_move("rian", 134.070, 0.01, 520, GROUND, 0.8)
char_move("father", 134.070, 0.01, 760, GROUND, 0.95)
arm_osc("father", "L", 140, 6, 143.611, 3.0, 0.3)
arm("father", "L", 30, 147.088, 0.3)
to("#rian-eyesHappy", "opacity:1,duration:0.2", 146.651)
to("#rian-eyes", "opacity:0,duration:0.2", 146.651)
arm("rian", "L", 40, 146.651, 0.3)
fromto("#bubDua", "opacity:0,scale:0.6", "opacity:1,scale:1,duration:0.4,ease:\"back.out(1.7)\"", 148.692)
to("#bubDua", "opacity:0,duration:0.3", 154.953)
char_opacity("rian", 155.053, 0)
char_opacity("father", 155.053, 0)

fromto("#titleMain", "opacity:0,scale:0.6", "opacity:1,scale:1,duration:0.5,ease:\"back.out(1.7)\"", 0.4)
fromto("#titleSub", "opacity:0,scale:0.6", "opacity:1,scale:1,duration:0.5,ease:\"back.out(1.7)\"", 0.7)
to("#titleMain", "opacity:0,duration:0.5", 5.7)
to("#titleSub", "opacity:0,duration:0.5", 5.7)

MORALS = [("#moral0", 158.293), ("#moral1", 160.173), ("#moral2", 161.993), ("#moral3", 163.713)]
for sel, t in MORALS:
    fromto(sel, "opacity:0,scale:0.6", "opacity:1,scale:1,duration:0.4,ease:\"back.out(1.7)\"", t)

to("#skySunset", "opacity:1,duration:2", 45.084)
to("#skySunset", "opacity:0.35,duration:2", 67.525)
to("#skySunset", "opacity:1,duration:2", 82.007)
to("#skyDusk", "opacity:1,duration:6", 89.548)
to("#skyNight", "opacity:1,duration:6.5", 110.0)
to("#nightTint", "opacity:0.25,duration:6", 104.0)
to("#sun", "opacity:0,duration:4", 89.548)
to("#moon", "opacity:1,duration:4", 108.0)
for gi in range(3):
    to(f"#stars{gi}", "opacity:1,duration:3", 108.0 + gi * 0.5)
    to(f"#stars{gi}", "opacity:0.35,duration:1.8,repeat:30,yoyo:true,ease:\"sine.inOut\"", 111.0 + gi * 0.6)
for i in range(3):
    to(f"#cloud{i}", f"x:{-300 + i * 200},duration:165,ease:\"none\"", 0)
    to(f"#cloud{i}", "opacity:0.15,duration:6", 100.0)
    to(f"#bird{i}", f"x:{600 + i * 200},duration:80,ease:\"none\"", 0)
    to(f"#bird{i}", "opacity:0,duration:3", 89.548)
for tid, tx in (("tree0", 120), ("tree1", 640), ("tree2", 1020), ("tree3", 1235)):
    to(f"#{tid}", f"rotation:1.2,duration:3,repeat:54,yoyo:true,ease:\"sine.inOut\",svgOrigin:\"{tx} 560\"", 0)
to("#sun", "rotation:360,duration:165,ease:\"none\",svgOrigin:\"170 150\"", 0)
to("#house0-lights", "opacity:1,duration:4", 108.0)
to("#house1-lights", "opacity:1,duration:4", 108.0)
to("#house2-lights", "opacity:1,duration:4", 108.0)
to("#house3-lights", "opacity:1,duration:4", 108.0)
setv("#progressBar", "transformOrigin:\"left center\"", 0)
fromto("#progressBar", "scaleX:0", "scaleX:1,duration:165.09,ease:\"none\"", 0)
to("#fade", "opacity:0,duration:0.5", 0)
to("#fade", "opacity:1,duration:0.8", 165.6)
to("#watermark", "opacity:0,duration:0.6", 165.6)
to("#progressTrack", "opacity:0,duration:0.6", 165.6)

STORY_JS = "\n".join(js)

STORY_CSS = """
#root { position: absolute; inset: 0; background: #101842; }
@font-face { font-family: 'Hind Siliguri'; src: url('assets/fonts/HindSiliguri-Bold.ttf'); font-weight: 700; }
@font-face { font-family: 'Hind Siliguri'; src: url('assets/fonts/HindSiliguri-Regular.ttf'); font-weight: 400; }
#stage { position: absolute; inset: 0; }
.overlay { position: absolute; left: 0; right: 0; text-align: center; pointer-events: none; }
.pill { display: inline-block; padding: 18px 42px; border-radius: 28px; background: rgba(8,14,34,0.62); color: #fff; font-family: 'Hind Siliguri'; font-weight: 700; }
#titleMain { top: 150px; }
#titleMain .pill { font-size: 84px; }
#titleSub { top: 300px; }
#titleSub .pill { font-size: 40px; font-weight: 400; color: #FFECBE; }
.bubble .pill { background: #fff; color: #784514; font-size: 44px; padding: 20px 44px; }
#bubAzaan { top: 130px; }
#bubBismillah { top: 150px; }
#bubDua { top: 150px; }
.moral { top: 0; }
.moral .pill { font-size: 64px; }
#moral0 { top: 220px; } #moral0 .pill { color: #FFECBE; }
#moral1 { top: 390px; } #moral1 .pill { font-size: 56px; }
#moral2 { top: 520px; } #moral2 .pill { font-size: 56px; }
#moral3 { top: 650px; } #moral3 .pill { font-size: 48px; color: #FFD682; }
#watermark { position: absolute; left: 27px; top: 27px; display: flex; align-items: center; gap: 12px; background: rgba(8,14,34,0.45); border-radius: 24px; padding: 12px 24px; color: #fff; font-family: 'Hind Siliguri'; font-weight: 700; font-size: 34px; }
#watermark .dot { width: 34px; height: 34px; border-radius: 50%; background: #FFC107; }
#progressTrack { position: absolute; left: 0; top: 0; width: 1920px; height: 9px; background: rgba(255,255,255,0.16); }
#progressBar { width: 1920px; height: 9px; background: #FFC107; }
"""

story_html = f"""<template>
<style>{STORY_CSS}</style>
<div id="root" data-composition-id="story" data-width="1920" data-height="1080">
{village_svg()}
<div id="progressTrack" data-layout-ignore><div id="progressBar"></div></div>
<div id="watermark" data-layout-ignore><span class="dot"></span><span>ছোট্ট মহল্লার গল্প</span></div>
<div id="titleMain" class="overlay"><span class="pill">ছোট্ট মহল্লার গল্প</span></div>
<div id="titleSub" class="overlay"><span class="pill">একটি নৈতিক শিক্ষামূলক কার্টুন</span></div>
<div id="bubAzaan" class="overlay bubble"><span class="pill">আসসালাতু খাইরুম মিনান নাওম</span></div>
<div id="bubBismillah" class="overlay bubble"><span class="pill">বিসমিল্লাহ!</span></div>
<div id="bubDua" class="overlay bubble"><span class="pill">আল্লাহুম্মা, আমিন!</span></div>
<div id="moral0" class="overlay moral"><span class="pill">একটাই শিক্ষা</span></div>
<div id="moral1" class="overlay moral"><span class="pill">ভালো কথা, সৎ কাজ</span></div>
<div id="moral2" class="overlay moral"><span class="pill">আর সুন্দর ব্যবহার</span></div>
<div id="moral3" class="overlay moral"><span class="pill">মানুষকে সত্যিকারের বড় করে।</span></div>
</div>
<script>
const tl = gsap.timeline({{ paused: true }});
{STORY_JS}
window.__timelines["story"] = tl;
</script>
</template>
"""

CAP_CSS = """
#root { position: absolute; inset: 0; }
@font-face { font-family: 'Hind Siliguri'; src: url('assets/fonts/HindSiliguri-Bold.ttf'); font-weight: 700; }
@font-face { font-family: 'Hind Siliguri'; src: url('assets/fonts/HindSiliguri-Regular.ttf'); font-weight: 400; }
#capBand { position: absolute; left: 0; top: 894px; width: 1920px; height: 174px; background: rgba(8,14,34,0.82); border-top: 6px solid #FFC107; }
.cap { position: absolute; left: 0; top: 894px; width: 1920px; height: 174px; display: flex; align-items: center; justify-content: center; }
.cap-inner { text-align: center; font-family: 'Hind Siliguri'; }
.cap-text { font-size: 48px; font-weight: 700; color: #fff; line-height: 1.3; }
.cap-en { font-size: 28px; font-weight: 400; color: #FFD682; margin-bottom: 6px; }
"""

cap_parts = ['<template><style>' + CAP_CSS + '</style>']
cap_parts.append('<div id="root" data-composition-id="captions" data-width="1920" data-height="1080" data-layout-allow-caption-zone>')
cap_parts.append('<div id="capBand" data-layout-ignore></div>')
cap_js = []
for i, cap in enumerate(CAPS, 1):
    m = re.match(r"^(\(.*?\))\s*(.*)$", cap["text"])
    en = m.group(1) if m else None
    text = m.group(2) if m else cap["text"]
    dur = round(cap["end"] - cap["start"], 3)
    inner = ""
    if en:
        inner += f'<div class="cap-en">{esc(en)}</div>'
    inner += f'<div class="cap-text">{esc(text)}</div>'
    cap_parts.append(f'<div id="cap{i}" class="clip cap" data-start="{cap["start"]}" data-duration="{dur}" data-track-index="0"><div class="cap-inner" id="cap{i}-in">{inner}</div></div>')
    cap_js.append(f"tl.fromTo(\"#cap{i}-in\",{{opacity:0}},{{opacity:1,duration:0.15}},{cap['start']});")
    cap_js.append(f"tl.to(\"#cap{i}-in\",{{opacity:0,duration:0.12}},{round(cap['end'] - 0.12, 3)});")
cap_parts.append('</div><script>const tl = gsap.timeline({ paused: true });')
cap_parts.append("\n".join(cap_js))
cap_parts.append('window.__timelines["captions"] = tl;</script></template>')
captions_html = "".join(cap_parts)

index_html = """<!doctype html>
<html lang="bn">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1920, height=1080" />
    <script src="assets/gsap.min.js"></script>
    <style>
      * { margin: 0; padding: 0; box-sizing: border-box; }
      html, body { margin: 0; width: 1920px; height: 1080px; overflow: hidden; background: #101842; }
      #root { position: relative; width: 1920px; height: 1080px; }
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="166.5" data-width="1920" data-height="1080">
      <div id="story" data-composition-id="story" data-composition-src="compositions/story.html" data-start="0" data-duration="166.5" data-track-index="1" data-track-kind="graphics" data-width="1920" data-height="1080"></div>
      <div id="captions" data-composition-id="captions" data-composition-src="compositions/captions.html" data-start="0" data-duration="166.5" data-track-index="2" data-track-kind="captions" data-width="1920" data-height="1080"></div>
      <audio id="voiceover" class="clip" data-start="0" data-duration="165.09" data-track-index="3" data-volume="1" src="assets/voiceover.mp3"></audio>
    </div>
    <script>
      window.__timelines["main"] = gsap.timeline({ paused: true });
    </script>
  </body>
</html>
"""

with open(f"{ROOT}/index.html", "w", encoding="utf-8") as f:
    f.write(index_html)
with open(f"{ROOT}/compositions/story.html", "w", encoding="utf-8") as f:
    f.write(story_html)
with open(f"{ROOT}/compositions/captions.html", "w", encoding="utf-8") as f:
    f.write(captions_html)
print("built:", len(js), "story tweens,", len(CAPS), "captions")
