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

W, H = 1020, 540   # the mass is centred on 510, so the two piers come out equal
FLOOR = 470                      # where the machines stand
OPEN_X0, OPEN_X1 = 90, 930       # doorway
OPEN_Y0 = 250
WALL_X0, WALL_X1 = 50, 970       # 40 of pier either side of the opening
TOP = 94                         # parapet; the roof is flat
PANELS = 15                      # glass panels across the elevation
RIB_X0, RIB_X1 = 178, 842        # the ribbon window
RIB_Y0, RIB_Y1 = 152, 184


# Real dimensions, so the six stand in true relation to one another.
# One drawing unit = 1/18 of a metre (the Golf is 238 units for its 4,289 mm).
#
#   Golf GTI Mk8.5   4,289 x 1,472 mm, wheelbase 2,631, 235/35 R19 (647 mm o.d.)
#   Volvo XC60 B6    4,708 x 1,658 mm, wheelbase 2,865, 255/40 R20 (712 mm o.d.)
#   BMW S 1000 RR    2,073 x 1,205 mm, wheelbase 1,457, seat 824, 120/70-17 + 190/55-17
#   Yamaha T-MAX 560 2,195 x 1,415 mm, wheelbase 1,575, seat 800, 120/70-15 + 160/60-15
#   Honda Monkey 125 1,710 x 1,030 mm, wheelbase 1,145, seat 775, 120/80-12 + 130/80-12
#
# Shapes are drawn here rather than traced off the makers' own drawings; the numbers
# above fix the proportions, the line work is this file's.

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
    """Golf GTI Mk8.5. 238 long, 82 tall, wheelbase 146, 19-inch wheels."""
    r, fw, rw, sill = 18, 49, 195, -18
    arch = lambda cx: f'L {cx + 23} {sill} C {cx + 23} -56 {cx - 23} -56 {cx - 23} {sill} '
    o = [
        # body: valence, bumper, bonnet, screen, roof, hatch, rear bumper
        f'<path d="M 11 -15 C 4 -19 2 -25 3 -32 '
        f'C 5 -42 10 -49 20 -51 C 40 -54 60 -56 78 -57 '
        f'C 92 -71 104 -80 122 -82 L 190 -82 '
        f'C 205 -81 213 -76 219 -68 C 227 -57 232 -46 234 -36 '
        f'C 235 -27 233 -20 227 -15 L 220 {sill} '
        + arch(rw) + arch(fw) + f'L 11 {sill} Z" stroke="{FG}" stroke-width="1.7"/>',
        # glasshouse: screen, side glass, quarter light
        f'<path d="M 84 -57 C 96 -70 106 -77 123 -79 L 185 -79 '
        f'C 198 -78 206 -73 212 -65 Z" stroke="{LINE}" stroke-width="1.2"/>',
        f'<path d="M 89 -58 C 99 -70 109 -75 124 -77 L 183 -77 '
        f'C 195 -76 202 -71 207 -65" stroke="{LINE}" stroke-width="0.7" stroke-opacity=".7"/>',
        f'<path d="M 146 -78 L 146 -57" stroke="{FG}" stroke-width="1.3"/>',
        f'<path d="M 188 -79 L 192 -60" stroke="{LINE}" stroke-width="1"/>',
        # door shut line, handle, mirror
        f'<path d="M 146 -57 L 147 -22" stroke="{LINE}" stroke-width="1.1"/>',
        f'<path d="M 122 -47 L 139 -47" stroke="{FG}" stroke-width="1.9"/>',
        f'<path d="M 88 -58 L 79 -61 L 78 -56 L 86 -55" stroke="{FG}" stroke-width="1.2"/>',
        # bonnet shut, shoulder crease, rocker, wheel-arch lips
        f'<path d="M 14 -47 C 34 -51 56 -54 78 -56" stroke="{LINE}" stroke-width="0.8"/>',
        f'<path d="M 26 -45 C 90 -48 160 -49 226 -46" stroke="{LINE}" stroke-width="0.8"/>',
        f'<path d="M 72 -22 L 172 -22" stroke="{LINE}" stroke-width="1"/>',
        # grille slats, wiper, spoiler lip, fuel flap
        f'<path d="M 5 -36 L 20 -39 M 5 -33 L 18 -36" stroke="{LINE}" stroke-width="0.8"/>',
        f'<path d="M 80 -59 L 98 -64" stroke="{LINE}" stroke-width="0.9"/>',
        f'<path d="M 190 -82 C 200 -82 207 -79 212 -74" stroke="{FG}" stroke-width="1.3"/>',
        f'<circle cx="212" cy="-40" r="5" stroke="{LINE}" stroke-width="0.8"/>',
        # twin tailpipes
        f'<path d="M 204 -17 L 212 -17 M 216 -17 L 224 -17" stroke="{FG}" stroke-width="2"/>',
        # lamps
        f'<path d="M 6 -44 L 26 -47" stroke="{ACCENT}" stroke-width="2.6"/>',
        f'<path d="M 232 -33 L 219 -35" stroke="{ACCENT}" stroke-width="2.6"/>',
    ]
    for cx in (fw, rw):
        o += wheel(cx, sill, r, spokes=5, disc=0.5, hub=0.2, phase=0.3)
    return o


def suv():
    """Volvo XC60 B6 Winter Edition. 262 long, 92 tall, wheelbase 159, 20-inch wheels."""
    r, fw, rw, sill = 20, 53, 212, -20
    arch = lambda cx: f'L {cx + 25} {sill} C {cx + 25} -62 {cx - 25} -62 {cx - 25} {sill} '
    o = [
        # body: upright nose, long bonnet, screen, roof, near-vertical tailgate
        f'<path d="M 12 {sill} C 6 -24 3 -30 4 -38 '
        f'C 5 -48 8 -55 16 -58 C 40 -62 70 -64 90 -66 '
        f'C 104 -80 114 -88 130 -90 L 212 -91 '
        f'C 226 -90 234 -86 240 -78 C 248 -68 254 -54 257 -42 '
        f'C 259 -32 258 -26 252 {sill} L 246 {sill} '
        + arch(rw) + arch(fw) + f'L 12 {sill} Z" stroke="{FG}" stroke-width="1.7"/>',
        # glasshouse over a high, level waist
        f'<path d="M 96 -66 C 108 -79 116 -86 131 -88 L 208 -88 '
        f'C 220 -87 226 -82 230 -74 L 232 -66 Z" stroke="{LINE}" stroke-width="1.2"/>',
        f'<path d="M 152 -88 L 152 -66" stroke="{FG}" stroke-width="1.3"/>',
        f'<path d="M 200 -88 L 203 -66" stroke="{LINE}" stroke-width="1"/>',
        # roof rails
        f'<path d="M 132 -94 L 210 -95 M 136 -91 L 136 -94 M 206 -91 L 206 -95" '
        f'stroke="{FG}" stroke-width="1.2"/>',
        # door shut lines, handles, mirror
        f'<path d="M 152 -66 L 153 -24 M 203 -66 L 204 -44" stroke="{LINE}" stroke-width="1.1"/>',
        f'<path d="M 126 -58 L 142 -58 M 178 -58 L 192 -58" stroke="{FG}" stroke-width="1.9"/>',
        f'<path d="M 98 -66 L 89 -69 L 88 -63 L 96 -62" stroke="{FG}" stroke-width="1.2"/>',
        # bonnet shut, shoulder, lower cladding
        f'<path d="M 16 -56 C 40 -60 66 -63 90 -65" stroke="{LINE}" stroke-width="0.8"/>',
        f'<path d="M 30 -52 C 100 -54 180 -55 252 -52" stroke="{LINE}" stroke-width="0.8"/>',
        f'<path d="M 78 -27 L 187 -27" stroke="{LINE}" stroke-width="1"/>',
        f'<path d="M 4 -27 L 14 -25 M 256 -28 L 246 -26" stroke="{LINE}" stroke-width="0.9"/>',
        # grille slats, wiper
        f'<path d="M 5 -42 L 14 -44 M 5 -38 L 13 -39 M 5 -34 L 13 -34" '
        f'stroke="{LINE}" stroke-width="0.8"/>',
        f'<path d="M 92 -67 L 110 -72" stroke="{LINE}" stroke-width="0.9"/>',
        # Thor's hammer headlamp, tall tail lamp up the D-pillar
        f'<path d="M 6 -50 L 26 -53" stroke="{ACCENT}" stroke-width="2.6"/>',
        f'<path d="M 241 -78 C 248 -68 252 -58 254 -48" stroke="{ACCENT}" stroke-width="2.6"/>',
    ]
    for cx in (fw, rw):
        o += wheel(cx, sill, r, spokes=5, disc=0.5, hub=0.2, phase=0.6)
    return o


def sportbike():
    """BMW S 1000 RR. 115 long, 67 tall, wheelbase 81, seat 46."""
    fr, rr, fw, rw = 17, 18, 17, 98
    o = [
        # upper fairing, screen, tank, seat, tail: one running line
        f'<path d="M 6 -40 C 6 -52 12 -60 22 -63 L 34 -66 '
        f'C 40 -62 44 -58 50 -57 L 66 -56 C 72 -55 76 -52 80 -49 '
        f'L 94 -50 C 106 -50 113 -48 115 -45 '
        f'L 106 -41 L 82 -41 L 72 -40 '
        f'C 68 -31 61 -25 51 -24 L 24 -25 '
        f'C 13 -27 6 -32 6 -40 Z" stroke="{FG}" stroke-width="1.8"/>',
        f'<path d="M 18 -56 C 16 -44 18 -34 24 -28" stroke="{LINE}" stroke-width="1"/>',
        f'<path d="M 30 -50 L 40 -48 L 38 -40 L 28 -41" stroke="{LINE}" '
        f'stroke-width="0.8" stroke-opacity=".8"/>',
        # screen and tank seam
        f'<path d="M 22 -63 C 24 -70 32 -73 40 -71 L 34 -66" stroke="{LINE}" stroke-width="1.1"/>',
        f'<path d="M 50 -57 L 50 -44 M 80 -49 L 80 -41" stroke="{LINE}" stroke-width="1"/>',
        # clip-ons, mirror, triple clamp
        f'<path d="M 34 -60 L 46 -63 M 36 -62 L 42 -70 L 50 -69" stroke="{FG}" stroke-width="1.3"/>',
        f'<path d="M 22 -58 L 32 -61 M 23 -52 L 32 -55" stroke="{FG}" stroke-width="1.2"/>',
        # fork legs and front brake
        f'<path d="M 29 -54 L {fw + 3} {-fr - 1} M 24 -51 L {fw - 3} {-fr}" '
        f'stroke="{FG}" stroke-width="1.5"/>',
        f'<path d="M 22 -24 L 28 -26 L 26 -18 L 20 -17" stroke="{LINE}" stroke-width="0.9"/>',
        # engine and radiator
        f'<path d="M 36 -40 L 38 -26 L 62 -26 L 66 -42" stroke="{LINE}" stroke-width="1.2"/>',
        f'<path d="M 42 -38 L 42 -28 M 48 -38 L 48 -28 M 54 -38 L 54 -28" '
        f'stroke="{LINE}" stroke-width="0.7" stroke-opacity=".75"/>',
        # swingarm, shock, chain, sprocket, peg
        f'<path d="M 64 -27 L {rw} {-rr - 1}" stroke="{FG}" stroke-width="1.7"/>',
        f'<path d="M 68 -42 L 72 -30" stroke="{FG}" stroke-width="1.3"/>',
        f'<path d="M 62 -23 L 94 -14 M 64 -28 L 95 -20" stroke="{LINE}" stroke-width="0.8"/>',
        f'<circle cx="{rw}" cy="{-rr}" r="7" stroke="{LINE}" stroke-width="0.9"/>',
        f'<path d="M 70 -25 L 78 -24" stroke="{FG}" stroke-width="1.3"/>',
        # silencer under the tail
        f'<path d="M 70 -28 C 84 -26 94 -28 100 -34 L 103 -29 '
        f'C 96 -22 82 -20 70 -23 Z" stroke="{FG}" stroke-width="1.3"/>',
        # lamps
        f'<path d="M 8 -52 L 18 -56" stroke="{ACCENT}" stroke-width="2.4"/>',
        f'<path d="M 113 -45 L 105 -44" stroke="{ACCENT}" stroke-width="2.2"/>',
    ]
    o += wheel(fw, -fr, fr, spokes=5, disc=0.56, hub=0.2, phase=0.5)
    o += wheel(rw, -rr, rr, spokes=5, disc=0.4, hub=0.2, phase=0.2)
    return o


def maxiscooter():
    """Yamaha T-MAX 560. 122 long, 78 tall with the screen down, wheelbase 87, seat 44."""
    fr, rr, fw, rw = 15, 16, 17, 104
    o = [
        # front shield, floorboard, rear body: the step-through line
        f'<path d="M 14 -30 C 11 -42 14 -52 22 -56 L 34 -58 '
        f'C 41 -55 44 -49 44 -42 L 46 -29 L 68 -28 '
        f'C 70 -36 74 -41 82 -44 L 100 -46 C 112 -46 118 -43 118 -37 '
        f'L 114 -27 L 92 -25 L 70 -24 L 46 -25 L 16 -26 Z" '
        f'stroke="{FG}" stroke-width="1.8"/>',
        # seat, grab rail, tail
        f'<path d="M 74 -44 C 86 -50 104 -50 116 -44" stroke="{FG}" stroke-width="1.5"/>',
        f'<path d="M 100 -50 L 112 -54 L 122 -48 L 120 -40" stroke="{FG}" stroke-width="1.4"/>',
        f'<path d="M 80 -40 L 114 -39" stroke="{LINE}" stroke-width="0.8"/>',
        # screen, dash, mirrors
        f'<path d="M 26 -57 C 25 -68 30 -75 38 -78" stroke="{FG}" stroke-width="1.6"/>',
        f'<path d="M 33 -58 C 32 -66 36 -72 42 -74" stroke="{LINE}" stroke-width="1"/>',
        f'<path d="M 32 -57 L 44 -54" stroke="{LINE}" stroke-width="0.9"/>',
        f'<path d="M 38 -56 L 52 -59 M 40 -60 L 46 -68 L 54 -66" stroke="{FG}" stroke-width="1.3"/>',
        # leg-shield seam, indicator, floorboard edge
        f'<path d="M 20 -46 L 36 -42" stroke="{LINE}" stroke-width="0.8"/>',
        f'<path d="M 17 -41 L 24 -39 L 22 -34 L 16 -35" stroke="{LINE}" stroke-width="0.8"/>',
        f'<path d="M 46 -29 L 66 -28" stroke="{LINE}" stroke-width="0.9"/>',
        # fork, front fender, swingarm, muffler
        f'<path d="M 34 -48 L {fw + 2} {-fr} M 29 -46 L {fw - 4} {-fr + 1}" '
        f'stroke="{FG}" stroke-width="1.5"/>',
        f'<path d="M 4 -24 C 7 -34 24 -37 32 -31" stroke="{LINE}" stroke-width="1.2"/>',
        f'<path d="M 70 -27 L {rw} {-rr}" stroke="{FG}" stroke-width="1.7"/>',
        f'<path d="M 100 -40 L 104 -28" stroke="{LINE}" stroke-width="1.1"/>',
        f'<path d="M 84 -28 C 96 -26 104 -28 110 -32 L 112 -27 '
        f'C 104 -22 92 -21 84 -23 Z" stroke="{FG}" stroke-width="1.3"/>',
        # lamps
        f'<path d="M 16 -47 L 25 -51" stroke="{ACCENT}" stroke-width="2.4"/>',
        f'<path d="M 120 -43 L 113 -43" stroke="{ACCENT}" stroke-width="2.2"/>',
    ]
    o += wheel(fw, -fr, fr, spokes=5, disc=0.52, hub=0.2, phase=0.4)
    o += wheel(rw, -rr, rr, spokes=5, disc=0.4, hub=0.2, phase=0.1)
    return o


def minibike():
    """Honda Monkey 125. 95 long, 57 tall, wheelbase 63, seat 43, 12-inch wheels."""
    fr, rr, fw, rw = 14, 14, 15, 79
    o = [
        # peanut tank
        f'<path d="M 32 -40 C 36 -46 44 -47 50 -45 L 52 -37 '
        f'L 34 -34 Z" stroke="{FG}" stroke-width="1.8"/>',
        # banana seat
        f'<path d="M 50 -43 C 58 -47 72 -47 80 -43 L 80 -38 L 52 -37 Z" '
        f'stroke="{FG}" stroke-width="1.8"/>',
        # backbone frame and rear loop
        f'<path d="M 30 -41 C 33 -34 34 -30 36 -28 L 56 -27" stroke="{FG}" stroke-width="1.5"/>',
        f'<path d="M 80 -40 L 78 -29" stroke="{FG}" stroke-width="1.4"/>',
        # high bars with grips, round lamp, mirror stalk
        f'<path d="M 28 -43 L 26 -55 M 18 -57 L 36 -59" stroke="{FG}" stroke-width="1.6"/>',
        f'<path d="M 19 -58 L 24 -57 M 32 -59 L 36 -59" stroke="{FG}" stroke-width="2.4"/>',
        f'<circle cx="22" cy="-47" r="7" stroke="{ACCENT}" stroke-width="1.9"/>',
        f'<path d="M 22 -54 L 27 -52" stroke="{LINE}" stroke-width="1"/>',
        # upside-down fork with gaiters, fender and stay
        f'<path d="M 28 -43 L {fw + 1} {-fr - 1}" stroke="{FG}" stroke-width="1.9"/>',
        f'<path d="M 26 -40 L 22 -33 M 25 -37 L 21 -30 M 24 -34 L 20 -27" '
        f'stroke="{LINE}" stroke-width="0.8"/>',
        f'<path d="M 4 -25 C 7 -34 22 -36 28 -30" stroke="{LINE}" stroke-width="1.3"/>',
        # engine with cooling fins, chain guard, twin shock, peg
        f'<path d="M 36 -34 L 38 -21 L 54 -21 L 54 -34 Z" stroke="{LINE}" stroke-width="1.2"/>',
        f'<path d="M 38 -31 L 52 -31 M 38 -28 L 52 -28 M 38 -25 L 52 -25" '
        f'stroke="{LINE}" stroke-width="0.7" stroke-opacity=".8"/>',
        f'<path d="M 56 -27 L {rw} {-rr - 1}" stroke="{FG}" stroke-width="1.7"/>',
        f'<path d="M 58 -26 L 74 -19 L 74 -15 L 58 -22 Z" stroke="{LINE}" stroke-width="0.9"/>',
        f'<path d="M 50 -23 L 58 -22" stroke="{FG}" stroke-width="1.3"/>',
        # upswept pipe with heat shield
        f'<path d="M 54 -23 C 64 -22 72 -24 80 -29 L 82 -25 '
        f'C 74 -19 64 -18 54 -19 Z" stroke="{FG}" stroke-width="1.3"/>',
        f'<path d="M 62 -23 L 74 -26" stroke="{LINE}" stroke-width="0.8"/>',
        f'<path d="M 84 -39 L 80 -39" stroke="{ACCENT}" stroke-width="2"/>',
    ]
    o += wheel(fw, -fr, fr, spokes=8, disc=0.5, hub=0.17, phase=0.2, sw='1.9')
    o += wheel(rw, -rr, rr, spokes=8, disc=0.44, hub=0.17, phase=0.4, sw='1.9')
    return o


def roadbike():
    """Tsubasa Crow, a carbon road bike. 93 long, 58 to the saddle, wheelbase 55,
    700c x 28 (678 mm o.d.). Geometry from a large road frame: the Crow is custom-built,
    so no single published chart exists."""
    r, fw, rw = 19, 19, 74
    bb = (52, -15)                      # bottom bracket
    ht_t, ht_b = (31, -47), (34, -37)   # head tube top and bottom
    st_t = (61, -45)                    # seat cluster
    o = [
        # frame: down tube, seat tube, top tube, head tube, stays
        f'<path d="M {bb[0]} {bb[1]} L {ht_b[0]} {ht_b[1]} '
        f'M {bb[0]} {bb[1]} L {st_t[0]} {st_t[1]} '
        f'M {ht_t[0]} {ht_t[1]} L {st_t[0]} {st_t[1]} '
        f'M {ht_t[0]} {ht_t[1]} L {ht_b[0]} {ht_b[1]} '
        f'M {bb[0]} {bb[1]} L {rw} {-r} '
        f'M {st_t[0]} {st_t[1]} L {rw} {-r}" stroke="{FG}" stroke-width="1.6"/>',
        # fork with a slight rake
        f'<path d="M {ht_b[0]} {ht_b[1]} C 30 -32 24 -25 {fw} {-r}" '
        f'stroke="{FG}" stroke-width="1.6"/>',
        # seatpost and saddle
        f'<path d="M {st_t[0]} {st_t[1]} L 64 -57" stroke="{FG}" stroke-width="1.4"/>',
        f'<path d="M 56 -58 C 62 -60 70 -60 74 -58 L 72 -56 L 58 -56 Z" '
        f'stroke="{FG}" stroke-width="1.5"/>',
        # stem and drop bar
        f'<path d="M {ht_t[0]} {ht_t[1]} L 25 -49" stroke="{FG}" stroke-width="1.4"/>',
        f'<path d="M 25 -49 C 18 -49 15 -45 16 -41 C 17 -37 21 -36 24 -38" '
        f'stroke="{FG}" stroke-width="1.6"/>',
        f'<path d="M 25 -49 L 33 -48" stroke="{FG}" stroke-width="1.4"/>',
        # chainset, cassette, chain
        f'<circle cx="{bb[0]}" cy="{bb[1]}" r="6" stroke="{FG}" stroke-width="1.2"/>',
        f'<circle cx="{bb[0]}" cy="{bb[1]}" r="2" stroke="{LINE}" stroke-width="1"/>',
        f'<circle cx="{rw}" cy="{-r}" r="3.4" stroke="{LINE}" stroke-width="1"/>',
        f'<path d="M 52 -21 L 74 -22 M 52 -9 L 72 -16" stroke="{LINE}" stroke-width="0.8"/>',
        # rear derailleur and bottle cage
        f'<path d="M 74 -15 L 73 -9 L 76 -7" stroke="{LINE}" stroke-width="1"/>',
        f'<path d="M 42 -27 L 46 -20 M 40 -26 L 44 -19" stroke="{LINE}" stroke-width="0.9"/>',
        # bar tape and brake hood
        f'<path d="M 19 -47 L 16 -42" stroke="{ACCENT}" stroke-width="2.2"/>',
    ]
    for cx in (fw, rw):
        o += wheel(cx, -r, r, spokes=12, disc=0.0, hub=0.1, phase=0.26, sw='1.4')
    return o


# stall: (x at the nose, drawn length, scale, shape)
K = 0.78                      # six of them now have to share the bay
STALLS = [(105, 238, car), (306, 260, suv), (523, 120, sportbike),
          (632, 132, maxiscooter), (750, 100, minibike), (843, 93, roadbike)]


def garage_svg(labels=('Golf GTI', 'XC60 Winter Edition', 'S 1000 RR', 'T-MAX 560', 'Monkey 125', 'Tsubasa Crow')):
    """A flat white box under a printed-glass skin, which rolls up to show the bay.

    The elevation follows the facade language of the Polestar headquarters in
    Torslanda (Bornstein Lyckefors, 2018), written up at /writing/polestar-hq.html:
    one translucent screen-printed skin instead of a wall, joints in the same white
    as the panels so the building reads as a single mass, one long ribbon window
    that ignores the structure behind it, and a black slot under a razor-thin
    canopy for the way in. Nothing of the building itself is traced; what is
    borrowed is the method.
    """
    door_h = FLOOR - OPEN_Y0
    o = []

    # ---- the mass -------------------------------------------------------
    # Parapet and coping: flat top, a slab that oversails the skin a little.
    o.append(f'<rect x="{WALL_X0}" y="{TOP}" width="{WALL_X1 - WALL_X0}" '
             f'height="{FLOOR - TOP}" fill="{BG}"/>')
    o.append(f'<rect x="{WALL_X0}" y="{TOP}" width="{WALL_X1 - WALL_X0}" '
             f'height="{FLOOR - TOP}" fill="url(#g-print)"/>')
    o.append(f'<path d="M {WALL_X0} {TOP} L {WALL_X0} {FLOOR} M {WALL_X1} {TOP} '
             f'L {WALL_X1} {FLOOR}" stroke="{FG}" stroke-width="1.3"/>')
    o.append(f'<rect x="{WALL_X0 - 10}" y="{TOP - 7}" width="{WALL_X1 - WALL_X0 + 20}" '
             f'height="7" fill="{BG}" stroke="{FG}" stroke-width="1.5"/>')

    # Panel joints: the same white as the panels, so they only just show.
    for i in range(1, PANELS):
        x = WALL_X0 + i * (WALL_X1 - WALL_X0) / PANELS
        o.append(f'<path d="M {x:.0f} {TOP} L {x:.0f} {OPEN_Y0}" stroke="{LINE}" stroke-width=".9"/>')
        if x < OPEN_X0 or x > OPEN_X1:
            o.append(f'<path d="M {x:.0f} {OPEN_Y0} L {x:.0f} {FLOOR}" stroke="{LINE}" stroke-width=".9"/>')

    # The ribbon window, one length that pays no attention to the panels behind it.
    o.append(f'<rect x="{RIB_X0}" y="{RIB_Y0}" width="{RIB_X1 - RIB_X0}" height="{RIB_Y1 - RIB_Y0}" '
             f'fill="{LINE}" fill-opacity=".32" stroke="{FG}" stroke-width="1.1"/>')
    for i in range(1, 7):
        x = RIB_X0 + i * (RIB_X1 - RIB_X0) / 7
        o.append(f'<path d="M {x:.0f} {RIB_Y0} L {x:.0f} {RIB_Y1}" stroke="{BG}" stroke-width="1.4"/>')

    # The name, small and low, the way a building wears it.
    o.append(f'<text x="{WALL_X1 - 34}" y="{OPEN_Y0 - 44}" text-anchor="end" class="g-sign">Sereno</text>')
    o.append(f'<path d="M {WALL_X1 - 58} {OPEN_Y0 - 38} L {WALL_X1 - 34} {OPEN_Y0 - 38}" '
             f'stroke="{MUTED}" stroke-width="1"/>')
    o.append(f'<text x="{WALL_X1 - 34}" y="{OPEN_Y0 - 22}" text-anchor="end" class="g-sign g-sign-s">'
             f'Garage</text>')

    # The opening, and the flat canopy over it.
    o.append(f'<path d="M {OPEN_X0} {OPEN_Y0} L {OPEN_X0} {FLOOR} M {OPEN_X1} {OPEN_Y0} '
             f'L {OPEN_X1} {FLOOR}" stroke="{FG}" stroke-width="1.4"/>')
    o.append(f'<rect x="{OPEN_X0 - 18}" y="{OPEN_Y0 - 6}" width="{OPEN_X1 - OPEN_X0 + 36}" height="6" '
             f'fill="{FG}" fill-opacity=".82" stroke="none"/>')
    o.append(f'<path d="M 0 {FLOOR} L {W} {FLOOR}" stroke="{FG}" stroke-width="1.4"/>')

    # ---- inside ---------------------------------------------------------
    # Flat light panels hung over the bay, and an orange line under each.
    inner = [f'<rect x="{OPEN_X0}" y="{OPEN_Y0}" width="{OPEN_X1 - OPEN_X0}" '
             f'height="{door_h}" fill="{BG}"/>',
             f'<path d="M {OPEN_X0} {OPEN_Y0 + 7} L {OPEN_X1} {OPEN_Y0 + 7}" '
             f'stroke="{LINE}" stroke-width=".9"/>',
             f'<path d="M {OPEN_X0 + 22} {FLOOR - 9} L {OPEN_X1 - 22} {FLOOR - 9}" '
             f'stroke="{LINE}" stroke-width=".9"/>']
    for lx in (310, 710):
        inner.append(f'<path d="M {lx - 8} {OPEN_Y0} L {lx - 8} {OPEN_Y0 + 26} '
                     f'M {lx + 8} {OPEN_Y0} L {lx + 8} {OPEN_Y0 + 26}" stroke="{LINE}" stroke-width=".9"/>')
        inner.append(f'<rect x="{lx - 58}" y="{OPEN_Y0 + 26}" width="116" height="9" '
                     f'fill="{BG}" stroke="{FG}" stroke-width="1.1"/>')
        inner.append(f'<path d="M {lx - 52} {OPEN_Y0 + 39} L {lx + 52} {OPEN_Y0 + 39}" '
                     f'stroke="{ACCENT}" stroke-width="2" stroke-opacity=".6"/>')
    for x, _, shape in STALLS:
        inner.append(f'<g transform="translate({x} {FLOOR}) scale({K})">'
                     + ''.join(shape()) + '</g>')
    o.append('<g clip-path="url(#g-door)"><g class="g-inner">' + ''.join(inner) + '</g>')

    # ---- the skin over the opening --------------------------------------
    # Not a slatted shutter but more of the same printed glass: shut, the building
    # is one mass and the machines only ghost through it.
    door = [f'<rect x="{OPEN_X0}" y="{OPEN_Y0}" width="{OPEN_X1 - OPEN_X0}" height="{door_h}" '
            f'fill="{BG}" fill-opacity=".9"/>',
            f'<rect x="{OPEN_X0}" y="{OPEN_Y0}" width="{OPEN_X1 - OPEN_X0}" height="{door_h}" '
            f'fill="url(#g-print)" stroke="{FG}" stroke-width="1.4"/>']
    for i in range(1, PANELS):
        x = WALL_X0 + i * (WALL_X1 - WALL_X0) / PANELS
        if OPEN_X0 < x < OPEN_X1:
            door.append(f'<path d="M {x:.0f} {OPEN_Y0} L {x:.0f} {FLOOR}" '
                        f'stroke="{LINE}" stroke-width=".9"/>')
    door.append(f'<path d="M 472 {FLOOR - 15} L 548 {FLOOR - 15}" stroke="{FG}" stroke-width="2.2"/>')
    o.append('<g class="g-door">' + ''.join(door) + '</g></g>')

    # ---- labels on the apron -------------------------------------------
    for (x, length, _), name in zip(STALLS, labels):
        o.append(f'<text x="{x + length * K / 2:.0f}" y="{FLOOR + 32}" text-anchor="middle" '
                 f'class="g-label">{name}</text>')

    return (f'<svg class="garage" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" '
            f'role="img" aria-label="흰 유리를 두른 차고 입면. 누르면 앞면이 올라가고 안에 세워둔 차와 오토바이가 보입니다." '
            f'fill="none" stroke="{FG}" stroke-linejoin="round" stroke-linecap="round">'
            f'<defs><clipPath id="g-door"><rect x="{OPEN_X0}" y="{OPEN_Y0}" '
            f'width="{OPEN_X1 - OPEN_X0}" height="{door_h}"/></clipPath>'
            f'<pattern id="g-print" width="11" height="11" patternUnits="userSpaceOnUse">'
            f'<circle cx="5.5" cy="5.5" r="1.3" fill="{LINE}" fill-opacity=".5" stroke="none"/>'
            f'</pattern></defs>'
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
    font-family: var(--body); font-size: 15px; font-weight: 400; letter-spacing: .02em;
    fill: var(--muted); stroke: none;
  }}
  .garage .g-sign-s {{ font-size: 13px; }}
  .garage .g-label {{
    font-family: var(--body); font-size: 12px; letter-spacing: .08em; fill: var(--muted);
    stroke: none; opacity: 0; transition: opacity .35s ease .5s;
  }}
  .garage .g-door {{ transition: transform 1.05s cubic-bezier(.33,.9,.2,1); }}
  .garage-btn[aria-expanded="true"] .g-door {{ transform: translateY({-(FLOOR - OPEN_Y0) - 2}px); }}
  .garage-btn[aria-expanded="true"] .g-label {{ opacity: 1; }}
  .garage-hint {{ margin: 12px 0 0; font-size: 13px; color: var(--muted); letter-spacing: .02em; }}

  .garage-more {{ margin: 44px 0 0; font-size: 14px; }}
  .garage-more a {{ color: var(--muted); border-bottom: 1px solid var(--line); padding-bottom: 2px; }}
  .garage-more a:hover {{ color: var(--fg); border-color: var(--fg); }}
  @media (prefers-reduced-motion: reduce) {{
    .garage .g-door, .garage .g-label {{ transition: none; }}
  }}
"""
