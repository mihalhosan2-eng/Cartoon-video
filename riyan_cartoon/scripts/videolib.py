# -*- coding: utf-8 -*-
"""Flat-vector cartoon characters and backgrounds for the Rian & Trisha short.
Local character coordinates: center x=0, head top y=0, feet y=340."""

SKIN = "#F2C29B"
SKIN_DARK = "#D9A06B"
HAIR = "#212121"
MOUTH = "#8E3B12"

FONT_FACE = """
@font-face { font-family: 'Hind Siliguri'; font-style: normal; font-weight: 400; src: url('assets/fonts/hind-siliguri-bengali-400-normal.woff2') format('woff2'); unicode-range: U+0980-09FE, U+200C-200D, U+20B9, U+25CC, U+A8F1; }
@font-face { font-family: 'Hind Siliguri'; font-style: normal; font-weight: 600; src: url('assets/fonts/hind-siliguri-bengali-600-normal.woff2') format('woff2'); unicode-range: U+0980-09FE, U+200C-200D, U+20B9, U+25CC, U+A8F1; }
@font-face { font-family: 'Hind Siliguri'; font-style: normal; font-weight: 700; src: url('assets/fonts/hind-siliguri-bengali-700-normal.woff2') format('woff2'); unicode-range: U+0980-09FE, U+200C-200D, U+20B9, U+25CC, U+A8F1; }
@font-face { font-family: 'Hind Siliguri'; font-style: normal; font-weight: 400; src: url('assets/fonts/hind-siliguri-latin-400-normal.woff2') format('woff2'); unicode-range: U+0000-00FF, U+2000-206F, U+20AC; }
@font-face { font-family: 'Hind Siliguri'; font-style: normal; font-weight: 600; src: url('assets/fonts/hind-siliguri-latin-600-normal.woff2') format('woff2'); unicode-range: U+0000-00FF, U+2000-206F, U+20AC; }
@font-face { font-family: 'Hind Siliguri'; font-style: normal; font-weight: 700; src: url('assets/fonts/hind-siliguri-latin-700-normal.woff2') format('woff2'); unicode-range: U+0000-00FF, U+2000-206F, U+20AC; }
"""

BASE_CSS = """
* { margin: 0; padding: 0; box-sizing: border-box; }
#root { position: absolute; inset: 0; overflow: hidden; font-family: 'Hind Siliguri', sans-serif; }
svg { position: absolute; inset: 0; width: 1080px; height: 1920px; }
.chip { position: absolute; left: 120px; width: 768px; text-align: center; }
.chip .chip-in { display: inline-block; background: #00796B; color: #FFFFFF; font-weight: 700;
  font-size: 42px; padding: 14px 36px; border-radius: 40px; box-shadow: 0 6px 0 rgba(0,0,0,0.18); }
.big-title { position: absolute; left: 120px; width: 768px; text-align: center; }
.big-title .bt-in { display: inline-block; color: #FFFFFF; font-weight: 700; font-size: 84px;
  line-height: 1.2; text-shadow: 0 4px 0 rgba(0,0,0,0.25); }
.lesson { position: absolute; left: 120px; width: 768px; text-align: center; }
.lesson .ls-in { display: inline-block; background: #FDD835; color: #4E342E; font-weight: 700;
  font-size: 52px; padding: 18px 40px; border-radius: 28px; box-shadow: 0 8px 0 rgba(0,0,0,0.18); }
"""


def esc(t):
    return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def eyes(pid, cy=84, dx=22):
    return f"""
    <g id="{pid}-eyes">
      <ellipse cx="{-dx}" cy="{cy}" rx="11" ry="13" fill="#FFFFFF"/>
      <ellipse cx="{dx}" cy="{cy}" rx="11" ry="13" fill="#FFFFFF"/>
      <circle cx="{-dx+2}" cy="{cy+2}" r="5" fill="#212121"/>
      <circle cx="{dx+2}" cy="{cy+2}" r="5" fill="#212121"/>
    </g>
    <path d="M {-dx-12} {cy-22} Q {-dx} {cy-30} {-dx+12} {cy-22}" stroke="{HAIR}" stroke-width="6" fill="none" stroke-linecap="round"/>
    <path d="M {dx-12} {cy-22} Q {dx} {cy-30} {dx+12} {cy-22}" stroke="{HAIR}" stroke-width="6" fill="none" stroke-linecap="round"/>"""


def mouth(pid, cy=118):
    return f"""
    <g id="{pid}-mouth">
      <path id="{pid}-smile" d="M -16 {cy} Q 0 {cy+14} 16 {cy}" stroke="{MOUTH}" stroke-width="5" fill="none" stroke-linecap="round"/>
      <ellipse id="{pid}-open" cx="0" cy="{cy+6}" rx="12" ry="9" fill="#7B1F1F" opacity="0"/>
    </g>"""


def arm(pid, side, shirt, skin=SKIN, sleeve=True):
    x = -63 if side == "L" else 63
    sleeve_fill = shirt if sleeve else skin
    return f"""
    <g id="{pid}-arm{side}" transform="translate({x},170)">
      <rect x="-13" y="0" width="26" height="72" rx="13" fill="{sleeve_fill}"/>
      <circle cx="0" cy="72" r="12" fill="{sleeve_fill}"/>
      <rect x="-11" y="52" width="22" height="34" rx="11" fill="{skin}"/>
      <circle cx="0" cy="86" r="16" fill="{skin}"/>
    </g>"""


def character(pid, kind, x, y, s=1.0, flip=False):
    """Returns SVG group. kind: rian, trisha, grandpa, shopkeeper, mother, father."""
    cfg = {
        "rian":      dict(shirt="#5C6BC0", pants="#37474F", hair=HAIR),
        "trisha":    dict(shirt="#FDD835", pants=SKIN, hair=HAIR),
        "grandpa":   dict(shirt="#C62828", pants="#4E342E", hair="#BDBDBD"),
        "shopkeeper":dict(shirt="#388E3C", pants="#4E342E", hair=HAIR),
        "mother":    dict(shirt="#00897B", pants="#4E342E", hair=HAIR),
        "father":    dict(shirt="#6D4C41", pants="#37474F", hair=HAIR),
    }[kind]
    shirt, pants, hair = cfg["shirt"], cfg["pants"], cfg["hair"]
    flip_t = " scale(-1,1)" if flip else ""
    p = []
    p.append(f'<g id="{pid}-pos" transform="translate({x},{y}) scale({s}){flip_t}">')
    p.append(f'<g id="{pid}-bob">')
    # legs + shoes
    if kind == "trisha":
        p.append(f'<rect x="-36" y="252" width="26" height="76" rx="12" fill="{SKIN}"/>')
        p.append(f'<rect x="10" y="252" width="26" height="76" rx="12" fill="{SKIN}"/>')
        p.append(f'<ellipse cx="-23" cy="334" rx="20" ry="10" fill="#C62828"/>')
        p.append(f'<ellipse cx="23" cy="334" rx="20" ry="10" fill="#C62828"/>')
    else:
        p.append(f'<rect x="-38" y="252" width="30" height="76" rx="13" fill="{pants}"/>')
        p.append(f'<rect x="8" y="252" width="30" height="76" rx="13" fill="{pants}"/>')
        p.append(f'<ellipse cx="-23" cy="334" rx="21" ry="10" fill="#212121"/>')
        p.append(f'<ellipse cx="23" cy="334" rx="21" ry="10" fill="#212121"/>')
    # body
    if kind == "trisha":
        p.append(f'<path d="M -48 150 L 48 150 L 72 262 L -72 262 Z" fill="{shirt}"/>')
        p.append(f'<circle cx="0" cy="152" r="10" fill="#F57F17"/>')
    else:
        p.append(f'<rect x="-50" y="150" width="100" height="112" rx="34" fill="{shirt}"/>')
    if kind == "grandpa":
        # checked shirt pattern
        for gx in (-30, 0, 30):
            p.append(f'<rect x="{gx-4}" y="152" width="8" height="108" fill="#8E1B1B" opacity="0.55"/>')
        for gy in (180, 212, 244):
            p.append(f'<rect x="-48" y="{gy}" width="96" height="8" fill="#8E1B1B" opacity="0.55"/>')
    if kind == "shopkeeper":
        p.append(f'<rect x="-50" y="196" width="100" height="10" fill="#1B5E20" opacity="0.6"/>')
    # arms
    bare = kind == "trisha"
    p.append(arm(pid, "L", shirt, sleeve=not bare))
    p.append(arm(pid, "R", shirt, sleeve=not bare))
    # head
    p.append(f'<g id="{pid}-head">')
    p.append(f'<rect x="-14" y="126" width="28" height="34" rx="10" fill="{SKIN}"/>')
    if kind == "mother":
        p.append(f'<ellipse cx="0" cy="82" rx="76" ry="86" fill="#00897B"/>')
        p.append(f'<circle cx="0" cy="88" r="54" fill="{SKIN}"/>')
        p.append(f'<path d="M -54 88 A 54 54 0 0 1 54 88 L 54 66 Q 0 22 -54 66 Z" fill="#00897B"/>')
        p.append(f'<path d="M -54 92 Q -66 140 -30 152 L -30 128 Q -44 118 -40 92 Z" fill="#00897B"/>')
        p.append(f'<path d="M 54 92 Q 66 140 30 152 L 30 128 Q 44 118 40 92 Z" fill="#00897B"/>')
    else:
        p.append(f'<circle cx="0" cy="70" r="62" fill="{hair}"/>')
        p.append(f'<circle cx="0" cy="86" r="56" fill="{SKIN}"/>')
        p.append(f'<circle cx="-58" cy="92" r="12" fill="{SKIN}"/>')
        p.append(f'<circle cx="58" cy="92" r="12" fill="{SKIN}"/>')
        if kind == "trisha":
            p.append(f'<circle cx="-64" cy="52" r="22" fill="{hair}"/>')
            p.append(f'<circle cx="64" cy="52" r="22" fill="{hair}"/>')
            p.append(f'<circle cx="-64" cy="52" r="8" fill="#E53935"/>')
            p.append(f'<circle cx="64" cy="52" r="8" fill="#E53935"/>')
        if kind == "grandpa":
            # beard + moustache
            p.append(f'<path d="M -46 104 Q -44 152 0 154 Q 44 152 46 104 Q 26 128 0 128 Q -26 128 -46 104 Z" fill="#E0E0E0"/>')
            p.append(f'<ellipse cx="-14" cy="110" rx="14" ry="7" fill="#BDBDBD"/>')
            p.append(f'<ellipse cx="14" cy="110" rx="14" ry="7" fill="#BDBDBD"/>')
        if kind == "father":
            p.append(f'<ellipse cx="0" cy="24" rx="48" ry="20" fill="#FFFCF0" stroke="#E0E0E0" stroke-width="3"/>')
        if kind == "shopkeeper":
            p.append(f'<path d="M -50 56 Q 0 6 50 56 L 50 44 Q 0 -6 -50 44 Z" fill="#2E7D32"/>')
            p.append(f'<ellipse cx="-14" cy="110" rx="14" ry="7" fill="{HAIR}"/>')
            p.append(f'<ellipse cx="14" cy="110" rx="14" ry="7" fill="#212121"/>')
    p.append(eyes(pid))
    # nose
    p.append(f'<path d="M 0 92 Q 7 102 -2 105" stroke="{SKIN_DARK}" stroke-width="4" fill="none" stroke-linecap="round"/>')
    p.append(mouth(pid))
    p.append('</g>')  # head
    p.append('</g></g>')  # bob, pos
    return "\n".join(p)


def ball(pid, x, y, r=34):
    return f"""
    <g id="{pid}-pos" transform="translate({x},{y})">
      <g id="{pid}-bob">
        <circle r="{r}" fill="#EF6C00"/>
        <path d="M 0 {-r} A {r} {r} 0 0 1 0 {r} A {r*0.55} {r} 0 0 0 0 {-r} Z" fill="#FFFFFF"/>
        <circle r="{r}" fill="none" stroke="#BF360C" stroke-width="4"/>
      </g>
    </g>"""


def wallet(pid, x, y, s=1.0):
    return f"""
    <g id="{pid}-pos" transform="translate({x},{y}) scale({s})">
      <g id="{pid}-bob">
        <rect x="-46" y="-32" width="92" height="64" rx="14" fill="#6D4C41"/>
        <rect x="-46" y="-32" width="92" height="20" rx="10" fill="#8D6E63"/>
        <rect x="22" y="-10" width="30" height="22" rx="6" fill="#FFD54F"/>
        <circle cx="-24" cy="0" r="6" fill="#FFD54F"/>
      </g>
    </g>"""


def tree(pid, x, y, s=1.0, shake=False):
    sid = f' id="{pid}-shake"' if shake else ""
    return f"""
    <g id="{pid}-pos" transform="translate({x},{y}) scale({s})">
      <rect x="-26" y="-160" width="52" height="170" rx="18" fill="#8D6E63"/>
      <path d="M 0 -120 L 90 -190" stroke="#8D6E63" stroke-width="22" stroke-linecap="round"/>
      <g{sid}>
        <circle cx="-70" cy="-210" r="80" fill="#66BB6A"/>
        <circle cx="60" cy="-230" r="90" fill="#43A047"/>
        <circle cx="0" cy="-290" r="85" fill="#66BB6A"/>
        <circle cx="110" cy="-160" r="60" fill="#43A047"/>
        <circle cx="-100" cy="-140" r="55" fill="#43A047"/>
      </g>
    </g>"""


def house(pid, x, y, s=1.0, wall="#FFCC80", roof="#E64A19"):
    return f"""
    <g transform="translate({x},{y}) scale({s})">
      <rect x="-90" y="-150" width="180" height="150" fill="{wall}"/>
      <path d="M -110 -150 L 0 -230 L 110 -150 Z" fill="{roof}"/>
      <rect x="-24" y="-80" width="48" height="80" rx="6" fill="#6D4C41"/>
      <rect x="-70" y="-120" width="34" height="34" rx="4" fill="#BBDEFB"/>
      <rect x="36" y="-120" width="34" height="34" rx="4" fill="#BBDEFB"/>
    </g>"""


def cloud(pid, x, y, s=1.0, opacity=0.9):
    return f"""
    <g id="{pid}" transform="translate({x},{y}) scale({s})" opacity="{opacity}">
      <ellipse cx="0" cy="0" rx="70" ry="30" fill="#FFFFFF"/>
      <circle cx="-30" cy="-18" r="28" fill="#FFFFFF"/>
      <circle cx="20" cy="-24" r="34" fill="#FFFFFF"/>
    </g>"""


def stars(pid, n=14, seed=7, ymax=900):
    import random
    rnd = random.Random(seed)
    out = []
    for i in range(n):
        x = rnd.randint(40, 1040)
        y = rnd.randint(60, ymax)
        r = rnd.choice([4, 5, 6, 8])
        out.append(f'<circle id="{pid}-star{i}" cx="{x}" cy="{y}" r="{r}" fill="#FFF59D"/>')
    return "\n".join(out)


def scene_html(scene_id, body_svg, overlay_html, script, extra_css="", width=1080, height=1920):
    return f"""<template>
  <style>{FONT_FACE}{BASE_CSS}{extra_css}</style>
  <div id="root" data-composition-id="{scene_id}" data-width="{width}" data-height="{height}">
    <svg viewBox="0 0 1080 1920" preserveAspectRatio="xMidYMid slice">
      {body_svg}
    </svg>
    {overlay_html}
  </div>
  <script>
    {script}
  </script>
</template>"""
