#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""The Garage drawing: a shuttered garage that opens on click.

build_mobility.py imports garage_svg() and drops the result into garage/index.html.
One inline SVG in the site's line-drawing idiom: var(--fg) strokes, no fills except
var(--bg) on the shutter, which has to hide what is behind it.

Each machine is drawn in its own local coordinates with the tyres resting on y=0 and
the nose at the left, then translated and scaled into its stall.
"""

import math

FG, LINE, MUTED, BG, ACCENT = (
    'var(--fg)', 'var(--line)', 'var(--muted)', 'var(--bg)', 'var(--accent)')

W, H = 1000, 540
FLOOR = 470                      # where the machines stand
OPEN_X0, OPEN_X1 = 90, 930       # doorway
OPEN_Y0 = 250
EAVE, APEX = 150, 36
WALL_X0, WALL_X1 = 50, 950


# ---------------------------------------------------------------- wheels
def wheel(cx, cy, r, spokes=5, disc=0.0, hub=0.17, phase=0.0, sw='1.6'):
    """Tyre, rim, hub, spokes and an optional brake disc."""
    o = [f'<circle cx="{cx}" cy="{cy}" r="{r:.1f}" stroke="{FG}" stroke-width="{sw}"/>',
         f'<circle cx="{cx}" cy="{cy}" r="{r * 0.72:.1f}" stroke="{LINE}" stroke-width="1"/>']
    if disc:
        o.append(f'<circle cx="{cx}" cy="{cy}" r="{r * disc:.1f}" stroke="{LINE}" '
                 f'stroke-width="0.8" stroke-opacity=".8"/>')
    o.append(f'<circle cx="{cx}" cy="{cy}" r="{r * hub:.1f}" stroke="{FG}" stroke-width="1.1"/>')
    for i in range(spokes):
        a = phase + i * 2 * math.pi / spokes
        o.append(f'<path d="M {cx + r * hub * math.cos(a):.1f} {cy + r * hub * math.sin(a):.1f} '
                 f'L {cx + r * 0.7 * math.cos(a):.1f} {cy + r * 0.7 * math.sin(a):.1f}" '
                 f'stroke="{LINE}" stroke-width="0.9"/>')
    return o


def car():
    """Three-door hatchback, nose left. 238 long, 83 tall."""
    r, fw, rw, sill = 18, 52, 196, -18
    arch = lambda cx: f'L {cx + 26} {sill} C {cx + 26} -58 {cx - 26} -58 {cx - 26} {sill} '
    o = [
        # body
        f'<path d="M 5 {sill} L 4 -38 C 10 -47 34 -52 76 -55 '
        f'C 90 -71 108 -82 132 -83 L 190 -83 '
        f'C 209 -81 221 -70 230 -52 C 235 -43 238 -35 238 -27 L 237 {sill} '
        + arch(rw) + arch(fw) + 'Z" '
        f'stroke="{FG}" stroke-width="1.7"/>',
        # glasshouse, quarter light, pillars
        f'<path d="M 88 -53 C 99 -69 113 -78 134 -79 L 186 -79 '
        f'C 202 -78 212 -68 220 -54 Z" stroke="{LINE}" stroke-width="1.2"/>',
        f'<path d="M 93 -56 C 103 -70 116 -76 135 -77 L 184 -77 '
        f'C 199 -76 208 -67 215 -56" stroke="{LINE}" stroke-width="0.7" stroke-opacity=".75"/>',
        f'<path d="M 148 -78 L 148 -54" stroke="{FG}" stroke-width="1.3"/>',
        f'<path d="M 196 -79 L 199 -55" stroke="{LINE}" stroke-width="1"/>',
        # shut lines and handle
        f'<path d="M 148 -54 L 149 -24" stroke="{LINE}" stroke-width="1.1"/>',
        f'<path d="M 124 -45 L 141 -45" stroke="{FG}" stroke-width="1.9"/>',
        # shoulder crease and sill
        f'<path d="M 32 -44 C 90 -47 160 -48 226 -45" stroke="{LINE}" stroke-width="0.8"/>',
        f'<path d="M 74 -22 L 174 -22" stroke="{LINE}" stroke-width="1"/>',
        # mirror
        f'<path d="M 93 -55 L 84 -58 L 83 -53 L 91 -52" stroke="{FG}" stroke-width="1.2"/>',
        # bonnet shut line, grille, wiper
        f'<path d="M 12 -42 C 28 -49 52 -53 76 -55" stroke="{LINE}" stroke-width="0.8"/>',
        f'<path d="M 6 -36 L 22 -39 M 6 -33 L 20 -36" stroke="{LINE}" stroke-width="0.8"/>',
        f'<path d="M 82 -57 L 100 -62" stroke="{LINE}" stroke-width="0.9"/>',
        # roof spoiler lip and fuel flap
        f'<path d="M 190 -83 C 200 -83 206 -80 210 -75" stroke="{FG}" stroke-width="1.3"/>',
        f'<circle cx="214" cy="-40" r="5" stroke="{LINE}" stroke-width="0.8"/>',
        # bumpers and twin tips
        f'<path d="M 4 -30 C 14 -33 22 -34 30 -34" stroke="{LINE}" stroke-width="0.9"/>',
        f'<path d="M 237 -26 C 229 -27 222 -28 214 -28" stroke="{LINE}" stroke-width="0.9"/>',
        f'<path d="M 214 -19 L 224 -19 M 227 -19 L 236 -19" stroke="{FG}" stroke-width="2"/>',
        # lamps
        f'<path d="M 7 -42 L 27 -45" stroke="{ACCENT}" stroke-width="2.6"/>',
        f'<path d="M 235 -34 L 222 -36" stroke="{ACCENT}" stroke-width="2.6"/>',
    ]
    for cx in (fw, rw):
        o += wheel(cx, sill, r, spokes=5, disc=0.5, hub=0.2, phase=0.3)
    return o


def sportbike():
    """Faired sportbike, nose left. 120 long, 68 tall."""
    r, fw, rw = 18, 20, 102
    o = [
        # bodywork
        f'<path d="M 36 -38 L 26 -34 L 24 -52 L 34 -66 L 48 -68 L 52 -58 L 72 -56 L 78 -54 '
        f'L 92 -56 L 112 -50 L 106 -43 L 76 -42 L 70 -30 L 46 -30 Z" '
        f'stroke="{FG}" stroke-width="1.9"/>',
        f'<path d="M 78 -54 L 76 -42 M 52 -58 L 50 -45" stroke="{LINE}" stroke-width="1.1"/>',
        # screen, headlight, winglet, fairing vent
        f'<path d="M 34 -66 L 40 -74 L 52 -72 L 48 -68" stroke="{LINE}" stroke-width="1.1"/>',
        f'<path d="M 26 -54 L 36 -58" stroke="{ACCENT}" stroke-width="2.4"/>',
        f'<path d="M 27 -44 L 35 -44 L 33 -39 L 26 -39" stroke="{LINE}" '
        f'stroke-width="0.8" stroke-opacity=".8"/>',
        # mirror and clip-ons
        f'<path d="M 40 -58 L 54 -62 M 44 -60 L 50 -69 L 57 -68" stroke="{FG}" stroke-width="1.3"/>',
        # fork, triple clamp, caliper
        f'<path d="M 38 -50 L {fw + 3} {-r - 2} M 32 -47 L {fw - 3} {-r - 1}" '
        f'stroke="{FG}" stroke-width="1.5"/>',
        f'<path d="M 30 -56 L 42 -60 M 31 -50 L 42 -54" stroke="{FG}" stroke-width="1.2"/>',
        f'<path d="M 27 -24 L 33 -26 L 31 -19 L 25 -18" stroke="{LINE}" stroke-width="0.9"/>',
        f'<path d="M 4 -30 C 8 -42 28 -45 38 -37" stroke="{LINE}" stroke-width="1.2"/>',
        # engine, radiator, swingarm, shock
        f'<path d="M 44 -44 L 46 -30 L 68 -30 L 72 -44" stroke="{LINE}" stroke-width="1.2"/>',
        f'<path d="M 50 -42 L 50 -32 M 56 -42 L 56 -32 M 62 -42 L 62 -32" '
        f'stroke="{LINE}" stroke-width="0.7" stroke-opacity=".75"/>',
        f'<path d="M 68 -30 L {rw} {-r - 1}" stroke="{FG}" stroke-width="1.7"/>',
        f'<path d="M 72 -44 L 76 -32" stroke="{FG}" stroke-width="1.3"/>',
        # chain, sprocket, footpeg
        f'<path d="M 66 -26 L 98 -16 M 68 -31 L 99 -22" stroke="{LINE}" stroke-width="0.8"/>',
        f'<circle cx="102" cy="-18" r="7" stroke="{LINE}" stroke-width="0.9"/>',
        f'<path d="M 74 -28 L 82 -27" stroke="{FG}" stroke-width="1.3"/>',
        # can and tail
        f'<path d="M 72 -31 C 88 -29 98 -31 103 -37 L 106 -32 C 100 -25 86 -23 72 -26 Z" '
        f'stroke="{FG}" stroke-width="1.3"/>',
        f'<path d="M 110 -48 L 102 -48" stroke="{ACCENT}" stroke-width="2.2"/>',
    ]
    o += wheel(fw, -r, r, spokes=5, disc=0.56, hub=0.2, phase=0.5)
    o += wheel(rw, -r, r, spokes=5, disc=0.44, hub=0.2, phase=0.2)
    return o


def maxiscooter():
    """Maxi-scooter, nose left. 132 long, 86 tall."""
    r, fw, rw = 16, 22, 112
    o = [
        f'<path d="M 26 -32 L 30 -54 L 44 -60 L 54 -52 L 54 -32 L 78 -32 '
        f'L 82 -50 L 98 -58 L 122 -56 L 124 -44 L 116 -32 Z" '
        f'stroke="{FG}" stroke-width="1.9"/>',
        # screen, mirrors, bar
        f'<path d="M 38 -58 L 42 -84 L 56 -86" stroke="{FG}" stroke-width="1.5"/>',
        f'<path d="M 45 -60 L 48 -80 L 57 -81" stroke="{LINE}" stroke-width="1"/>',
        f'<path d="M 48 -60 L 64 -64 M 52 -62 L 58 -72 L 66 -70" stroke="{FG}" stroke-width="1.3"/>',
        # dash, keyhole, leg shield seam
        f'<path d="M 42 -62 L 54 -58" stroke="{LINE}" stroke-width="0.9"/>',
        f'<path d="M 34 -48 L 48 -44" stroke="{LINE}" stroke-width="0.8"/>',
        f'<path d="M 30 -44 L 36 -42 L 34 -36 L 28 -37" stroke="{LINE}" stroke-width="0.8"/>',
        # seat, grab rail, underseat line
        f'<path d="M 86 -52 L 106 -58 L 122 -53" stroke="{FG}" stroke-width="1.4"/>',
        f'<path d="M 92 -48 L 120 -48" stroke="{LINE}" stroke-width="0.9"/>',
        f'<path d="M 108 -58 L 118 -62 L 126 -58" stroke="{FG}" stroke-width="1.2"/>',
        f'<path d="M 84 -40 L 118 -40" stroke="{LINE}" stroke-width="0.8"/>',
        # floorboard, fork, fender, swingarm, muffler
        f'<path d="M 56 -34 L 76 -34" stroke="{LINE}" stroke-width="0.9"/>',
        f'<path d="M 44 -52 L {fw} {-r} M 38 -50 L {fw - 5} {-r + 1}" '
        f'stroke="{FG}" stroke-width="1.5"/>',
        f'<path d="M 8 -27 C 12 -37 30 -40 38 -33" stroke="{LINE}" stroke-width="1.2"/>',
        f'<path d="M 82 -32 L {rw} {-r}" stroke="{FG}" stroke-width="1.7"/>',
        f'<path d="M 92 -34 C 104 -32 112 -34 118 -38 L 120 -33 '
        f'C 112 -28 100 -27 92 -29 Z" stroke="{FG}" stroke-width="1.3"/>',
        f'<path d="M 108 -46 L 112 -34" stroke="{LINE}" stroke-width="1.1"/>',
        # lamps
        f'<path d="M 28 -46 L 36 -50" stroke="{ACCENT}" stroke-width="2.4"/>',
        f'<path d="M 123 -46 L 116 -46" stroke="{ACCENT}" stroke-width="2.2"/>',
    ]
    o += wheel(fw, -r, r, spokes=5, disc=0.52, hub=0.2, phase=0.4)
    o += wheel(rw, -r, r, spokes=5, disc=0.4, hub=0.2, phase=0.1)
    return o


def minibike():
    """Minibike: fat tyres, high bars, round lamp. Nose left, 100 long, 66 tall."""
    r, fw, rw = 17, 20, 82
    o = [
        f'<path d="M 38 -44 L 46 -50 L 58 -49 L 60 -44 L 70 -52 L 86 -49 L 86 -42 '
        f'L 58 -40 L 38 -38 Z" stroke="{FG}" stroke-width="1.9"/>',
        f'<path d="M 60 -44 L 58 -40" stroke="{LINE}" stroke-width="1.1"/>',
        f'<path d="M 40 -46 L 56 -45" stroke="{LINE}" stroke-width="0.8"/>',
        # frame, bars, grips, lamp
        f'<path d="M 36 -45 L 38 -32 L 60 -31" stroke="{FG}" stroke-width="1.4"/>',
        f'<path d="M 34 -47 L 32 -62 M 24 -64 L 42 -66" stroke="{FG}" stroke-width="1.5"/>',
        f'<path d="M 25 -65 L 30 -64 M 38 -66 L 42 -66" stroke="{FG}" stroke-width="2.2"/>',
        f'<circle cx="27" cy="-53" r="7" stroke="{ACCENT}" stroke-width="1.8"/>',
        f'<path d="M 27 -60 L 32 -58" stroke="{LINE}" stroke-width="1"/>',
        # fork with gaiters, fender and stay
        f'<path d="M 34 -47 L {fw + 1} {-r - 2}" stroke="{FG}" stroke-width="1.8"/>',
        f'<path d="M 32 -44 L 27 -36 M 30 -42 L 25 -34 M 28 -40 L 23 -32" '
        f'stroke="{LINE}" stroke-width="0.8"/>',
        f'<path d="M 7 -29 C 11 -40 28 -42 35 -35" stroke="{LINE}" stroke-width="1.3"/>',
        f'<path d="M 12 -31 L 18 -27" stroke="{LINE}" stroke-width="0.8"/>',
        # engine with fins, chain guard, swingarm, shock, peg
        f'<path d="M 42 -38 L 44 -26 L 60 -26 L 60 -38 Z" stroke="{LINE}" stroke-width="1.2"/>',
        f'<path d="M 44 -35 L 58 -35 M 44 -32 L 58 -32 M 44 -29 L 58 -29" '
        f'stroke="{LINE}" stroke-width="0.7" stroke-opacity=".8"/>',
        f'<path d="M 58 -31 L {rw} {-r - 1}" stroke="{FG}" stroke-width="1.7"/>',
        f'<path d="M 62 -30 L 78 -22 L 78 -18 L 62 -26 Z" stroke="{LINE}" stroke-width="0.9"/>',
        f'<path d="M 82 -42 L 78 -30" stroke="{FG}" stroke-width="1.4"/>',
        f'<path d="M 56 -27 L 64 -26" stroke="{FG}" stroke-width="1.3"/>',
        # upswept pipe with heat shield, tail lamp
        f'<path d="M 60 -27 C 70 -26 78 -28 86 -33 L 88 -29 '
        f'C 80 -23 70 -22 60 -23 Z" stroke="{FG}" stroke-width="1.3"/>',
        f'<path d="M 68 -27 L 80 -30" stroke="{LINE}" stroke-width="0.8"/>',
        f'<path d="M 88 -45 L 84 -45" stroke="{ACCENT}" stroke-width="2"/>',
    ]
    o += wheel(fw, -r, r, spokes=8, disc=0.0, hub=0.17, phase=0.2, sw='1.9')
    o += wheel(rw, -r, r, spokes=8, disc=0.0, hub=0.17, phase=0.4, sw='1.9')
    return o


# stall: (x at the nose, drawn length, scale, shape)
K = 1.2
STALLS = [(115, 238, car), (431, 120, sportbike), (605, 132, maxiscooter), (793, 100, minibike)]


def garage_svg(labels=('Golf GTI', 'S 1000 RR', 'T-MAX 560', 'Monkey 125')):
    door_h = FLOOR - OPEN_Y0
    o = []

    # ---- shell ----------------------------------------------------------
    o.append(f'<path d="M 16 {EAVE} L 500 {APEX} L 984 {EAVE}" stroke="{FG}" stroke-width="2"/>')
    o.append(f'<path d="M 44 {EAVE + 13} L 500 {APEX + 15} L 956 {EAVE + 13}" '
             f'stroke="{LINE}" stroke-width="1.1"/>')
    o.append(f'<path d="M {WALL_X0} {EAVE} L {WALL_X0} {FLOOR} M {WALL_X1} {EAVE} '
             f'L {WALL_X1} {FLOOR}" stroke="{FG}" stroke-width="1.8"/>')
    o.append(f'<path d="M {WALL_X0} {EAVE} L {WALL_X1} {EAVE}" stroke="{FG}" stroke-width="1.4"/>')
    o.append(f'<path d="M {OPEN_X0} {OPEN_Y0} L {OPEN_X0} {FLOOR} M {OPEN_X1} {OPEN_Y0} '
             f'L {OPEN_X1} {FLOOR} M {OPEN_X0} {OPEN_Y0} L {OPEN_X1} {OPEN_Y0}" '
             f'stroke="{FG}" stroke-width="1.6"/>')
    o.append(f'<path d="M 470 {EAVE - 42} L 500 {EAVE - 62} L 530 {EAVE - 42} Z" '
             f'stroke="{LINE}" stroke-width="1.2"/>')
    o.append(f'<text x="500" y="{OPEN_Y0 - 22}" text-anchor="middle" class="g-sign">GARAGE</text>')
    o.append(f'<path d="M 0 {FLOOR} L {W} {FLOOR}" stroke="{FG}" stroke-width="1.4"/>')

    # ---- inside ---------------------------------------------------------
    inner = [f'<path d="M {OPEN_X0 + 16} {OPEN_Y0 + 20} L {OPEN_X1 - 16} {OPEN_Y0 + 20}" '
             f'stroke="{LINE}" stroke-width="1"/>']
    for lx in (300, 700):
        inner.append(f'<path d="M {lx} {OPEN_Y0} L {lx} {OPEN_Y0 + 24}" stroke="{LINE}" stroke-width="1"/>')
        inner.append(f'<path d="M {lx - 13} {OPEN_Y0 + 36} L {lx - 5} {OPEN_Y0 + 24} '
                     f'L {lx + 5} {OPEN_Y0 + 24} L {lx + 13} {OPEN_Y0 + 36} Z" '
                     f'stroke="{FG}" stroke-width="1.2"/>')
        inner.append(f'<path d="M {lx - 9} {OPEN_Y0 + 41} L {lx + 9} {OPEN_Y0 + 41}" '
                     f'stroke="{ACCENT}" stroke-width="1.6" stroke-opacity=".65"/>')
    for x, _, shape in STALLS:
        inner.append(f'<g transform="translate({x} {FLOOR}) scale({K})">'
                     + ''.join(shape()) + '</g>')
    o.append('<g clip-path="url(#g-door)"><g class="g-inner">' + ''.join(inner) + '</g>')

    # ---- shutter --------------------------------------------------------
    door = [f'<rect x="{OPEN_X0}" y="{OPEN_Y0}" width="{OPEN_X1 - OPEN_X0}" height="{door_h}" '
            f'fill="{BG}" stroke="{FG}" stroke-width="1.6"/>']
    for i in range(1, 10):
        y = OPEN_Y0 + i * door_h / 10
        door.append(f'<path d="M {OPEN_X0} {y:.1f} L {OPEN_X1} {y:.1f}" stroke="{LINE}" stroke-width="1"/>')
    for i in range(4):
        door.append(f'<rect x="{372 + i * 72}" y="{OPEN_Y0 + door_h * 0.2:.0f}" width="48" height="20" '
                    f'rx="2" stroke="{LINE}" stroke-width="1"/>')
    door.append(f'<path d="M 468 {FLOOR - 24} L 532 {FLOOR - 24}" stroke="{FG}" stroke-width="2.8"/>')
    o.append('<g class="g-door">' + ''.join(door) + '</g></g>')

    # ---- labels on the apron -------------------------------------------
    for (x, length, _), name in zip(STALLS, labels):
        o.append(f'<text x="{x + length * K / 2:.0f}" y="{FLOOR + 32}" text-anchor="middle" '
                 f'class="g-label">{name}</text>')

    return (f'<svg class="garage" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" '
            f'role="img" aria-label="차고 선 드로잉. 누르면 셔터가 열리고 안에 세워둔 차와 오토바이가 보입니다." '
            f'fill="none" stroke="{FG}" stroke-linejoin="round" stroke-linecap="round">'
            f'<defs><clipPath id="g-door"><rect x="{OPEN_X0}" y="{OPEN_Y0}" '
            f'width="{OPEN_X1 - OPEN_X0}" height="{door_h}"/></clipPath></defs>'
            + ''.join(o) + '</svg>')


GARAGE_CSS = f"""
  .garage-wrap {{ padding-block: 28px 0; }}
  .garage-btn {{
    display: block; width: 100%; padding: 0; border: 0; background: none;
    cursor: pointer; color: inherit; -webkit-tap-highlight-color: transparent;
  }}
  .garage-btn:focus-visible {{ outline: 2px solid var(--accent); outline-offset: 6px; border-radius: 4px; }}
  .garage {{ display: block; width: 100%; height: auto; overflow: visible; }}
  .garage .g-sign {{
    font-family: var(--body); font-size: 15px; font-weight: 400; letter-spacing: .34em;
    fill: var(--muted); stroke: none;
  }}
  .garage .g-label {{
    font-family: var(--body); font-size: 12px; letter-spacing: .08em; fill: var(--muted);
    stroke: none; opacity: 0; transition: opacity .35s ease .5s;
  }}
  .garage .g-door {{ transition: transform 1.05s cubic-bezier(.33,.9,.2,1); }}
  .garage-btn[aria-expanded="true"] .g-door {{ transform: translateY({-(FLOOR - OPEN_Y0) - 2}px); }}
  .garage-btn[aria-expanded="true"] .g-label {{ opacity: 1; }}
  .garage-hint {{ margin: 12px 0 0; font-size: 13px; color: var(--muted); letter-spacing: .02em; }}
  @media (prefers-reduced-motion: reduce) {{
    .garage .g-door, .garage .g-label {{ transition: none; }}
  }}
"""
