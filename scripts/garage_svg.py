#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""The Garage drawing: a shuttered garage that opens on click.

build_mobility.py imports garage_svg() and drops the result into garage/index.html.
One inline SVG in the site's line-drawing idiom: var(--fg) strokes, no fills except
var(--bg) on the shutter, which has to hide what is behind it.

Each machine is drawn in its own local coordinates with the tyres resting on y=0 and
the nose at the left, then translated and scaled into its stall.
"""

FG, LINE, MUTED, BG, ACCENT = (
    'var(--fg)', 'var(--line)', 'var(--muted)', 'var(--bg)', 'var(--accent)')

W, H = 1000, 540
FLOOR = 470                      # where the machines stand
OPEN_X0, OPEN_X1 = 90, 930       # doorway
OPEN_Y0 = 250
EAVE, APEX = 150, 36
WALL_X0, WALL_X1 = 50, 950


def car():
    """Three-door hatchback, nose left. 238 long, 83 tall."""
    r, fw, rw, sill = 18, 52, 196, -18
    arch = lambda cx: (f'L {cx + 26} {sill} C {cx + 26} -58 {cx - 26} -58 {cx - 26} {sill} ')
    o = [
        f'<path d="M 5 {sill} L 4 -38 C 10 -47 34 -52 76 -55 '
        f'C 90 -71 108 -82 132 -83 L 190 -83 '
        f'C 209 -81 221 -70 230 -52 C 235 -43 238 -35 238 -27 L 237 {sill} '
        + arch(rw) + arch(fw) + 'Z" '
        f'stroke="{FG}" stroke-width="1.6"/>',
        f'<path d="M 88 -53 C 99 -69 113 -78 134 -79 L 186 -79 '
        f'C 202 -78 212 -68 220 -54 Z" stroke="{LINE}" stroke-width="1.1"/>',
        f'<path d="M 148 -79 L 148 -54" stroke="{LINE}" stroke-width="1.1"/>',
        f'<path d="M 148 -54 L 148 -24" stroke="{LINE}" stroke-width="1"/>',
        f'<path d="M 124 -44 L 140 -44" stroke="{FG}" stroke-width="1.8"/>',
        f'<path d="M 92 -53 L 84 -57" stroke="{FG}" stroke-width="1.4"/>',
        f'<path d="M 7 -42 L 27 -45" stroke="{ACCENT}" stroke-width="2.6"/>',
        f'<path d="M 235 -34 L 222 -36" stroke="{ACCENT}" stroke-width="2.6"/>',
    ]
    for cx in (fw, rw):
        o.append(f'<circle cx="{cx}" cy="{sill}" r="{r}" stroke="{FG}" stroke-width="1.6"/>')
        o.append(f'<circle cx="{cx}" cy="{sill}" r="10" stroke="{LINE}" stroke-width="1"/>')
    return o


def sportbike():
    """Faired sportbike, nose left. One silhouette, 120 long, 68 tall."""
    r, fw, rw = 18, 20, 102
    o = [
        f'<path d="M 36 -38 L 26 -34 L 24 -52 L 34 -66 L 48 -68 L 52 -58 '
        f'L 72 -56 L 78 -54 L 92 -56 L 112 -50 L 106 -43 L 76 -42 '
        f'L 70 -30 L 46 -30 Z" stroke="{FG}" stroke-width="1.7"/>',
        f'<path d="M 78 -54 L 76 -42 M 52 -58 L 50 -45" stroke="{LINE}" stroke-width="1.1"/>',
        f'<path d="M 46 -30 L 48 -42 L 70 -42" stroke="{LINE}" stroke-width="1.1"/>',
        f'<path d="M 110 -48 L 102 -48" stroke="{ACCENT}" stroke-width="2.2"/>',
        f'<path d="M 40 -58 L 54 -62" stroke="{FG}" stroke-width="1.4"/>',
        f'<path d="M 38 -50 L {fw + 3} {-r - 2} M 32 -47 L {fw - 3} {-r - 1}" '
        f'stroke="{FG}" stroke-width="1.5"/>',
        f'<path d="M 4 -30 C 8 -42 28 -45 38 -37" stroke="{LINE}" stroke-width="1.2"/>',
        f'<path d="M 68 -30 L {rw} {-r - 1}" stroke="{FG}" stroke-width="1.6"/>',
        f'<path d="M 70 -31 L 86 -29 L 96 -35" stroke="{FG}" stroke-width="1.4"/>',
        f'<path d="M 26 -54 L 36 -58" stroke="{ACCENT}" stroke-width="2.4"/>',
    ]
    for cx in (fw, rw):
        o.append(f'<circle cx="{cx}" cy="{-r}" r="{r}" stroke="{FG}" stroke-width="1.6"/>')
        o.append(f'<circle cx="{cx}" cy="{-r}" r="9" stroke="{LINE}" stroke-width="1"/>')
    return o


def maxiscooter():
    """Maxi-scooter, nose left. One silhouette, 132 long, 86 tall."""
    r, fw, rw = 16, 22, 112
    o = [
        f'<path d="M 26 -32 L 30 -54 L 44 -60 L 54 -52 L 54 -32 L 78 -32 '
        f'L 82 -50 L 98 -58 L 122 -56 L 124 -44 L 116 -32 Z" '
        f'stroke="{FG}" stroke-width="1.7"/>',
        f'<path d="M 86 -52 L 106 -58 L 122 -53" stroke="{FG}" stroke-width="1.4"/>',
        f'<path d="M 38 -58 L 42 -84 L 56 -86" stroke="{FG}" stroke-width="1.5"/>',
        f'<path d="M 45 -60 L 48 -80 L 57 -81" stroke="{LINE}" stroke-width="1"/>',
        f'<path d="M 123 -46 L 116 -46" stroke="{ACCENT}" stroke-width="2.2"/>',
        f'<path d="M 48 -60 L 64 -64" stroke="{FG}" stroke-width="1.4"/>',
        f'<path d="M 44 -52 L {fw} {-r}" stroke="{FG}" stroke-width="1.6"/>',
        f'<path d="M 82 -32 L {rw} {-r}" stroke="{FG}" stroke-width="1.6"/>',
        f'<path d="M 8 -27 C 12 -37 28 -39 36 -32" stroke="{LINE}" stroke-width="1.2"/>',
        f'<path d="M 28 -46 L 36 -50" stroke="{ACCENT}" stroke-width="2.4"/>',
    ]
    for cx in (fw, rw):
        o.append(f'<circle cx="{cx}" cy="{-r}" r="{r}" stroke="{FG}" stroke-width="1.6"/>')
        o.append(f'<circle cx="{cx}" cy="{-r}" r="8" stroke="{LINE}" stroke-width="1"/>')
    return o


def minibike():
    """Minibike, nose left. One silhouette, 100 long, 66 tall."""
    r, fw, rw = 17, 20, 82
    o = [
        f'<path d="M 38 -44 L 46 -50 L 58 -49 L 60 -44 L 70 -52 L 86 -49 '
        f'L 86 -42 L 58 -40 L 38 -38 Z" stroke="{FG}" stroke-width="1.7"/>',
        f'<path d="M 60 -44 L 58 -40" stroke="{LINE}" stroke-width="1.1"/>',
        f'<path d="M 36 -45 L 38 -32 L 60 -31" stroke="{FG}" stroke-width="1.4"/>',
        f'<path d="M 42 -38 L 44 -26 L 60 -26 L 60 -38" stroke="{LINE}" stroke-width="1.2"/>',
        f'<path d="M 34 -47 L 32 -62 M 25 -64 L 43 -66" stroke="{FG}" stroke-width="1.5"/>',
        f'<circle cx="27" cy="-53" r="7" stroke="{ACCENT}" stroke-width="1.8"/>',
        f'<path d="M 34 -47 L {fw + 1} {-r - 2}" stroke="{FG}" stroke-width="1.8"/>',
        f'<path d="M 60 -30 L {rw} {-r - 1}" stroke="{FG}" stroke-width="1.6"/>',
        f'<path d="M 82 -42 L 78 -31" stroke="{LINE}" stroke-width="1.2"/>',
        f'<path d="M 60 -28 L 74 -27 L 84 -33" stroke="{FG}" stroke-width="1.4"/>',
        f'<path d="M 7 -29 C 11 -40 28 -42 35 -35" stroke="{LINE}" stroke-width="1.2"/>',
    ]
    for cx in (fw, rw):
        o.append(f'<circle cx="{cx}" cy="{-r}" r="{r}" stroke="{FG}" stroke-width="1.9"/>')
        o.append(f'<circle cx="{cx}" cy="{-r}" r="9" stroke="{LINE}" stroke-width="1"/>')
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
