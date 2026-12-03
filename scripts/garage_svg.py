#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""The Garage drawing: an isometric garage whose shutter rolls up on click.

build_mobility.py imports garage_svg() and drops the result into garage/index.html.

Projection   P(x, y, z) = ((x - y)·cos30, (x + y)·sin30 - z), the same one the other
             bird's-eye drawings on this site use. Larger (x + y) is nearer the viewer,
             so the two visible walls are x = GX (the gable end) and y = GY (the door).
Machines     Each is drawn once as a side view in local (u, s) coordinates, tyres on
             s = 0, nose to the left, then dropped onto a plane with a matrix:
               along +x at depth y0   matrix(cos30,  sin30, 0, 1, (x0-y0)cos30, (x0+y0)sin30)
               along +y on x = x0     matrix(-cos30, sin30, 0, 1, (x0-y0)cos30, (x0+y0)sin30 - z0)
             A step of (-w, +w) in local coordinates is exactly w of width, so the far
             side of a body is the same path shifted by that much.
"""
import math

FG, LINE, MUTED, BG, ACCENT = (
    'var(--fg)', 'var(--line)', 'var(--muted)', 'var(--bg)', 'var(--accent)')

C30, S30 = math.cos(math.radians(30)), 0.5

GX, GY, GH = 740, 230, 155      # garage: width, depth, wall height
RIDGE = 215                      # ridge height
OVER = 18                        # eave overhang
DX0, DX1, DH = 20, 720, 135      # door opening on the y = GY wall
YV = 185                         # the machines stand just inside the door, so the
                                 # header does not crop them when you look in
HANG_Z = 36                      # how high the bicycles hang on the gable wall


def P(x, y, z=0.0):
    return ((x - y) * C30, (x + y) * S30 - z)


def poly(pts, close=True, **a):
    d = 'M' + ' L'.join(f'{x:.1f} {y:.1f}' for x, y in pts) + (' Z' if close else '')
    at = ''.join(f' {k.replace("_", "-")}="{v}"' for k, v in a.items())
    return f'<path d="{d}"{at}/>'


def on_x(x0, y0):
    """Group transform for a side view running along +x at depth y0."""
    return f'matrix({C30:.4f} {S30} 0 1 {(x0 - y0) * C30:.2f} {(x0 + y0) * S30:.2f})'


def on_y(x0, y0, z0):
    """Group transform for a side view running along +y on the x = x0 wall, at height z0."""
    return f'matrix({-C30:.4f} {S30} 0 1 {(x0 - y0) * C30:.2f} {(x0 + y0) * S30 - z0:.2f})'


# ---------------------------------------------------------------- machines
def car(w=99):
    """Three-door hatchback, nose left. 238 long, 83 tall, w wide."""
    r, fw, rw, sill = 18, 52, 196, -18
    arch = lambda cx: f'L {cx + 26} {sill} C {cx + 26} -58 {cx - 26} -58 {cx - 26} {sill} '
    side = (f'M 5 {sill} L 4 -38 C 10 -47 34 -52 76 -55 '
            f'C 90 -71 108 -82 132 -83 L 190 -83 '
            f'C 209 -81 221 -70 230 -52 C 235 -43 238 -35 238 -27 L 237 {sill} '
            + arch(rw) + arch(fw) + 'Z')
    top = ('M 4 -38 C 10 -47 34 -52 76 -55 C 90 -71 108 -82 132 -83 L 190 -83 '
           'C 209 -81 221 -70 230 -52 L 238 -27')
    o = [
        f'<g transform="translate({-w} {w})"><path d="{side}" stroke="{LINE}" '
        f'stroke-width="1.1"/><path d="{top}" stroke="{FG}" stroke-width="1.3"/></g>',
    ]
    for u, s in ((4, -38), (76, -55), (132, -83), (190, -83), (230, -52), (238, -27)):
        o.append(poly([(u, s), (u - w, s + w)], False, stroke=FG, stroke_width='1.3'))
    o.append(f'<path d="{side}" stroke="{FG}" stroke-width="1.7"/>')
    o += [
        f'<path d="M 88 -53 C 99 -69 113 -78 134 -79 L 186 -79 '
        f'C 202 -78 212 -68 220 -54 Z" stroke="{LINE}" stroke-width="1.1"/>',
        f'<path d="M 148 -79 L 148 -54 M 148 -54 L 148 -24" stroke="{LINE}" stroke-width="1"/>',
        f'<path d="M 124 -44 L 140 -44" stroke="{FG}" stroke-width="1.8"/>',
        f'<path d="M 7 -42 L 27 -45" stroke="{ACCENT}" stroke-width="2.6"/>',
        f'<path d="M 235 -34 L 222 -36" stroke="{ACCENT}" stroke-width="2.6"/>',
    ]
    for cx in (fw, rw):
        o.append(f'<circle cx="{cx}" cy="{sill}" r="{r}" stroke="{FG}" stroke-width="1.6"/>')
        o.append(f'<circle cx="{cx}" cy="{sill}" r="10" stroke="{LINE}" stroke-width="1"/>')
    return o


def sportbike(w=42):
    """Faired sportbike, nose left. 120 long, 68 tall."""
    r, fw, rw = 18, 20, 102
    body = ('M 36 -38 L 26 -34 L 24 -52 L 34 -66 L 48 -68 L 52 -58 L 72 -56 L 78 -54 '
            'L 92 -56 L 112 -50 L 106 -43 L 76 -42 L 70 -30 L 46 -30 Z')
    o = [f'<g transform="translate({-w} {w})"><path d="{body}" stroke="{LINE}" '
         f'stroke-width="1.1"/></g>']
    for u, s in ((34, -66), (48, -68), (92, -56), (112, -50)):
        o.append(poly([(u, s), (u - w, s + w)], False, stroke=FG, stroke_width='1.2'))
    o += [
        f'<path d="{body}" stroke="{FG}" stroke-width="1.7"/>',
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


def maxiscooter(w=44):
    """Maxi-scooter, nose left. 132 long, 86 tall."""
    r, fw, rw = 16, 22, 112
    body = ('M 26 -32 L 30 -54 L 44 -60 L 54 -52 L 54 -32 L 78 -32 '
            'L 82 -50 L 98 -58 L 122 -56 L 124 -44 L 116 -32 Z')
    o = [f'<g transform="translate({-w} {w})"><path d="{body}" stroke="{LINE}" '
         f'stroke-width="1.1"/></g>']
    for u, s in ((30, -54), (44, -60), (98, -58), (122, -56)):
        o.append(poly([(u, s), (u - w, s + w)], False, stroke=FG, stroke_width='1.2'))
    o += [
        f'<path d="{body}" stroke="{FG}" stroke-width="1.7"/>',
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


def minibike(w=40):
    """Minibike: fat tyres, high bars, round lamp. Nose left, 100 long, 66 tall."""
    r, fw, rw = 17, 20, 82
    body = 'M 38 -44 L 46 -50 L 58 -49 L 60 -44 L 70 -52 L 86 -49 L 86 -42 L 58 -40 L 38 -38 Z'
    o = [f'<g transform="translate({-w} {w})"><path d="{body}" stroke="{LINE}" '
         f'stroke-width="1.1"/></g>']
    for u, s in ((46, -50), (70, -52), (86, -49)):
        o.append(poly([(u, s), (u - w, s + w)], False, stroke=FG, stroke_width='1.2'))
    o += [
        f'<path d="{body}" stroke="{FG}" stroke-width="1.7"/>',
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


def roadbike():
    """Drop-bar road bike, nose left. 120 long, tyres on s = 0."""
    r = 23
    o = [
        f'<path d="M 58 -23 L 40 -46 M 58 -23 L 82 -62 M 36 -58 L 82 -62 '
        f'M 36 -58 L 40 -46 M 40 -46 L 24 -23 M 58 -23 L 96 -23 '
        f'M 82 -62 L 96 -23" stroke="{FG}" stroke-width="1.5"/>',
        f'<path d="M 72 -66 L 92 -65" stroke="{FG}" stroke-width="1.7"/>',
        f'<path d="M 82 -62 L 82 -66" stroke="{LINE}" stroke-width="1.2"/>',
        f'<path d="M 26 -60 L 44 -60 M 26 -60 L 22 -50 L 30 -45" stroke="{FG}" stroke-width="1.5"/>',
        f'<circle cx="58" cy="-23" r="7" stroke="{LINE}" stroke-width="1.2"/>',
    ]
    for cx in (24, 96):
        o.append(f'<circle cx="{cx}" cy="-23" r="{r}" stroke="{FG}" stroke-width="1.5"/>')
        o.append(f'<circle cx="{cx}" cy="-23" r="3" stroke="{LINE}" stroke-width="1.2"/>')
    return o


def smallwheeler():
    """Small-wheel bike with a trussed frame, nose left. 106 long."""
    r = 14
    o = [
        f'<path d="M 28 -42 L 88 -42 M 28 -26 L 88 -26" stroke="{FG}" stroke-width="1.5"/>',
        f'<path d="M 28 -42 L 43 -26 L 58 -42 L 73 -26 L 88 -42" stroke="{LINE}" stroke-width="1.2"/>',
        f'<path d="M 28 -48 L 28 -38 M 28 -38 L 18 -14" stroke="{FG}" stroke-width="1.5"/>',
        f'<path d="M 88 -42 L 92 -14 M 88 -26 L 92 -14" stroke="{FG}" stroke-width="1.5"/>',
        f'<path d="M 78 -42 L 80 -60 M 70 -62 L 90 -61" stroke="{FG}" stroke-width="1.7"/>',
        f'<path d="M 20 -54 L 38 -54 M 28 -48 L 28 -54" stroke="{FG}" stroke-width="1.5"/>',
        f'<circle cx="58" cy="-26" r="6" stroke="{LINE}" stroke-width="1.2"/>',
    ]
    for cx in (18, 92):
        o.append(f'<circle cx="{cx}" cy="-14" r="{r}" stroke="{FG}" stroke-width="1.5"/>')
        o.append(f'<circle cx="{cx}" cy="-14" r="3" stroke="{LINE}" stroke-width="1.2"/>')
    return o


# ------------------------------------------------------------------- stalls
STALLS = [(36, 238, car), (300, 120, sportbike), (445, 132, maxiscooter), (600, 100, minibike)]
# (y along the gable wall, length, shape, the two points the hooks grab)
# (y along the gable wall, length, shape, hook points, extra height)
HUNG = [(56, 120, roadbike, (24, 96), 0), (62, 106, smallwheeler, (18, 92), 86)]


def garage_svg(labels=('Golf GTI', 'S 1000 RR', 'T-MAX 560', 'Monkey 125'),
               bikes=('Moulton', 'Tsubasa')):
    o = []

    # ---- ground --------------------------------------------------------
    o.append(poly([P(-120, -70), P(GX + 150, -70), P(GX + 150, GY + 150), P(-120, GY + 150)],
                  stroke=LINE, stroke_width='0.8', fill=FG, fill_opacity='0.012'))

    # ---- walls ---------------------------------------------------------
    o.append(poly([P(GX, 0, 0), P(GX, GY, 0), P(GX, GY, GH), P(GX, GY / 2, RIDGE), P(GX, 0, GH)],
                  stroke=FG, stroke_width='1.7', fill=FG, fill_opacity='0.016'))
    o.append(poly([P(0, GY, 0), P(GX, GY, 0), P(GX, GY, GH), P(0, GY, GH)],
                  stroke=FG, stroke_width='1.7', fill=FG, fill_opacity='0.022'))
    o.append(poly([P(GX, GY / 2, RIDGE), P(GX, GY, GH)], False, stroke=LINE, stroke_width='1'))
    o.append(poly([P(GX, GY / 2, RIDGE), P(GX, 0, GH)], False, stroke=LINE, stroke_width='1'))

    # ---- roof ----------------------------------------------------------
    o.append(poly([P(-OVER, GY + OVER, GH - 6), P(GX + OVER, GY + OVER, GH - 6),
                   P(GX + OVER, GY / 2, RIDGE), P(-OVER, GY / 2, RIDGE)],
                  stroke=FG, stroke_width='1.7', fill=BG))
    for i in range(1, 8):
        t = i / 8
        x = -OVER + (GX + 2 * OVER) * t
        o.append(poly([P(x, GY + OVER, GH - 6), P(x, GY / 2, RIDGE)], False,
                      stroke=LINE, stroke_width='0.7'))
    o.append(poly([P(-OVER, GY / 2, RIDGE), P(GX + OVER, GY / 2, RIDGE)], False,
                  stroke=FG, stroke_width='1.8'))

    # ---- door frame ----------------------------------------------------
    door = [P(DX0, GY, 0), P(DX1, GY, 0), P(DX1, GY, DH), P(DX0, GY, DH)]
    o.append(poly(door, stroke=FG, stroke_width='1.5'))

    # ---- inside, behind the shutter ------------------------------------
    inner = [
        poly([P(DX0, GY, 0), P(DX1, GY, 0), P(DX1, 30, 0), P(DX0, 30, 0)],
             stroke=LINE, stroke_width='0.8'),
        poly([P(DX0, 30, 0), P(DX0, 30, GH)], False, stroke=LINE, stroke_width='0.9'),
        poly([P(DX1, 30, 0), P(DX1, 30, GH)], False, stroke=LINE, stroke_width='0.9'),
        poly([P(DX0, 30, GH), P(DX1, 30, GH)], False, stroke=LINE, stroke_width='0.9'),
    ]
    for lx in (240, 540):
        inner.append(poly([P(lx, 190, GH), P(lx, 190, GH - 26)], False,
                          stroke=LINE, stroke_width='1'))
        inner.append(poly([P(lx - 17, 190, GH - 40), P(lx - 6, 190, GH - 26),
                           P(lx + 6, 190, GH - 26), P(lx + 17, 190, GH - 40)],
                          stroke=FG, stroke_width='1.2'))
        inner.append(poly([P(lx - 12, 190, GH - 44), P(lx + 12, 190, GH - 44)], False,
                          stroke=ACCENT, stroke_width='1.6', stroke_opacity='.6'))
    for x0, _, shape in STALLS:
        inner.append(f'<g transform="{on_x(x0, YV)}">' + ''.join(shape()) + '</g>')
    o.append('<g clip-path="url(#g-door)"><g class="g-inner">' + ''.join(inner) + '</g>')

    # ---- shutter -------------------------------------------------------
    sh = [poly(door, stroke=FG, stroke_width='1.6', fill=BG)]
    for i in range(1, 9):
        z = DH * i / 9
        sh.append(poly([P(DX0, GY, z), P(DX1, GY, z)], False, stroke=LINE, stroke_width='1'))
    for i in range(4):
        x = 276 + i * 54
        sh.append(poly([P(x, GY, DH * 0.72), P(x + 34, GY, DH * 0.72),
                        P(x + 34, GY, DH * 0.54), P(x, GY, DH * 0.54)],
                       stroke=LINE, stroke_width='1'))
    sh.append(poly([P(340, GY, 16), P(400, GY, 16)], False, stroke=FG, stroke_width='2.6'))
    o.append('<g class="g-door">' + ''.join(sh) + '</g></g>')

    # ---- bicycles hung on the gable wall --------------------------------
    for y0, length, shape, hooks, dz in HUNG:
        z = HANG_Z + dz
        rail_z = z + 52
        o.append(poly([P(GX, y0 - 26, rail_z), P(GX, y0 + length + 20, rail_z)], False,
                      stroke=FG, stroke_width='1.5'))
        for hu in hooks:
            o.append(poly([P(GX, y0 + hu, z + 22), P(GX, y0 + hu, rail_z)], False,
                          stroke=FG, stroke_width='1.4'))
        o.append(f'<g transform="{on_y(GX, y0, z)}">' + ''.join(shape()) + '</g>')

    # ---- labels ---------------------------------------------------------
    base = (GX + GY) * S30 + 70
    for (x0, length, _), name in zip(STALLS, labels):
        px, _ = P(x0 + length / 2, YV, 0)
        o.append(f'<text x="{px:.0f}" y="{base:.0f}" text-anchor="middle" '
                 f'class="g-label">{name}</text>')
    for (y0, length, _, _, dz), name in zip(HUNG, bikes):
        _, py = P(GX, y0 + length / 2, HANG_Z + dz)
        o.append(f'<text x="{GX * C30 + 16:.0f}" y="{py + 6:.0f}" '
                 f'class="g-label g-label-bike">{name}</text>')

    return (f'<svg class="garage" viewBox="-270 -150 1010 710" '
            f'xmlns="http://www.w3.org/2000/svg" role="img" '
            f'aria-label="차고 조감 선 드로잉. 누르면 셔터가 올라가고 안에 세워둔 차와 '
            f'오토바이가 보입니다. 자전거 두 대는 바깥 벽에 걸려 있습니다." '
            f'fill="none" stroke="{FG}" stroke-linejoin="round" stroke-linecap="round">'
            f'<defs><clipPath id="g-door">'
            + poly(door) + '</clipPath></defs>' + ''.join(o) + '</svg>')


GARAGE_CSS = f"""
  .garage-wrap {{ padding-block: 16px 0; }}
  .garage-btn {{
    display: block; width: 100%; padding: 0; border: 0; background: none;
    cursor: pointer; color: inherit; -webkit-tap-highlight-color: transparent;
  }}
  .garage-btn:focus-visible {{ outline: 2px solid var(--accent); outline-offset: 6px; border-radius: 4px; }}
  .garage {{ display: block; width: 100%; height: auto; overflow: visible; }}
  .garage .g-label {{
    font-family: var(--body); font-size: 14px; letter-spacing: .08em; fill: var(--muted);
    stroke: none; opacity: 0; transition: opacity .35s ease .5s;
  }}
  .garage .g-label-bike {{ opacity: 1; transition: none; }}
  .garage .g-door {{ transition: transform 1.05s cubic-bezier(.33,.9,.2,1); }}
  .garage-btn[aria-expanded="true"] .g-door {{ transform: translateY({-DH - 3}px); }}
  .garage-btn[aria-expanded="true"] .g-label {{ opacity: 1; }}
  .garage-hint {{ margin: 10px 0 0; font-size: 13px; color: var(--muted); letter-spacing: .02em; }}
  .garage-names {{ margin: 4px 0 0; font-size: 13px; color: var(--muted); letter-spacing: .04em; }}
  .garage-3d {{ touch-action: pan-y; cursor: grab; border-radius: 4px; }}
  .garage-3d:active {{ cursor: grabbing; }}
  .garage-3d:focus-visible {{ outline: 2px solid var(--accent); outline-offset: 4px; }}
  .garage-3d canvas {{ display: block; width: 100%; height: auto; border-radius: 4px; }}
  @media (prefers-reduced-motion: reduce) {{
    .garage .g-door, .garage .g-label {{ transition: none; }}
  }}
"""
