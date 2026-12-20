# -*- coding: utf-8 -*-
"""Builds the HyperFrames project for 'Rian o Trishar ek bikal' (1080x1920, 30fps).
Character local coords: head top y=0, feet y=340. Ground line y=1020, so
placement y = 1020 - 340*scale puts the feet on the ground.
Loops use tl.to() (seek-safe, no fromTo baseline warnings); one-off entrances
keep fromTo with an opacity:0 baseline."""
import os
import random
import re
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from videolib import (FONT_FACE, BASE_CSS, character, ball, wallet, tree, house,
                      cloud, stars, scene_html, esc)

PROJ = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
DURATION = 165.12
GROUND = 1150

def gy(scale):
    return round(GROUND - 340 * scale, 1)

# ---------------------------------------------------------------- SRT parsing
def parse_srt(path):
    raw = open(path, encoding="utf-8").read().strip()
    cues = []
    for block in re.split(r"\n\s*\n", raw):
        lines = block.strip().splitlines()
        m = re.match(r"(\d+):(\d+):(\d+),(\d+)\s*-->\s*(\d+):(\d+):(\d+),(\d+)", lines[1])
        h1, m1, s1, ms1, h2, m2, s2, ms2 = map(int, m.groups())
        start = h1 * 3600 + m1 * 60 + s1 + ms1 / 1000
        end = h2 * 3600 + m2 * 60 + s2 + ms2 / 1000
        text = " ".join(lines[2:]).strip()
        text = re.sub(r"^\([^)]*\)\s*", "", text)  # drop the TTS ad at cue 1
        cues.append({"start": start, "end": end, "text": text})
    return cues

CUES = parse_srt(f"{PROJ}/assets/story.srt")

JS = """
const tl = gsap.timeline({paused: true});
const POP = (sel,t,d=0.35)=>tl.fromTo(sel,{opacity:0,scale:0.5,y:30},{opacity:1,scale:1,y:0,duration:d,ease:"back.out(1.8)"},t);
const HID = (sel,t)=>tl.to(sel,{opacity:0,duration:0.01},t);
const BOBY = (sel,t0,t1,amp=12,period=1.8)=>{for(let t=t0;t+period<=t1;t+=period){tl.to(sel,{y:-amp,duration:period/2,ease:"sine.inOut"},t);tl.to(sel,{y:0,duration:period/2,ease:"sine.inOut"},t+period/2);}};
const BLINK = (sel,times)=>{times.forEach(t=>{tl.to(sel,{scaleY:0.08,duration:0.07,transformOrigin:"50% 50%",ease:"power1.in"},t);tl.to(sel,{scaleY:1,duration:0.1,transformOrigin:"50% 50%",ease:"power1.out"},t+0.07);});};
const TALK = (open,t0,t1)=>{for(let t=t0;t<t1-0.15;t+=0.5){tl.to(open,{opacity:1,duration:0.08},t);tl.to(open,{opacity:0,duration:0.08},t+0.25);}};
const ROTA = (sel,t,rot,d=0.4,origin="50% 0%")=>tl.to(sel,{rotation:rot,duration:d,ease:"power2.out",transformOrigin:origin},t);
const ROTB = (sel,t,rot,d=0.4,origin="50% 0%")=>tl.to(sel,{rotation:0,duration:d,ease:"power2.inOut",transformOrigin:origin},t);
const XTO = (sel,t,x,d=0.6)=>tl.to(sel,{x:x,duration:d,ease:"power2.inOut"},t);
"""

def chip(cid, text, top):
    return f'<div id="{cid}" class="chip" style="top:{top}px"><div class="chip-in">{esc(text)}</div></div>'

def lesson(lid, text, top):
    return f'<div id="{lid}" class="lesson" style="top:{top}px"><div class="ls-in">{esc(text)}</div></div>'

def blinks(pid, dur, seed=3):
    rnd = random.Random(seed)
    times = []
    t = 1.2 + rnd.random()
    while t < dur - 0.4:
        times.append(round(t, 2))
        t += 2.2 + rnd.random() * 2.5
    return f'BLINK("#{pid}-eyes", {times});'

def bob(pid, dur, amp=10):
    return f'BOBY("#{pid}-bob", 0, {dur}, {amp});'

def twinkle(pid, n, dur):
    out = []
    for i in range(n):
        t = 0.4 + (i % 5) * 0.37
        while t < dur - 1.4:
            out.append(f'tl.to("#{pid}-star{i}",{{opacity:0.3,duration:0.7,ease:"sine.inOut"}},{t:.2f});')
            out.append(f'tl.to("#{pid}-star{i}",{{opacity:1,duration:0.7,ease:"sine.inOut"}},{t+0.7:.2f});')
            t += 2.6 + (i % 3) * 0.4
    return "\n".join(out)

# ---------------------------------------------------------------- backgrounds
def fg_decor(night=False):
    """Foreground flowers and grass tufts filling the lower decoration zone."""
    rnd = random.Random(42 if not night else 43)
    petal = "#F48FB1" if not night else "#90CAF9"
    center = "#FFD54F" if not night else "#FFF59D"
    grass = "#7CB342" if not night else "#3E6B45"
    out = []
    for i in range(7):
        x = rnd.randint(60, 1020)
        y = rnd.randint(1320, 1780)
        s = rnd.uniform(0.8, 1.3)
        out.append(f'<g transform="translate({x},{y}) scale({s:.2f})">'
                   f'<line x1="0" y1="0" x2="0" y2="46" stroke="#558B2F" stroke-width="6"/>'
                   f'<circle cx="0" cy="-12" r="11" fill="{petal}"/>'
                   f'<circle cx="-12" cy="0" r="11" fill="{petal}"/>'
                   f'<circle cx="12" cy="0" r="11" fill="{petal}"/>'
                   f'<circle cx="0" cy="12" r="11" fill="{petal}"/>'
                   f'<circle cx="0" cy="0" r="8" fill="{center}"/></g>')
    for i in range(10):
        x = rnd.randint(30, 1050)
        y = rnd.randint(1260, 1850)
        out.append(f'<path d="M {x} {y} q 6 -26 14 -34 q -2 22 2 34 q 8 -20 18 -26 q -8 20 -10 26 Z" fill="{grass}"/>')
    return "\n".join(out)

def bgs_evening():
    return f"""
    <rect x="0" y="0" width="1080" height="1920" fill="#FFE0B2"/>
    <circle cx="850" cy="560" r="95" fill="#FFB74D"/>
    <circle cx="850" cy="560" r="120" fill="#FFB74D" opacity="0.35"/>
    {cloud("cl1", 220, 480, 1.1)}{cloud("cl2", 620, 380, 0.8, 0.7)}
    <rect x="0" y="{GROUND}" width="1080" height="{1920 - GROUND}" fill="#8BC34A"/>
    <rect x="0" y="{GROUND}" width="1080" height="26" fill="#7CB342"/>
    {house("h1", 160, GROUND, 0.85)}
    {house("h2", 430, GROUND, 0.7, "#FFE0B2", "#BF360C")}
    {house("h3", 690, GROUND, 0.8, "#FFCC80", "#D84315")}
    {fg_decor()}
    """

def bgs_night():
    return f"""
    <rect x="0" y="0" width="1080" height="1920" fill="#1A237E"/>
    {stars("nst", 16, seed=11, ymax=820)}
    <circle cx="850" cy="400" r="70" fill="#FFF59D"/>
    <circle cx="825" cy="380" r="14" fill="#F0E68C"/>
    <circle cx="875" cy="425" r="10" fill="#F0E68C"/>
    <rect x="0" y="{GROUND}" width="1080" height="{1920 - GROUND}" fill="#2E4A32"/>
    <rect x="0" y="{GROUND}" width="1080" height="26" fill="#27402B"/>
    {house("h1", 160, GROUND, 0.85, "#283593", "#1A237E")}
    {house("h3", 690, GROUND, 0.8, "#283593", "#1A237E")}
    <rect x="90" y="1030" width="34" height="34" rx="4" fill="#FFD54F"/>
    <rect x="620" y="1030" width="34" height="34" rx="4" fill="#FFD54F"/>
    {fg_decor(night=True)}
    """

def shop_front():
    parts = ['<g><rect x="700" y="700" width="380" height="450" fill="#FFCC80"/>',
             '<path d="M 680 700 L 1080 700 L 1080 790 L 680 790 Z" fill="#E53935"/>']
    for i in range(6):
        parts.append(f'<rect x="{690+i*70}" y="700" width="34" height="90" fill="#FFFFFF"/>')
    parts.append('</g>')
    return "\n".join(parts)

# ---------------------------------------------------------------- scenes
SCENES = []

def add_scene(sid, start, end, svg, overlays, script):
    SCENES.append((sid, start, end, scene_html(sid, svg, overlays, JS + script)))

# ---- S1 intro 0 - 9.26
dur = 9.26
svg = bgs_evening() + tree("tree", 880, GROUND, 1.0)
svg += character("rian", "rian", 300, gy(1.5), 1.5)
svg += character("trisha", "trisha", 720, gy(1.4), 1.4)
svg += ball("ball", 510, 880, 38)
ov = chip("s1-hook", "আসসালামু আলাইকুম!", 320) + lesson("s1-title", "রিয়ান ও তৃষার এক বিকেল", 450)
script = f"""
POP("#s1-hook .chip-in", 0.15, 0.5);
POP("#s1-title .ls-in", 1.1, 0.5);
tl.fromTo("#rian-bob", {{x:-360, opacity:0}}, {{x:0, opacity:1, duration:1.1, ease:"power3.out"}}, 0.1);
tl.fromTo("#trisha-bob", {{x:360, opacity:0}}, {{x:0, opacity:1, duration:1.1, ease:"power3.out"}}, 0.35);
{bob("rian", dur)}{bob("trisha", dur, 8)}
{blinks("rian", dur, 3)}{blinks("trisha", dur, 5)}
for(let t=0.6;t<{dur};t+=1.1){{tl.to("#ball-bob",{{y:-70,rotation:180,duration:0.55,ease:"sine.out"}},t);tl.to("#ball-bob",{{y:0,rotation:360,duration:0.55,ease:"sine.in"}},t+0.55);}}
TALK("#rian-open", 0.1, 2.3); TALK("#trisha-open", 2.4, 4.5); TALK("#rian-open", 4.6, 8.8);
ROTA("#trisha-armR", 2.6, -140, 0.4); ROTB("#trisha-armR", 3.4, -140, 0.4);
window.__timelines["s1"] = tl;
"""
add_scene("s1", 0.0, 9.26, svg, ov, script)

# ---- S2 ball in tree 9.26 - 20.262
s = 9.26
dur = round(20.262 - s, 3)
svg = bgs_evening() + tree("tree", 800, GROUND, 1.25)
svg += ball("ball", 905, 760, 36)
svg += character("rian", "rian", 280, gy(1.35), 1.35)
svg += character("trisha", "trisha", 560, gy(1.2), 1.2)
svg += character("grandpa", "grandpa", 940, gy(1.4), 1.4)
ov = chip("s2-chip", "গাছের ডালে বল!", 300)
script = f"""
POP("#s2-chip .chip-in", 0.2, 0.45);
tl.fromTo("#grandpa-bob", {{x:420, opacity:0}}, {{x:0, opacity:1, duration:0.9, ease:"power3.out"}}, 8.1);
{bob("rian", dur)}{bob("trisha", dur, 8)}{bob("grandpa", dur, 7)}
{blinks("rian", dur, 7)}{blinks("trisha", dur, 9)}{blinks("grandpa", dur, 11)}
ROTA("#rian-head", 0.4, -16, 0.5, "50% 90%"); ROTA("#rian-armR", 0.6, -155, 0.5);
TALK("#rian-open", 0.3, 6.0);
for(let t=6.2;t<8.0;t+=0.4){{tl.to("#trisha-armL",{{rotation:-32,duration:0.16,transformOrigin:"50% 0%",ease:"power1.inOut"}},t);tl.to("#trisha-armR",{{rotation:32,duration:0.16,transformOrigin:"50% 0%",ease:"power1.inOut"}},t);tl.to("#trisha-armL",{{rotation:0,duration:0.16,transformOrigin:"50% 0%"}},t+0.2);tl.to("#trisha-armR",{{rotation:0,duration:0.16,transformOrigin:"50% 0%"}},t+0.2);}}
TALK("#trisha-open", 6.2, 8.0);
ROTA("#grandpa-armR", 8.6, -120, 0.5);
window.__timelines["s2"] = tl;
"""
add_scene("s2", s, 20.262, svg, ov, script)

# ---- S3 grandpa shakes branch 20.262 - 33.722
s = 20.262
dur = round(33.722 - s, 3)
svg = bgs_evening() + tree("tree", 800, GROUND, 1.25, shake=True)
svg += ball("ball", 905, 760, 36)
svg += character("rian", "rian", 250, gy(1.35), 1.35)
svg += character("trisha", "trisha", 500, gy(1.15), 1.15)
svg += character("grandpa", "grandpa", 700, gy(1.4), 1.4)
svg += '<g id="stick" transform="translate(848,808) rotate(-35)"><rect x="-8" y="-150" width="16" height="180" rx="8" fill="#8D6E63"/></g>'
ov = chip("s3-chip", "দাদাভাইয়ের সমাধান", 300)
script = f"""
POP("#s3-chip .chip-in", 0.2, 0.45);
BOBY("#rian-bob", 0, 11.4, 8); {bob("trisha", dur, 8)}{bob("grandpa", dur, 6)}
{blinks("rian", dur, 13)}{blinks("trisha", dur, 15)}{blinks("grandpa", dur, 17)}
ROTA("#grandpa-armR", 0.4, -150, 0.5);
for(let t=4.0;t<8.2;t+=0.5){{tl.to("#tree-shake",{{rotation:3,duration:0.25,transformOrigin:"50% 100%",ease:"sine.inOut"}},t);tl.to("#tree-shake",{{rotation:-3,duration:0.25,transformOrigin:"50% 100%",ease:"sine.inOut"}},t+0.25);}}
TALK("#grandpa-open", 0.2, 7.8);
tl.to("#ball-bob", {{y:330, duration:0.75, ease:"power2.in"}}, 9.3);
tl.to("#ball-bob", {{y:270, duration:0.28, ease:"power1.out"}}, 10.05);
tl.to("#ball-bob", {{y:330, duration:0.25, ease:"power1.in"}}, 10.33);
TALK("#rian-open", 11.4, 13.4);
tl.to("#rian-bob", {{y:-70, duration:0.3, ease:"power2.out"}}, 11.45);
tl.to("#rian-bob", {{y:0, duration:0.35, ease:"bounce.out"}}, 11.75);
ROTA("#rian-armL", 11.45, 150, 0.3); ROTA("#rian-armR", 11.45, -150, 0.3);
ROTB("#rian-armL", 12.6, 150, 0.4); ROTB("#rian-armR", 12.6, -150, 0.4);
window.__timelines["s3"] = tl;
"""
add_scene("s3", s, 33.722, svg, ov, script)

# ---- S4 sabr & shukriya 33.722 - 45.084
s = 33.722
dur = round(45.084 - s, 3)
svg = bgs_evening() + tree("tree", 900, GROUND, 1.0)
svg += character("rian", "rian", 360, gy(1.4), 1.4)
svg += character("grandpa", "grandpa", 620, gy(1.4), 1.4)
svg += ball("ball", 170, 1090, 36)
ov = lesson("s4-l1", "সবর + শুকরিয়া", 330) + lesson("s4-l2", "আগে আল্লাহকে ধন্যবাদ দে", 480)
script = f"""
{bob("rian", dur, 8)}{bob("grandpa", dur, 6)}
{blinks("rian", dur, 19)}{blinks("grandpa", dur, 21)}
POP("#s4-l1 .ls-in", 6.18, 0.5); POP("#s4-l2 .ls-in", 9.48, 0.5);
ROTA("#rian-armL", 0.4, -55, 0.4); ROTA("#rian-armR", 0.4, 55, 0.4);
TALK("#rian-open", 0.1, 5.8); TALK("#grandpa-open", 6.2, 11.2);
tl.to("#ball-bob", {{y:-24, duration:0.6, ease:"sine.inOut"}}, 0.4);
tl.to("#ball-bob", {{y:0, duration:0.6, ease:"sine.inOut"}}, 1.0);
ROTA("#grandpa-armL", 9.9, 115, 0.5);
tl.to("#grandpa-armL", {{rotation:95, duration:0.3, transformOrigin:"50% 0%", ease:"sine.inOut"}}, 10.4);
tl.to("#grandpa-armL", {{rotation:115, duration:0.3, transformOrigin:"50% 0%", ease:"sine.inOut"}}, 10.7);
window.__timelines["s4"] = tl;
"""
add_scene("s4", s, 45.084, svg, ov, script)

# ---- S5 wallet found 45.084 - 58.484
s = 45.084
dur = round(58.484 - s, 3)
svg = bgs_evening() + shop_front()
svg += wallet("wallet", 800, 1115, 1.1)
svg += character("rian", "rian", 280, gy(1.35), 1.35)
svg += character("trisha", "trisha", 540, gy(1.2), 1.2)
svg += ball("ball", 410, 1000, 34)
svg += """
<g id="ice-pos" transform="translate(700,560)"><g id="ice-bob" opacity="0">
  <path d="M -34 0 L 34 0 L 0 110 Z" fill="#FFB74D"/>
  <path d="M -30 18 L 26 60 M -18 6 L 34 42 M -34 40 L 6 84" stroke="#F57F17" stroke-width="6"/>
  <circle cx="-20" cy="-16" r="26" fill="#F48FB1"/>
  <circle cx="20" cy="-16" r="26" fill="#FFF59D"/>
  <circle cx="0" cy="-44" r="26" fill="#F48FB1"/>
  <circle cx="0" cy="-74" r="9" fill="#C62828"/>
</g></g>"""
ov = chip("s5-chip", "পড়ে পাওয়া মানিব্যাগ", 300)
script = f"""
POP("#s5-chip .chip-in", 0.2, 0.45);
tl.fromTo("#rian-bob", {{x:-420}}, {{x:0, duration:1.6, ease:"power2.out"}}, 0);
tl.fromTo("#trisha-bob", {{x:-420}}, {{x:0, duration:1.6, ease:"power2.out"}}, 0.15);
tl.fromTo("#ball-bob", {{x:-420}}, {{x:0, duration:1.6, ease:"power2.out"}}, 0);
{bob("rian", dur, 8)}
BOBY("#trisha-bob", 0, 7.4, 8); BOBY("#trisha-bob", 8.2, {dur}, 8);
{blinks("rian", dur, 23)}{blinks("trisha", dur, 25)}
for(let t=0.8;t<2.4;t+=0.55){{tl.to("#ball-bob",{{y:-50,duration:0.27,ease:"sine.out"}},t);tl.to("#ball-bob",{{y:0,duration:0.28,ease:"sine.in"}},t+0.27);}}
TALK("#trisha-open", 2.8, 7.2);
tl.to("#wallet-bob", {{scale:1.25, duration:0.35, transformOrigin:"50% 50%", ease:"sine.inOut"}}, 2.9);
tl.to("#wallet-bob", {{scale:1, duration:0.35, transformOrigin:"50% 50%", ease:"sine.inOut"}}, 3.25);
tl.to("#wallet-bob", {{scale:1.25, duration:0.35, transformOrigin:"50% 50%", ease:"sine.inOut"}}, 3.7);
tl.to("#wallet-bob", {{scale:1, duration:0.35, transformOrigin:"50% 50%", ease:"sine.inOut"}}, 4.05);
tl.to("#trisha-bob", {{y:-60, duration:0.3, ease:"power2.out"}}, 7.4);
tl.to("#trisha-bob", {{y:0, duration:0.4, ease:"bounce.out"}}, 7.7);
tl.fromTo("#ice-bob", {{opacity:0, scale:0.4}}, {{opacity:1, scale:1, duration:0.45, transformOrigin:"50% 50%", ease:"back.out(1.8)"}}, 12.38);
TALK("#trisha-open", 11.4, 13.4);
window.__timelines["s5"] = tl;
"""
add_scene("s5", s, 58.484, svg, ov, script)

# ---- S6 amanaat 58.484 - 64.784
s = 58.484
dur = round(64.784 - s, 3)
svg = bgs_evening() + shop_front()
svg += wallet("wallet", 830, 1115, 1.1)
svg += character("rian", "rian", 330, gy(1.4), 1.4)
svg += character("trisha", "trisha", 650, gy(1.2), 1.2)
ov = lesson("s6-l1", "আমানত খেয়ানত বড় গুনাহ", 330) + chip("s6-chip", "চাচাকে দিয়ে আসি", 500)
script = f"""
{bob("rian", dur, 6)}{bob("trisha", dur, 6)}
{blinks("rian", dur, 27)}{blinks("trisha", dur, 29)}
for(let t=0.2;t<1.6;t+=0.35){{tl.to("#rian-head",{{rotation:9,duration:0.17,transformOrigin:"50% 90%",ease:"sine.inOut"}},t);tl.to("#rian-head",{{rotation:-9,duration:0.18,transformOrigin:"50% 90%",ease:"sine.inOut"}},t+0.17);}}
ROTA("#rian-armR", 0.3, -150, 0.35); ROTB("#rian-armR", 1.8, -150, 0.35);
POP("#s6-l1 .ls-in", 2.94, 0.5); POP("#s6-chip .chip-in", 4.42, 0.45);
TALK("#rian-open", 0.1, 2.8); TALK("#rian-open", 4.5, 6.2);
XTO("#wallet-bob", 4.5, 130, 1.6);
tl.to("#rian-bob", {{x:120, duration:1.8, ease:"power1.inOut"}}, 4.5);
tl.to("#trisha-bob", {{x:120, duration:1.8, ease:"power1.inOut"}}, 4.5);
window.__timelines["s6"] = tl;
"""
add_scene("s6", s, 64.784, svg, ov, script)

# ---- S7 shopkeeper 64.784 - 91.507
s = 64.784
dur = round(91.507 - s, 3)
svg = """
<rect x="0" y="0" width="1080" height="1920" fill="#FFECB3"/>
<rect x="0" y="1150" width="1080" height="770" fill="#A1887F"/>
<line x1="0" y1="1250" x2="1080" y2="1250" stroke="#8D7468" stroke-width="5"/>
<line x1="0" y1="1380" x2="1080" y2="1380" stroke="#8D7468" stroke-width="5"/>
<line x1="0" y1="1510" x2="1080" y2="1510" stroke="#8D7468" stroke-width="5"/>
<line x1="0" y1="1640" x2="1080" y2="1640" stroke="#8D7468" stroke-width="5"/>
<line x1="0" y1="1770" x2="1080" y2="1770" stroke="#8D7468" stroke-width="5"/>
<line x1="0" y1="1900" x2="1080" y2="1900" stroke="#8D7468" stroke-width="5"/>
<rect x="60" y="480" width="960" height="300" rx="18" fill="#8D6E63"/>
<rect x="80" y="500" width="920" height="260" rx="10" fill="#D7CCC8"/>
<circle cx="200" cy="580" r="34" fill="#E53935"/><circle cx="320" cy="580" r="34" fill="#FDD835"/>
<circle cx="440" cy="580" r="34" fill="#43A047"/><circle cx="560" cy="580" r="34" fill="#1E88E5"/>
<rect x="140" y="650" width="80" height="80" rx="10" fill="#FFB74D"/>
<rect x="260" y="650" width="80" height="80" rx="10" fill="#F48FB1"/>
<rect x="380" y="650" width="80" height="80" rx="10" fill="#81D4FA"/>
"""
svg += character("shopkeeper", "shopkeeper", 540, 560, 1.35)
svg += """
<rect x="0" y="880" width="1080" height="270" fill="#6D4C41"/>
<rect x="0" y="880" width="1080" height="24" fill="#8D6E63"/>
"""
svg += character("rian", "rian", 230, gy(1.3), 1.3)
svg += character("trisha", "trisha", 830, gy(1.15), 1.15)
svg += wallet("wallet", 400, 910, 1.0)
svg += """
<g id="choc-pos" transform="translate(620,760)"><g id="choc-bob" opacity="0">
  <rect x="-50" y="-24" width="100" height="48" rx="8" fill="#6D4C41"/>
  <rect x="-50" y="-24" width="34" height="48" rx="8" fill="#C62828"/>
  <rect x="-8" y="-24" width="8" height="48" fill="#8D6E63"/>
  <rect x="14" y="-24" width="8" height="48" fill="#8D6E63"/>
</g></g>"""
ov = chip("s7-chip", "দোকানদার চাচা", 300) + chip("s7-azan", "সন্ধ্যার আজান ভেসে এল", 420)
script = f"""
POP("#s7-chip .chip-in", 0.2, 0.45);
{bob("shopkeeper", dur, 5)}{bob("rian", dur, 7)}{bob("trisha", dur, 7)}
{blinks("shopkeeper", dur, 31)}{blinks("rian", dur, 33)}{blinks("trisha", dur, 35)}
XTO("#wallet-bob", 2.6, 180, 1.6);
ROTA("#shopkeeper-armL", 3.0, 140, 0.4); ROTA("#shopkeeper-armR", 3.0, -140, 0.4);
TALK("#shopkeeper-open", 3.2, 6.4);
ROTB("#shopkeeper-armL", 6.6, 140, 0.4); ROTB("#shopkeeper-armR", 6.6, -140, 0.4);
TALK("#shopkeeper-open", 6.8, 16.8); TALK("#rian-open", 11.0, 16.8);
ROTA("#rian-armR", 11.2, -140, 0.4); ROTB("#rian-armR", 16.6, -140, 0.4);
TALK("#shopkeeper-open", 17.4, 22.2); TALK("#trisha-open", 24.2, 26.4);
tl.fromTo("#choc-bob", {{opacity:0, scale:0.4}}, {{opacity:1, scale:1, duration:0.4, transformOrigin:"50% 50%", ease:"back.out(1.8)"}}, 22.46);
XTO("#choc-bob", 24.0, 230, 1.4);
ROTA("#shopkeeper-armR", 22.5, -120, 0.4); ROTB("#shopkeeper-armR", 24.0, -120, 0.4);
POP("#s7-azan .chip-in", 24.8, 0.45);
window.__timelines["s7"] = tl;
"""
add_scene("s7", s, 91.507, svg, ov, script)

# ---- S8 dinner 91.507 - 115.15
s = 91.507
dur = round(115.15 - s, 3)
svg = """
<rect x="0" y="0" width="1080" height="1920" fill="#FFE0B2"/>
<rect x="0" y="1150" width="1080" height="770" fill="#8D6E63"/>
<line x1="0" y1="1250" x2="1080" y2="1250" stroke="#7A5D52" stroke-width="5"/>
<line x1="0" y1="1380" x2="1080" y2="1380" stroke="#7A5D52" stroke-width="5"/>
<line x1="0" y1="1510" x2="1080" y2="1510" stroke="#7A5D52" stroke-width="5"/>
<line x1="0" y1="1640" x2="1080" y2="1640" stroke="#7A5D52" stroke-width="5"/>
<line x1="0" y1="1770" x2="1080" y2="1770" stroke="#7A5D52" stroke-width="5"/>
<line x1="0" y1="1900" x2="1080" y2="1900" stroke="#7A5D52" stroke-width="5"/>
<rect x="90" y="420" width="300" height="260" rx="14" fill="#BBDEFB" stroke="#8D6E63" stroke-width="14"/>
<line x1="240" y1="420" x2="240" y2="680" stroke="#8D6E63" stroke-width="12"/>
<line x1="90" y1="550" x2="390" y2="550" stroke="#8D6E63" stroke-width="12"/>
<circle cx="330" cy="490" r="34" fill="#FFB74D"/>
"""
svg += character("mother", "mother", 540, 560, 1.3)
svg += """
<rect x="0" y="830" width="1080" height="320" rx="20" fill="#6D4C41"/>
<rect x="0" y="830" width="1080" height="22" fill="#8D6E63"/>
<ellipse cx="380" cy="890" rx="70" ry="18" fill="#FFCC80"/>
<ellipse cx="540" cy="890" rx="70" ry="18" fill="#FFCC80"/>
<ellipse cx="700" cy="890" rx="70" ry="18" fill="#FFCC80"/>
<circle cx="380" cy="876" r="22" fill="#81C784"/>
<circle cx="540" cy="876" r="22" fill="#FFB74D"/>
<circle cx="700" cy="876" r="22" fill="#81C784"/>
"""
svg += character("rian", "rian", 250, gy(1.3), 1.3)
svg += character("trisha", "trisha", 850, gy(1.15), 1.15)
ov = (chip("s8-stop", "বিসমিল্লাহ বলেছিস?", 300) + chip("s8-right", "ডান হাত দিয়ে খা", 440)
      + lesson("s8-bismillah", "বিসমিল্লাহির রাহমানির রাহিম", 300) + chip("s8-nowaste", "খাবার নষ্ট করবে না", 460))
script = f"""
{bob("mother", dur, 5)}{bob("rian", dur, 6)}{bob("trisha", dur, 6)}
{blinks("mother", dur, 37)}{blinks("rian", dur, 39)}{blinks("trisha", dur, 41)}
for(let t=0.3;t<7.8;t+=0.55){{tl.to("#rian-armR",{{rotation:-118,duration:0.26,transformOrigin:"50% 0%",ease:"power2.inOut"}},t);tl.to("#rian-armR",{{rotation:0,duration:0.29,transformOrigin:"50% 0%",ease:"power2.inOut"}},t+0.26);}}
TALK("#rian-open", 0.2, 7.8);
ROTA("#mother-armR", 8.04, -135, 0.4);
POP("#s8-stop .chip-in", 8.04, 0.45);
TALK("#mother-open", 8.1, 13.4);
ROTB("#mother-armR", 12.8, -135, 0.4);
POP("#s8-right .chip-in", 11.12, 0.45);
HID("#s8-stop", 13.3); HID("#s8-right", 13.3);
POP("#s8-bismillah .ls-in", 13.48, 0.5);
TALK("#rian-open", 13.6, 17.0);
ROTA("#rian-armR", 15.0, -118, 0.4); ROTB("#rian-armR", 17.0, -118, 0.4);
HID("#s8-bismillah", 20.5);
POP("#s8-nowaste .chip-in", 20.72, 0.45);
TALK("#mother-open", 17.4, 23.4);
window.__timelines["s8"] = tl;
"""
add_scene("s8", s, 115.15, svg, ov, script)

# ---- S9 stars question 115.15 - 134.07
s = 115.15
dur = round(134.07 - s, 3)
svg = bgs_night()
svg += character("rian", "rian", 320, gy(1.45), 1.45)
svg += character("father", "father", 760, gy(1.5), 1.5)
ov = chip("s9-chip", "তারার নিচে প্রশ্ন", 300)
script = f"""
POP("#s9-chip .chip-in", 0.2, 0.45);
{bob("rian", dur, 7)}{bob("father", dur, 6)}
{blinks("rian", dur, 43)}{blinks("father", dur, 45)}
{ twinkle("nst", 16, dur) }
ROTA("#rian-head", 0.5, -14, 0.6, "50% 90%");
TALK("#father-open", 6.64, 9.3); TALK("#rian-open", 9.4, 18.8);
ROTA("#rian-armR", 9.4, -60, 0.5, "50% 20%");
tl.to("#rian-head", {{rotation:6, duration:0.5, transformOrigin:"50% 90%", ease:"power2.out"}}, 9.4);
window.__timelines["s9"] = tl;
"""
add_scene("s9", s, 134.07, svg, ov, script)

# ---- S10 fathers answer 134.07 - 148.692
s = 134.07
dur = round(148.692 - s, 3)
svg = bgs_night()
svg += character("rian", "rian", 320, gy(1.45), 1.45)
svg += character("father", "father", 760, gy(1.5), 1.5)
svg += """
<g id="heart-pos" transform="translate(540,520)"><g id="heart-bob" opacity="0">
  <path d="M 0 40 C -70 -10 -60 -70 -20 -70 C 0 -70 0 -50 0 -50 C 0 -50 0 -70 20 -70 C 60 -70 70 -10 0 40 Z" fill="#EF5350" transform="scale(1.4)"/>
</g></g>"""
ov = chip("s10-chip", "বাবার উত্তর", 300)
script = f"""
POP("#s10-chip .chip-in", 0.2, 0.45);
{bob("rian", dur, 7)}{bob("father", dur, 6)}
{blinks("rian", dur, 47)}{blinks("father", dur, 49)}
{ twinkle("nst", 16, dur) }
ROTA("#rian-head", 0.3, -10, 0.5, "50% 90%");
TALK("#father-open", 0.1, 9.4); TALK("#rian-open", 10.0, 14.5);
tl.fromTo("#heart-bob", {{opacity:0, scale:0.3}}, {{opacity:1, scale:1, duration:0.5, transformOrigin:"50% 50%", ease:"back.out(2)"}}, 3.2);
for(let t=3.9;t<9.0;t+=1.1){{tl.to("#heart-bob",{{scale:1.18,duration:0.4,transformOrigin:"50% 50%",ease:"sine.inOut"}},t);tl.to("#heart-bob",{{scale:1,duration:0.4,transformOrigin:"50% 50%",ease:"sine.inOut"}},t+0.4);}}
tl.to("#father-bob", {{x:-190, duration:0.8, ease:"power2.inOut"}}, 9.3);
ROTA("#father-armL", 9.54, 125, 0.5);
tl.to("#father-armL", {{rotation:105, duration:0.35, transformOrigin:"50% 0%", ease:"sine.inOut"}}, 10.1);
tl.to("#father-armL", {{rotation:125, duration:0.35, transformOrigin:"50% 0%", ease:"sine.inOut"}}, 10.45);
tl.to("#rian-head", {{rotation:8, duration:0.6, transformOrigin:"50% 90%", ease:"sine.out"}}, 10.2);
window.__timelines["s10"] = tl;
"""
add_scene("s10", s, 148.692, svg, ov, script)

# ---- S11 dua & outro 148.692 - 165.12
s = 148.692
dur = round(DURATION - s, 3)
svg = bgs_night()
svg += character("rian", "rian", 540, gy(1.55), 1.55)
ov = """
<div id="outro" style="position:absolute;inset:0;background:#00796B;opacity:0;"></div>
<div id="outro-text" style="position:absolute;inset:0;">
  <div id="o1" class="chip" style="top:320px"><div class="chip-in" style="background:#FDD835;color:#4E342E;">ভালো কথা</div></div>
  <div id="o2" class="chip" style="top:450px"><div class="chip-in" style="background:#FDD835;color:#4E342E;">সৎ কাজ</div></div>
  <div id="o3" class="chip" style="top:580px"><div class="chip-in" style="background:#FDD835;color:#4E342E;">সুন্দর ব্যবহার</div></div>
  <div id="o4" class="chip" style="top:710px"><div class="chip-in" style="background:#FFFFFF;color:#00796B;">মানুষকে সত্যিকারের বড় করে</div></div>
  <div id="o5" class="chip" style="top:860px"><div class="chip-in" style="background:#FDD835;color:#4E342E;">আল্লাহ হাফেজ</div></div>
</div>"""
script = f"""
{bob("rian", 6.4, 6)}
{blinks("rian", 1.5, 51)}
{ twinkle("nst", 16, 6.4) }
ROTA("#rian-armL", 0.5, -128, 0.6); ROTA("#rian-armR", 0.5, 128, 0.6);
tl.fromTo("#rian-eyes", {{scaleY:1}}, {{scaleY:0.08, duration:0.3, transformOrigin:"50% 50%"}}, 1.6);
TALK("#rian-open", 0.2, 6.2);
tl.fromTo("#outro", {{opacity:0}}, {{opacity:1, duration:0.6, ease:"power2.inOut"}}, 6.76);
POP("#o1 .chip-in", 7.5, 0.45); POP("#o2 .chip-in", 8.3, 0.45); POP("#o3 .chip-in", 9.1, 0.45);
POP("#o4 .chip-in", 11.3, 0.45); POP("#o5 .chip-in", 13.5, 0.45);
window.__timelines["s11"] = tl;
"""
add_scene("s11", s, DURATION, svg, ov, script)

# ---------------------------------------------------------------- captions
def build_captions():
    groups = []
    script = JS
    for i, c in enumerate(CUES, 1):
        start, end, text = c["start"], c["end"], c["text"]
        words = text.split()
        total_chars = sum(len(w) for w in words) or 1
        t = start + 0.03
        span = max(end - start - 0.1, 0.2)
        times = []
        for w in words:
            times.append((t, w))
            t += span * len(w) / total_chars
        dur = end - start
        spans_html = "".join(
            f'<span class="w" id="cap{i}-w{j}">{esc(w)}</span>' for j, (tt, w) in enumerate(times))
        groups.append(
            f'<div id="cap{i}" class="clip cap" data-start="{start:.3f}" data-duration="{dur:.3f}" data-track-index="0">'
            f'<div class="cap-in">{spans_html}</div></div>')
        for j, (tt, w) in enumerate(times):
            script += f' tl.fromTo("#cap{i}-w{j}", {{opacity:0, scale:0.4, y:24}}, {{opacity:1, scale:1, y:0, duration:0.18, ease:"back.out(2)"}}, {tt:.3f});\n'
            nxt = times[j + 1][0] if j + 1 < len(times) else end - 0.12
            script += f' tl.fromTo("#cap{i}-w{j}", {{color:"#FFD54F"}}, {{color:"#FFFFFF", duration:0.12}}, {max(tt + 0.05, nxt - 0.12):.3f});\n'
        script += f' tl.to("#cap{i} .cap-in", {{opacity:0, duration:0.1, ease:"power2.in"}}, {end - 0.1:.3f});\n'
    css = """
.cap { position: absolute; left: 120px; top: 990px; width: 660px; }
.cap-in { background: rgba(16,24,40,0.62); border-radius: 26px; padding: 14px 22px; text-align: center; }
.w { display: inline-block; color: #FFFFFF; font-weight: 700; font-size: 46px; line-height: 1.4; margin: 0 5px; opacity: 0; }
"""
    return f"""<template>
  <style>{FONT_FACE}{BASE_CSS}{css}</style>
  <div id="root" data-composition-id="captions" data-width="1080" data-height="1920">
    {''.join(groups)}
  </div>
  <script>
    {script}
    window.__timelines["captions"] = tl;
  </script>
</template>"""

# ---------------------------------------------------------------- root
def build_root():
    hosts = []
    for sid, start, end, _ in SCENES:
        hosts.append(f'''    <div id="{sid}" data-composition-id="{sid}" data-composition-src="compositions/{sid}.html"
      data-start="{start:.3f}" data-duration="{end - start:.3f}" data-track-index="1"
      data-track-kind="graphics" data-width="1080" data-height="1920"></div>''')
    hosts.append('''    <div id="captions" data-composition-id="captions" data-composition-src="compositions/captions.html"
      data-start="0" data-duration="165.120" data-track-index="2" data-track-kind="captions"
      data-width="1080" data-height="1920"></div>''')
    return f"""<!doctype html>
<html lang="bn">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <script src="assets/js/gsap.min.js"></script>
    <style>{FONT_FACE}
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ width: 1080px; height: 1920px; overflow: hidden; background: #1A237E; }}
      #root {{ position: absolute; inset: 0; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{DURATION}"
      data-width="1080" data-height="1920" data-fps="30">
{chr(10).join(hosts)}
    <audio id="voiceover" class="clip" src="assets/audio/voiceover.mp3" data-start="0"
      data-duration="{DURATION}" data-track-index="3" data-volume="1"></audio>
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      window.__timelines["main"] = gsap.timeline({{ paused: true }});
    </script>
  </body>
</html>
"""

os.makedirs(f"{PROJ}/compositions", exist_ok=True)
for sid, start, end, html in SCENES:
    with open(f"{PROJ}/compositions/{sid}.html", "w", encoding="utf-8") as f:
        f.write(html)
with open(f"{PROJ}/compositions/captions.html", "w", encoding="utf-8") as f:
    f.write(build_captions())
with open(f"{PROJ}/index.html", "w", encoding="utf-8") as f:
    f.write(build_root())
print(f"Built {len(SCENES)} scenes + captions ({len(CUES)} cues), duration {DURATION}s")
