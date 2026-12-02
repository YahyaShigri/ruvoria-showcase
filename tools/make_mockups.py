#!/usr/bin/env python3
"""Generates the SAMPLE product mockups as SVG files (no third-party packages).

These are placeholders drawn for the website design. They are not the Etsy
listing images and they are not the real artwork. Replace them with the real
website mockups (WebP or JPG) when those are ready.

Outputs:
  assets/mockups/<slug>.svg   product scene, 800x600, group-specific background
  assets/hero/<name>.svg      transparent cut-outs for the hero collage
Only the two brand colours, white and neutrals are used.
"""
import math
import os
import xml.dom.minidom

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAROON, PINK, INK, WHITE = "#793749", "#F0ACBF", "#2B2B2B", "#FFFFFF"
LINE = "rgba(43,43,43,0.10)"   # charcoal at 10 percent
GREY = "rgba(43,43,43,0.20)"   # charcoal at 20 percent
TINT = "rgba(240,172,191,0.16)"  # pink at 16 percent
FONT = "Poppins, 'Segoe UI', Arial, sans-serif"

DEFS = f"""<defs>
  <filter id="sh" x="-25%" y="-20%" width="150%" height="160%"><feDropShadow dx="0" dy="16" stdDeviation="14" flood-color="{INK}" flood-opacity="0.24"/></filter>
  <filter id="sh2" x="-25%" y="-20%" width="150%" height="160%"><feDropShadow dx="0" dy="8" stdDeviation="7" flood-color="{INK}" flood-opacity="0.18"/></filter>
</defs>"""


def bar(x, y, w, h=8, fill=GREY, rx=4, op=1):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" opacity="{op}"/>'


def circ(cx, cy, r, fill="none", stroke="none", sw=2, op=1):
    return f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" opacity="{op}"/>'


def check(cx, cy, s=1.0, color=WHITE):
    return (f'<path d="M{cx-5*s} {cy} L{cx-1*s} {cy+4*s} L{cx+6*s} {cy-5*s}" fill="none" stroke="{color}" '
            f'stroke-width="{2.4*s}" stroke-linecap="round" stroke-linejoin="round"/>')


def sparkle(cx, cy, r, fill=PINK, stroke="none"):
    return (f'<path d="M{cx} {cy-r}Q{cx+r*0.12} {cy-r*0.12} {cx+r} {cy}Q{cx+r*0.12} {cy+r*0.12} {cx} {cy+r}'
            f'Q{cx-r*0.12} {cy+r*0.12} {cx-r} {cy}Q{cx-r*0.12} {cy-r*0.12} {cx} {cy-r}Z" fill="{fill}" stroke="{stroke}" stroke-width="2"/>')


# ---------- devices and paper ----------
def tablet(uid, w, h, inner):
    sw, sh = w - 28, h - 28
    svg = (f'<g filter="url(#sh)"><rect width="{w}" height="{h}" rx="30" fill="{INK}"/></g>'
           f'<clipPath id="c-{uid}"><rect x="0" y="0" width="{sw}" height="{sh}" rx="18"/></clipPath>'
           f'<rect x="14" y="14" width="{sw}" height="{sh}" rx="18" fill="{WHITE}"/>'
           f'<g transform="translate(14 14)" clip-path="url(#c-{uid})">{inner(sw, sh)}</g>'
           f'<circle cx="{w/2}" cy="7" r="2.6" fill="rgba(43,43,43,0.55)"/>')
    return svg, w, h


def phone(uid, w, h, inner):
    sw, sh = w - 20, h - 20
    svg = (f'<g filter="url(#sh)"><rect width="{w}" height="{h}" rx="36" fill="{INK}"/></g>'
           f'<clipPath id="c-{uid}"><rect x="0" y="0" width="{sw}" height="{sh}" rx="28"/></clipPath>'
           f'<rect x="10" y="10" width="{sw}" height="{sh}" rx="28" fill="{WHITE}"/>'
           f'<g transform="translate(10 10)" clip-path="url(#c-{uid})">{inner(sw, sh)}</g>'
           f'<rect x="{w/2-30}" y="16" width="60" height="9" rx="4.5" fill="{INK}"/>')
    return svg, w, h


def paper(w, h, inner, filt="sh"):
    return (f'<g filter="url(#{filt})"><rect width="{w}" height="{h}" rx="8" fill="{WHITE}"/></g>'
            f'<g>{inner(w, h)}</g>'), w, h


def place(piece, x, y, rot=0, scale=1.0):
    svg, w, h = piece
    return f'<g transform="translate({x} {y}) rotate({rot} {w*scale/2} {h*scale/2}) scale({scale})">{svg}</g>'


def badge(x, y, text, w=116):
    return (f'<g transform="translate({x} {y})"><rect width="{w}" height="38" rx="19" fill="{MAROON}"/>'
            f'<text x="{w/2}" y="25" text-anchor="middle" font-family="{FONT}" font-weight="600" font-size="17" fill="{WHITE}">{text}</text></g>')


# ---------- scenes ----------
MARBLE, MARBLE_DEEP = "#F9CBC6", "#E4C1B5"  # pale pink marble from the owner's photo


def scene_html(body):
    blobs = circ(120, 100, 170, fill=MARBLE_DEEP, op=0.5) + circ(700, 520, 200, fill=WHITE, op=0.35) + circ(740, 90, 120, fill=MARBLE_DEEP, op=0.4)
    veins = (f'<path d="M-20 140C180 60 260 220 460 150S720 40 840 120" fill="none" stroke="{MARBLE_DEEP}" stroke-width="3" opacity="0.9"/>'
             f'<path d="M-20 470C140 400 300 540 470 470S700 380 840 450" fill="none" stroke="{MARBLE_DEEP}" stroke-width="2.5" opacity="0.8"/>'
             f'<path d="M260 -20C300 120 220 220 300 340S260 520 330 620" fill="none" stroke="{WHITE}" stroke-width="3" opacity="0.7"/>')
    return f'<rect width="800" height="600" fill="{MARBLE}"/>{blobs}{veins}{body}'


def scene_pdf(body):
    lines = "".join(f'<path d="M0 {y}H800" stroke="{LINE}"/>' for y in range(60, 600, 44))
    return (f'<rect width="800" height="600" fill="{WHITE}"/><rect width="800" height="600" fill="{TINT}"/>{lines}'
            f'{circ(700, 80, 150, fill=PINK, op=0.35)}{circ(60, 560, 130, fill=PINK, op=0.3)}{body}')


def scene_color(body):
    dashes = "".join(f'<path d="M{20+i*60} 24H{50+i*60}" stroke="{WHITE}" stroke-width="4" stroke-linecap="round" opacity="0.7"/>' for i in range(13))
    dashes += "".join(f'<path d="M{20+i*60} 576H{50+i*60}" stroke="{WHITE}" stroke-width="4" stroke-linecap="round" opacity="0.7"/>' for i in range(13))
    return (f'<rect width="800" height="600" fill="{PINK}"/>{circ(120, 100, 170, fill=WHITE, op=0.28)}'
            f'{circ(720, 520, 190, fill=WHITE, op=0.22)}{dashes}{body}')


def wrap(body, defs_extra=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 600" width="800" height="600">'
            f'{DEFS}<defs><radialGradient id="vig" cx="50%" cy="45%" r="75%"><stop offset="0.55" stop-color="{INK}" stop-opacity="0"/>'
            f'<stop offset="1" stop-color="{INK}" stop-opacity="0.28"/></radialGradient>{defs_extra}</defs>{body}</svg>')


def cutout(piece, pad=40):
    svg, w, h = piece
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{-pad} {-pad} {w+2*pad} {h+2*pad+20}" '
            f'width="{w+2*pad}" height="{h+2*pad+20}">{DEFS}{svg}</svg>')


# ---------- planner screens ----------
def screen_daily(sw, sh):
    s = f'<rect width="{sw}" height="64" fill="{MAROON}"/>' + bar(24, 18, 110, 12, WHITE, 6) + bar(24, 40, 70, 8, PINK, 4)
    s += "".join(circ(sw - 30 - i * 26, 32, 9, fill=PINK, op=1 - i * 0.25) for i in range(3))
    for i in range(6):
        y = 86 + i * 44
        s += bar(24, y + 4, 26, 6, GREY) + f'<path d="M64 {y}H{sw-190}" stroke="{LINE}"/>'
    s += f'<rect x="72" y="92" width="{sw-290}" height="66" rx="10" fill="{PINK}"/><rect x="72" y="92" width="7" height="66" rx="3.5" fill="{MAROON}"/>'
    s += bar(92, 108, 110, 9, MAROON, 4, 0.85) + bar(92, 128, 70, 7, WHITE, 3.5, 0.9)
    s += f'<rect x="72" y="182" width="{sw-340}" height="46" rx="10" fill="{MAROON}"/>' + bar(90, 198, 90, 8, WHITE, 4) + bar(90, 212, 50, 6, PINK, 3)
    s += f'<rect x="72" y="248" width="{sw-250}" height="58" rx="10" fill="{PINK}" opacity="0.6"/>' + bar(92, 264, 120, 8, MAROON, 4, 0.7)
    x0 = sw - 178
    s += f'<rect x="{x0-14}" y="64" width="{sw-x0+14}" height="{sh-64}" fill="rgba(240,172,191,0.16)"/>' + bar(x0, 84, 90, 10, INK, 5, 0.7)
    for i in range(5):
        y = 118 + i * 44
        done = i < 2
        s += circ(x0 + 10, y + 8, 10, fill=MAROON if done else "none", stroke=MAROON, sw=2)
        if done:
            s += check(x0 + 10, y + 8, 0.9)
        s += bar(x0 + 32, y + 4, 100 - (i % 3) * 18, 8, GREY if not done else "rgba(43,43,43,0.30)", 4)
    return s


def screen_meal(sw, sh):
    s = f'<rect width="{sw}" height="60" fill="{MAROON}"/>' + bar(24, 20, 100, 12, WHITE, 6) + bar(24, 40, 64, 8, PINK, 4)
    cw = (sw - 100) / 7
    for d in range(7):
        x = 84 + d * cw
        s += f'<rect x="{x}" y="76" width="{cw-8}" height="26" rx="8" fill="{PINK if d % 2 == 0 else "rgba(240,172,191,0.16)"}"/>' + bar(x + 10, 86, cw - 28, 6, MAROON, 3, 0.7)
    for r in range(3):
        y = 116 + r * 78
        s += bar(20, y + 28, 46, 8, GREY)
        for d in range(7):
            x = 84 + d * cw
            fill = [PINK, MAROON, "rgba(240,172,191,0.16)"][(d + r) % 3]
            s += f'<rect x="{x}" y="{y}" width="{cw-8}" height="68" rx="10" fill="{fill}" opacity="{0.9 if fill != "rgba(240,172,191,0.16)" else 1}"/>'
            tc = WHITE if fill == MAROON else MAROON
            s += circ(x + 14, y + 16, 6, fill=tc, op=0.9) + bar(x + 10, y + 34, cw - 30, 7, tc, 3.5, 0.75) + bar(x + 10, y + 48, cw - 44, 6, tc, 3, 0.5)
    return s


def screen_budget(sw, sh):
    s = f'<rect width="{sw}" height="56" fill="{MAROON}"/>' + bar(24, 18, 120, 12, WHITE, 6) + bar(24, 38, 80, 8, PINK, 4)
    for i, c in enumerate([PINK, MAROON, "rgba(240,172,191,0.16)"]):
        y = 76 + i * 88
        tc = WHITE if c == MAROON else MAROON
        s += f'<rect x="24" y="{y}" width="150" height="76" rx="12" fill="{c}" stroke="{LINE}"/>' + bar(40, y + 16, 60, 8, tc, 4, 0.7) + bar(40, y + 38, 96, 16, tc, 6, 0.9)
    bx, by, bh = 204, 92, 200
    s += f'<rect x="{bx-10}" y="70" width="{sw-bx-14}" height="{sh-84}" rx="14" fill="rgba(240,172,191,0.16)"/>' + bar(bx + 6, 84, 110, 9, INK, 4, 0.6)
    for i in range(14):
        h = [110, 80, 150, 96, 60, 130, 90, 120, 70, 140, 100, 84, 112, 60][i]
        x = bx + 8 + i * ((sw - bx - 44) / 14)
        s += f'<rect x="{x}" y="{by+bh-h+30}" width="{(sw-bx-44)/14-6}" height="{h}" rx="5" fill="{MAROON if i % 2 == 0 else PINK}"/>'
    s += f'<path d="M{bx+4} {by+bh+34}H{sw-24}" stroke="{GREY}" stroke-width="2"/>'
    return s


def screen_debt(sw, sh):
    s = f'<rect width="{sw}" height="56" fill="{MAROON}"/>' + bar(24, 18, 130, 12, WHITE, 6) + bar(24, 38, 72, 8, PINK, 4)
    cx, cy, r = 110, 150, 56
    circumference = 2 * math.pi * r
    s += circ(cx, cy, r, stroke=PINK, sw=22) + (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{MAROON}" stroke-width="22" '
                                               f'stroke-dasharray="{circumference*0.66:.1f} {circumference:.1f}" transform="rotate(-90 {cx} {cy})" stroke-linecap="round"/>')
    s += bar(cx - 28, cy - 8, 56, 12, INK, 6, 0.75) + bar(cx - 20, cy + 10, 40, 7, GREY, 3.5)
    for i, wv in enumerate([260, 200, 150, 90]):
        y = 84 + i * 62
        s += bar(212, y, 90, 9, INK, 4, 0.6) + f'<rect x="212" y="{y+18}" width="{sw-250}" height="14" rx="7" fill="{LINE}"/>'
        s += f'<rect x="212" y="{y+18}" width="{min(wv, sw-250)*0.9}" height="14" rx="7" fill="{MAROON if i != 1 else PINK}"/>'
    for i in range(4):
        h = 18 + i * 22
        s += f'<rect x="{24+i*44}" y="{sh-24-h}" width="34" height="{h}" rx="6" fill="{PINK if i % 2 else MAROON}" opacity="{0.4+i*0.15}"/>'
    return s


def screen_habit(sw, sh):
    s = f'<rect width="{sw}" height="92" fill="{MAROON}"/>' + bar(22, 34, 100, 12, WHITE, 6) + bar(22, 54, 64, 8, PINK, 4)
    cx, cy, r = sw - 52, 50, 24
    cf = 2 * math.pi * r
    s += circ(cx, cy, r, stroke=PINK, sw=8) + (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{WHITE}" stroke-width="8" stroke-dasharray="{cf*0.7:.1f} {cf:.1f}" transform="rotate(-90 {cx} {cy})" stroke-linecap="round"/>')
    for i in range(6):
        y = 112 + i * 56
        s += f'<rect x="16" y="{y}" width="{sw-32}" height="46" rx="12" fill="{"rgba(240,172,191,0.16)"}" stroke="{LINE}"/>'
        s += circ(36, y + 23, 11, fill=PINK if i % 2 == 0 else MAROON) + bar(56, y + 12, 52, 7, INK, 3.5, 0.65) + bar(56, y + 26, 34, 6, GREY, 3)
        for d in range(5):
            on = (d + i) % 3 != 0
            s += circ(sw - 112 + d * 18, y + 23, 6, fill=MAROON if on else "none", stroke=MAROON, sw=1.6, op=1 if on else 0.5)
    return s


# ---------- paper pages ----------
def page_budget(w, h):
    s = f'<path d="M0 8Q0 0 8 0H{w-8}Q{w} 0 {w} 8V58H0Z" fill="{MAROON}"/>' + bar(22, 20, 118, 12, WHITE, 6) + bar(22, 38, 70, 7, PINK, 3.5)
    colw = (w - 60) / 2
    for c in range(2):
        x = 22 + c * (colw + 16)
        s += f'<rect x="{x}" y="78" width="{colw}" height="22" rx="6" fill="{PINK}"/>' + bar(x + 10, 85, colw - 30, 7, MAROON, 3.5, 0.8)
        for r in range(max(2, int((h - 62 - 112) // 31))):
            y = 112 + r * 31
            s += f'<path d="M{x} {y+22}H{x+colw}" stroke="{LINE}"/>' + f'<rect x="{x}" y="{y+5}" width="12" height="12" rx="3" fill="none" stroke="{MAROON}" stroke-width="1.6"/>'
            s += bar(x + 20, y + 8, colw - 52 - (r % 3) * 10, 7, GREY, 3.5)
    s += f'<rect x="22" y="{h-62}" width="{w-44}" height="40" rx="10" fill="{PINK}"/>' + bar(38, h - 48, 80, 10, MAROON, 5, 0.85) + bar(w - 120, h - 48, 80, 10, MAROON, 5, 0.85)
    return s


def page_one(w, h):
    s = f'<path d="M0 8Q0 0 8 0H{w-8}Q{w} 0 {w} 8V50H0Z" fill="{MAROON}"/>' + bar(20, 16, 130, 11, WHITE, 5.5) + bar(20, 33, 76, 6, PINK, 3)
    cols = 4
    cw = (w - 40 - (cols - 1) * 8) / cols
    for r in range(11):
        y = 66 + r * 32
        for c in range(cols):
            x = 20 + c * (cw + 8)
            fill = PINK if (r == 0) else ("rgba(240,172,191,0.16)" if (r + c) % 2 else WHITE)
            s += f'<rect x="{x}" y="{y}" width="{cw}" height="26" rx="6" fill="{fill}" stroke="{LINE}"/>'
            if r > 0:
                s += bar(x + 8, y + 10, cw - 22 - ((r + c) % 3) * 8, 6, GREY, 3)
            else:
                s += bar(x + 8, y + 10, cw - 24, 6, MAROON, 3, 0.8)
    s += f'<rect x="20" y="{h-54}" width="{w-40}" height="34" rx="9" fill="{MAROON}"/>' + bar(34, h - 42, 70, 9, WHITE, 4.5) + bar(w - 100, h - 42, 60, 9, PINK, 4.5)
    return s


def page_month(w, h):
    s = f'<path d="M0 8Q0 0 8 0H{w-8}Q{w} 0 {w} 8V60H0Z" fill="{MAROON}"/>' + bar(22, 20, 110, 13, WHITE, 6) + bar(22, 41, 64, 7, PINK, 3.5)
    cw = (w - 44) / 7
    for d in range(7):
        s += bar(22 + d * cw + 6, 76, cw - 18, 7, MAROON, 3.5, 0.7)
    for r in range(5):
        for c in range(7):
            x, y = 22 + c * cw, 92 + r * 52
            fill = PINK if (r * 7 + c) % 9 == 3 else (WHITE if (r + c) % 2 else "rgba(240,172,191,0.16)")
            s += f'<rect x="{x}" y="{y}" width="{cw-4}" height="46" rx="7" fill="{fill}" stroke="{LINE}"/>' + bar(x + 6, y + 8, 12, 6, GREY, 3)
            if (r * 7 + c) % 4 == 1:
                s += bar(x + 6, y + 24, cw - 22, 6, MAROON, 3, 0.55)
    s += f'<rect x="22" y="{h-62}" width="{w-44}" height="40" rx="10" fill="{PINK}"/>' + "".join(bar(36 + i * ((w - 90) / 3), h - 48, 50, 10, MAROON, 5, 0.8) for i in range(3))
    return s


def page_wordsearch(w, h):
    s = f'<rect x="0" y="0" width="{w}" height="46" rx="8" fill="{PINK}"/>' + bar(18, 17, 100, 11, MAROON, 5.5, 0.85)
    n = 8
    cw = (w - 36) / n
    for r in range(n):
        for c in range(n):
            x, y = 18 + c * cw, 62 + r * cw
            hit = r == c
            s += f'<rect x="{x}" y="{y}" width="{cw-3}" height="{cw-3}" rx="5" fill="{PINK if hit else "rgba(240,172,191,0.16)"}" stroke="{LINE}"/>' + bar(x + 6, y + cw / 2 - 5, cw - 18, 6, MAROON if hit else GREY, 3, 0.8)
    return s


# ---------- line art ----------
STROKE = f'fill="none" stroke="{INK}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"'


def dino():
    s = ""
    for x in (-84, -44, -4, 36, 72):
        y0 = 30 - 70 * math.sqrt(max(0, 1 - (x / 120) ** 2))
        s += f'<path d="M{x-20} {y0+4}L{x} {y0-38}L{x+20} {y0+4}Z" fill="{PINK}" {STROKE.split(" ",1)[1]}/>'
    s += f'<path d="M-104 16C-160 30-206 6-238-44C-180-52-140-30-96-12" fill="{WHITE}" {STROKE.split(" ",1)[1]}/>'
    s += f'<ellipse cx="0" cy="30" rx="120" ry="70" fill="{WHITE}" {STROKE.split(" ",1)[1]}/>'
    for lx in (-78, 34):
        s += f'<rect x="{lx}" y="86" width="44" height="52" rx="20" fill="{WHITE}" {STROKE.split(" ",1)[1]}/>' + f'<path d="M{lx+13} 126V138M{lx+31} 126V138" {STROKE}/>'
    s += f'<circle cx="-30" cy="10" r="13" fill="{MAROON}" opacity="0.85"/><circle cx="20" cy="52" r="10" fill="{PINK}"/><circle cx="-60" cy="62" r="8" {STROKE}/>'
    s += f'<circle cx="126" cy="-38" r="48" fill="{WHITE}" {STROKE.split(" ",1)[1]}/>'
    s += f'<circle cx="142" cy="-50" r="7" fill="{INK}"/><circle cx="145" cy="-53" r="2.4" fill="{WHITE}"/>'
    s += f'<path d="M112-20Q140 0 166-22" {STROKE}/><circle cx="168" cy="-42" r="3.2" fill="{INK}"/><circle cx="118" cy="-26" r="10" fill="{PINK}" opacity="0.8"/>'
    return s


def cat():
    s = (f'<path d="M-98-50L-92-140L-26-98" fill="{WHITE}" {STROKE.split(" ",1)[1]}/>'
         f'<path d="M98-50L92-140L26-98" fill="{WHITE}" {STROKE.split(" ",1)[1]}/>'
         f'<path d="M-82-70L-80-118L-48-96Z" fill="{PINK}"/><path d="M82-70L80-118L48-96Z" fill="{PINK}"/>'
         f'<circle cx="0" cy="0" r="112" fill="{WHITE}" {STROKE.split(" ",1)[1]}/>')
    for sx in (-1, 1):
        s += (f'<ellipse cx="{sx*42}" cy="-8" rx="17" ry="23" fill="{INK}"/><circle cx="{sx*42+5}" cy="-17" r="6" fill="{WHITE}"/><circle cx="{sx*42-5}" cy="0" r="3" fill="{WHITE}"/>'
              f'<circle cx="{sx*72}" cy="30" r="15" fill="{PINK}" opacity="0.65"/>'
              f'<path d="M{sx*70} 14L{sx*118} 4M{sx*70} 26L{sx*120} 28M{sx*70} 38L{sx*114} 52" {STROKE}/>')
    s += (f'<path d="M-11 22H11L0 36Z" fill="{PINK}" {STROKE.split(" ",1)[1]}/><path d="M0 36Q-16 58-40 44M0 36Q16 58 40 44" {STROKE}/>'
          f'<path d="M-8 122L-46 102L-46 142Z" fill="{MAROON}"/><path d="M8 122L46 102L46 142Z" fill="{MAROON}"/><circle cx="0" cy="122" r="10" fill="{PINK}" stroke="{MAROON}" stroke-width="3"/>')
    return s


def bear_b():
    s = (f'<g transform="translate(-170 -110) scale(1.7)"><path d="M0 0H60C108 0 128 24 128 54C128 78 114 90 98 96C122 102 140 120 140 148C140 184 112 204 62 204H0Z" fill="{WHITE}" {STROKE.split(" ",1)[1]}/>'
         f'<path d="M34 28H56C78 28 92 38 92 54C92 70 78 80 56 80H34ZM34 112H62C88 112 102 124 102 146C102 170 88 178 62 178H34Z" fill="{PINK}" {STROKE.split(" ",1)[1]}/></g>')
    s += (f'<g transform="translate(120 20)"><circle cx="-52" cy="-62" r="26" fill="{WHITE}" {STROKE.split(" ",1)[1]}/><circle cx="52" cy="-62" r="26" fill="{WHITE}" {STROKE.split(" ",1)[1]}/>'
          f'<circle cx="-52" cy="-62" r="12" fill="{PINK}"/><circle cx="52" cy="-62" r="12" fill="{PINK}"/>'
          f'<circle cx="0" cy="0" r="78" fill="{WHITE}" {STROKE.split(" ",1)[1]}/><ellipse cx="0" cy="22" rx="34" ry="26" fill="{WHITE}" {STROKE.split(" ",1)[1]}/>'
          f'<ellipse cx="0" cy="10" rx="11" ry="8" fill="{MAROON}"/><circle cx="-30" cy="-14" r="7" fill="{INK}"/><circle cx="30" cy="-14" r="7" fill="{INK}"/>'
          f'<path d="M0 18V30M0 30Q-12 42-24 34M0 30Q12 42 24 34" {STROKE}/><circle cx="-50" cy="14" r="10" fill="{PINK}" opacity="0.7"/><circle cx="50" cy="14" r="10" fill="{PINK}" opacity="0.7"/></g>')
    return s


def year_art():
    s = (f'<text x="0" y="40" text-anchor="middle" font-family="Poppins, Arial Black, Impact, sans-serif" font-weight="900" font-size="132" '
         f'fill="{WHITE}" stroke="{INK}" stroke-width="4" stroke-linejoin="round" textLength="300" lengthAdjust="spacingAndGlyphs">2027</text>')
    s += f'<text x="-150" y="40" font-family="Poppins, Arial Black, Impact, sans-serif" font-weight="900" font-size="132" fill="{PINK}" opacity="0.9" textLength="76" lengthAdjust="spacingAndGlyphs">2</text>'
    for (x, y, r) in [(-120, -90, 20), (118, -100, 26), (140, 100, 18), (-140, 96, 16), (0, -120, 14)]:
        s += sparkle(x, y, r, fill=WHITE, stroke=INK)
    s += f'<g {STROKE}>' + "".join(f'<path d="M{x} {y}l{dx} {dy}"/>' for x, y, dx, dy in [(-30, 80, -14, 24), (0, 90, 0, 30), (30, 80, 14, 24), (-80, -70, -20, -12), (80, -70, 20, -12)]) + '</g>'
    s += circ(-60, 112, 10, fill=PINK, stroke=INK, sw=3) + circ(66, 118, 8, fill=MAROON, stroke=INK, sw=3)
    return s


# ---------- product scenes ----------
def art_page(art_fn, scale=0.9, size=(330, 430), ox=165, oy=215):
    def inner(w, h):
        return f'<g transform="translate({ox} {oy}) scale({scale})">{art_fn()}</g>'
    return paper(size[0], size[1], inner)


def paper_with(inner_fn, w=330, h=430):
    return paper(w, h, inner_fn)


def tab(uid, w, h, fn):
    return tablet(uid, w, h, fn)


PRODUCTS = {}


def product(slug):
    def deco(fn):
        PRODUCTS[slug] = fn
        return fn
    return deco


@product("daily-planner-html")
def _():
    return scene_html(place(tab("d", 560, 400, screen_daily), 120, 100, -2))


@product("weekly-meal-planner-html")
def _():
    return scene_html(place(tab("w", 620, 380, screen_meal), 90, 110, 2))


@product("biweekly-budget-planner-html")
def _():
    return scene_html(place(tab("b", 600, 400, screen_budget), 100, 100, -2))


@product("fresh-start-habit-tracker")
def _():
    back = place(tab("hb", 420, 300, screen_meal), 60, 160, -8, 0.8)
    return scene_html(back + place(phone("h", 250, 500, screen_habit), 300, 50, 3))


@product("debt-payoff-tracker")
def _():
    return scene_html(place(tab("p", 580, 400, screen_debt), 110, 100, 2))


@product("biweekly-budget-planner-pdf")
def _():
    return scene_pdf(place(paper(290, 400, page_month, "sh2"), 360, 80, 7) + place(paper(300, 420, page_budget), 190, 90, -5))


@product("biweekly-budget-planner-1-page-pdf")
def _():
    return scene_pdf(place(paper(340, 460, page_one), 230, 70, -3) + badge(560, 470, "1 page"))


@product("monthly-budget-planner-pdf")
def _():
    return scene_pdf(place(paper(340, 450, page_month), 230, 75, 3) + place(paper(260, 340, page_budget, "sh2"), 120, 150, -9))


@product("dinosaur-coloring-activity-pack-40")
def _():
    front = art_page(dino, 0.72, (340, 420), 193, 205)
    return scene_color(place(paper(300, 380, page_wordsearch, "sh2"), 120, 110, -9) + place(front, 330, 80, 5) + badge(120, 500, "40 pages"))


@product("dinosaur-coloring-pages-50")
def _():
    return scene_color(place(paper(300, 400, lambda w, h: ""), 160, 120, -12) + place(paper(300, 400, lambda w, h: ""), 330, 110, 10, 1) +
                       place(art_page(dino, 0.72, (340, 440), 193, 215), 240, 70, -1) + badge(330, 520, "50 pages"))


@product("new-year-2027-coloring-activity-pack-40")
def _():
    return scene_color(place(paper(340, 440, lambda w, h: f'<g transform="translate(170 220) scale(0.95)">{year_art()}</g>'), 230, 70, -3) + badge(540, 470, "40 pages"))


@product("cute-cats-coloring-pages-50")
def _():
    return scene_color(place(paper(300, 400, lambda w, h: ""), 190, 110, -11) +
                       place(art_page(cat, 1.0, (340, 440), 170, 230), 250, 70, 3) + badge(150, 500, "50 pages"))


@product("alphabet-a-z-animal-coloring")
def _():
    def pg(w, h):
        s = f'<g transform="translate({w/2-10} {h/2-40}) scale(0.75)">{bear_b()}</g>'
        for i, letter in enumerate("ABC"):
            x = 36 + i * ((w - 72) / 3)
            s += (f'<rect x="{x}" y="{h-70}" width="{(w-72)/3-10}" height="46" rx="10" fill="{PINK if i == 1 else WHITE}" stroke="{INK}" stroke-width="3"/>'
                  f'<text x="{x+((w-72)/3-10)/2}" y="{h-38}" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="26" fill="{INK}">{letter}</text>')
        return s
    return scene_color(place(paper(380, 470, pg), 210, 60, -2) + badge(580, 500, "52 pages"))


# ---------- hero cut-outs ----------
def hero_pieces():
    return {
        "tablet-daily": tablet("hd", 560, 400, screen_daily),
        "paper-budget": paper(300, 420, page_budget),
        "paper-dino": art_page(dino, 0.7, (330, 430), 187, 210),
        "phone-habit": phone("hh", 250, 500, screen_habit),
    }


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    xml.dom.minidom.parseString(text)  # raises if the SVG is not well-formed
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)


def main():
    for slug, fn in PRODUCTS.items():
        write(os.path.join(ROOT, "assets", "mockups", slug + ".svg"), wrap(fn()))
    for name, piece in hero_pieces().items():
        write(os.path.join(ROOT, "assets", "hero", name + ".svg"), cutout(piece))
    print("mockups:", len(PRODUCTS), "hero pieces:", len(hero_pieces()))


if __name__ == "__main__":
    main()
