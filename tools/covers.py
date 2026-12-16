"""Generates the book cover cards used in the README gallery.

The published sites are Jupyter Book / MyST pages; a 170px-wide screenshot of one
is unreadable, so each volume gets a drawn cover instead: department colour,
course code, title, and a line figure taken from the book's own subject matter.
"""

import math
from svgtext import Sheet, NOTO_R, NOTO_M, NOTO_B, MONO_R, MONO_B

W, H = 460, 620
PAD = 40

DEPT = {"MATH": "#2f6f4f", "ECON": "#1a4f7a", "NETS": "#5f4b8b", "AI": "#8a5622", "DEV": "#1b7f79"}

# ------------------------------------------------------------------ figures
# Every figure draws inside the box x:[60,400], y:[196,430].

def fig_rebuild():
    """Four ascending strata; a dashed probe drops to the layer below the block."""
    o = []
    x0, y0, w, h = 78, 206, 304, 218
    step_w, step_h = w / 4, h / 4
    # staircase
    pts = []
    for i in range(4):
        pts.append((x0 + i * step_w, y0 + h - i * step_h))
        pts.append((x0 + (i + 1) * step_w, y0 + h - i * step_h))
        pts.append((x0 + (i + 1) * step_w, y0 + h - (i + 1) * step_h))
    d = "M " + " L ".join(f"{x:.1f} {y:.1f}" for x, y in pts)
    o.append(f'<path d="{d}" fill="none" stroke="#fff" stroke-width="2" opacity="0.9" stroke-linejoin="round"/>')
    # horizontal strata rules
    for i in range(1, 4):
        y = y0 + h - i * step_h
        o.append(f'<line x1="{x0}" y1="{y:.1f}" x2="{x0+w}" y2="{y:.1f}" stroke="#fff" stroke-width="0.9" opacity="0.28" stroke-dasharray="3 4"/>')
    # stuck point on the top step, probe dropping two layers
    px, py = x0 + 3.5 * step_w, y0 + h - 3 * step_h - 16
    o.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="6" fill="#fff" opacity="0.95"/>')
    o.append(f'<path d="M {px:.1f} {py+12:.1f} L {px:.1f} {y0+h-step_h-10:.1f}" stroke="#fff" stroke-width="1.6" opacity="0.75" stroke-dasharray="5 4"/>')
    o.append(f'<path d="M {px-5:.1f} {y0+h-step_h-16:.1f} L {px:.1f} {y0+h-step_h-8:.1f} L {px+5:.1f} {y0+h-step_h-16:.1f}" fill="none" stroke="#fff" stroke-width="1.6" opacity="0.75"/>')
    o.append(f'<circle cx="{px:.1f}" cy="{y0+h-step_h-2:.1f}" r="3.6" fill="none" stroke="#fff" stroke-width="1.6" opacity="0.75"/>')
    return "".join(o)


def fig_calculus():
    """Inscribed rectangles under a curve — area first, derivative second."""
    o = []
    x0, y0, w, h = 78, 200, 304, 218
    base = y0 + h - 22

    def f(t):  # t in [0,1] -> height fraction
        return 0.30 + 0.62 * (0.5 - 0.5 * math.cos(math.pi * (0.15 + 0.9 * t))) ** 0.75

    # rectangles
    n = 9
    for i in range(n):
        t = (i + 0.5) / n
        hh = f(t) * (h - 46)
        rx = x0 + i * w / n
        o.append(f'<rect x="{rx:.1f}" y="{base-hh:.1f}" width="{w/n-2:.1f}" height="{hh:.1f}" fill="#fff" fill-opacity="0.14" stroke="#fff" stroke-width="0.9" stroke-opacity="0.45"/>')
    # curve
    pts = [(x0 + w * (i / 80), base - f(i / 80) * (h - 46)) for i in range(81)]
    d = "M " + " L ".join(f"{x:.1f} {y:.1f}" for x, y in pts)
    o.append(f'<path d="{d}" fill="none" stroke="#fff" stroke-width="2.2" opacity="0.95"/>')
    # axes
    o.append(f'<line x1="{x0-10}" y1="{base:.1f}" x2="{x0+w+10}" y2="{base:.1f}" stroke="#fff" stroke-width="1.4" opacity="0.6"/>')
    o.append(f'<line x1="{x0-10}" y1="{y0-4}" x2="{x0-10}" y2="{base+10:.1f}" stroke="#fff" stroke-width="1.4" opacity="0.6"/>')
    return "".join(o)


def fig_proof():
    """Three premises converge on one hinge, and the chain closes on the QED square."""
    o = []
    px, hx, hy = 96, 216, 306
    prem = (236, 306, 376)
    for y in prem:
        o.append(f'<circle cx="{px}" cy="{y}" r="7" fill="#fff" fill-opacity="0.16" stroke="#fff" stroke-width="1.8" stroke-opacity="0.9"/>')
        o.append(f'<path d="M {px+10} {y} C {px+52} {y} {hx-56} {hy} {hx-13} {hy}" fill="none" stroke="#fff" stroke-width="1.5" opacity="0.6"/>')
    o.append(f'<circle cx="{hx}" cy="{hy}" r="13" fill="#fff" fill-opacity="0.18" stroke="#fff" stroke-width="2" stroke-opacity="0.95"/>')
    # hinge -> conclusion
    o.append(f'<line x1="{hx+15}" y1="{hy}" x2="292" y2="{hy}" stroke="#fff" stroke-width="1.8" opacity="0.9"/>')
    o.append(f'<path d="M 286 {hy-6} L 294 {hy} L 286 {hy+6}" fill="none" stroke="#fff" stroke-width="1.8" opacity="0.9"/>')
    o.append(f'<rect x="298" y="{hy-30}" width="80" height="60" rx="3" fill="#fff" fill-opacity="0.16" stroke="#fff" stroke-width="2" stroke-opacity="0.95"/>')
    # QED
    o.append(f'<rect x="360" y="404" width="15" height="15" fill="#fff" opacity="0.95"/>')
    o.append(f'<line x1="78" y1="411.5" x2="346" y2="411.5" stroke="#fff" stroke-width="1" opacity="0.28" stroke-dasharray="3 4"/>')
    return "".join(o)


def fig_subspaces():
    """Strang's four fundamental subspaces."""
    o = []
    cx1, cx2, cy = 138, 322, 312
    rw, rh = 46, 96

    def spindle(cx, split_up_h, label_gap=0):
        # two triangles meeting at the centre line
        return (f'<path d="M {cx-rw} {cy-split_up_h} L {cx} {cy-rh} L {cx+rw} {cy-split_up_h} Z" '
                f'fill="#fff" fill-opacity="0.16" stroke="#fff" stroke-width="1.6" stroke-opacity="0.85"/>'
                f'<path d="M {cx-rw} {cy+split_up_h} L {cx} {cy+rh} L {cx+rw} {cy+split_up_h} Z" '
                f'fill="#fff" fill-opacity="0.07" stroke="#fff" stroke-width="1.4" stroke-opacity="0.55"/>')

    o.append(spindle(cx1, 10))
    o.append(spindle(cx2, 10))
    # centre lines
    for cx in (cx1, cx2):
        o.append(f'<line x1="{cx-rw-14}" y1="{cy}" x2="{cx+rw+14}" y2="{cy}" stroke="#fff" stroke-width="1" opacity="0.35" stroke-dasharray="4 4"/>')
    # A : row space -> column space
    o.append(f'<path d="M {cx1+rw-6} {cy-52} C {cx1+70} {cy-70} {cx2-70} {cy-70} {cx2-rw+6} {cy-52}" fill="none" stroke="#fff" stroke-width="1.8" opacity="0.9"/>')
    o.append(f'<path d="M {cx2-rw+1} {cy-58} L {cx2-rw+9} {cy-51} L {cx2-rw-1} {cy-46}" fill="#fff" opacity="0.9"/>')
    # nullspace -> 0
    o.append(f'<path d="M {cx1+rw-6} {cy+54} C {cx1+80} {cy+78} {cx2-40} {cy+40} {cx2-2} {cy+6}" fill="none" stroke="#fff" stroke-width="1.4" opacity="0.55" stroke-dasharray="5 4"/>')
    o.append(f'<circle cx="{cx2}" cy="{cy}" r="4.5" fill="#fff" opacity="0.9"/>')
    return "".join(o)


def fig_regression():
    """Scatter with a fitted line — data first, theory after."""
    o = []
    x0, y0, w, h = 84, 204, 292, 208
    o.append(f'<rect x="{x0}" y="{y0}" width="{w}" height="{h}" fill="none" stroke="#fff" stroke-width="1.2" opacity="0.4"/>')
    for i in range(1, 4):
        o.append(f'<line x1="{x0}" y1="{y0+i*h/4:.1f}" x2="{x0+w}" y2="{y0+i*h/4:.1f}" stroke="#fff" stroke-width="0.7" opacity="0.16"/>')
    pts = [(0.05, 0.78), (0.11, 0.86), (0.18, 0.66), (0.24, 0.72), (0.31, 0.58),
           (0.37, 0.63), (0.43, 0.49), (0.49, 0.55), (0.55, 0.41), (0.62, 0.46),
           (0.68, 0.33), (0.74, 0.39), (0.81, 0.24), (0.88, 0.31), (0.94, 0.18)]
    for t, v in pts:
        o.append(f'<circle cx="{x0+t*w:.1f}" cy="{y0+v*h:.1f}" r="4.2" fill="#fff" fill-opacity="0.55"/>')
    o.append(f'<line x1="{x0+4:.1f}" y1="{y0+0.80*h:.1f}" x2="{x0+w-4:.1f}" y2="{y0+0.20*h:.1f}" stroke="#fff" stroke-width="2.4" opacity="0.95"/>')
    return "".join(o)


def fig_supply_demand():
    """Supply and demand crossing at equilibrium."""
    o = []
    x0, y0, w, h = 92, 200, 280, 212
    base, left = y0 + h, x0
    o.append(f'<line x1="{left}" y1="{y0-6}" x2="{left}" y2="{base+8}" stroke="#fff" stroke-width="1.4" opacity="0.6"/>')
    o.append(f'<line x1="{left-8}" y1="{base}" x2="{x0+w+8}" y2="{base}" stroke="#fff" stroke-width="1.4" opacity="0.6"/>')
    # demand (down) and supply (up)
    o.append(f'<path d="M {x0+8} {y0+10} C {x0+w*0.45} {y0+h*0.42} {x0+w*0.62} {y0+h*0.74} {x0+w-6} {base-14}" fill="none" stroke="#fff" stroke-width="2.4" opacity="0.95"/>')
    o.append(f'<path d="M {x0+8} {base-14} C {x0+w*0.42} {y0+h*0.72} {x0+w*0.58} {y0+h*0.36} {x0+w-6} {y0+10}" fill="none" stroke="#fff" stroke-width="2.4" opacity="0.7"/>')
    ex, ey = x0 + w * 0.5, y0 + h * 0.5
    o.append(f'<line x1="{left}" y1="{ey:.1f}" x2="{ex:.1f}" y2="{ey:.1f}" stroke="#fff" stroke-width="1.1" opacity="0.55" stroke-dasharray="5 4"/>')
    o.append(f'<line x1="{ex:.1f}" y1="{ey:.1f}" x2="{ex:.1f}" y2="{base}" stroke="#fff" stroke-width="1.1" opacity="0.55" stroke-dasharray="5 4"/>')
    o.append(f'<circle cx="{ex:.1f}" cy="{ey:.1f}" r="6.5" fill="#fff" opacity="0.95"/>')
    return "".join(o)


def fig_spectral():
    """An ellipse with its two principal axes over a faint grid: the unit circle under a symmetric map."""
    o = []
    cx, cy = 230, 313
    for i in range(-4, 5):
        o.append(f'<line x1="{cx+i*38}" y1="206" x2="{cx+i*38}" y2="420" stroke="#fff" stroke-width="0.7" opacity="0.16"/>')
    for j in range(-3, 4):
        o.append(f'<line x1="70" y1="{cy+j*36}" x2="390" y2="{cy+j*36}" stroke="#fff" stroke-width="0.7" opacity="0.16"/>')
    o.append(f'<circle cx="{cx}" cy="{cy}" r="52" fill="none" stroke="#fff" stroke-width="1" opacity="0.35" stroke-dasharray="4 4"/>')
    o.append(f'<ellipse cx="{cx}" cy="{cy}" rx="128" ry="62" transform="rotate(-28 {cx} {cy})" fill="#fff" fill-opacity="0.10" stroke="#fff" stroke-width="2.2" opacity="0.95"/>')
    ax, ay = cx + 128 * math.cos(math.radians(-28)), cy + 128 * math.sin(math.radians(-28))
    bx, by = cx + 62 * math.cos(math.radians(62)), cy + 62 * math.sin(math.radians(62))
    for (x, y) in ((ax, ay), (bx, by)):
        o.append(f'<line x1="{cx}" y1="{cy}" x2="{x:.1f}" y2="{y:.1f}" stroke="#fff" stroke-width="2" opacity="0.9"/>')
        o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4.5" fill="#fff" opacity="0.95"/>')
    o.append(f'<circle cx="{cx}" cy="{cy}" r="3.5" fill="#fff" opacity="0.95"/>')
    return "".join(o)


def fig_envelope():
    """A family of tangent lines whose envelope is the value function: the envelope theorem, drawn."""
    o = []
    x0, y0, w, h = 78, 206, 304, 218
    base = y0 + h - 18

    def v(t):
        return base - (h - 40) * (0.15 + 0.85 * (1 - (1 - t) ** 2.2))

    n = 9
    for i in range(n):
        t = (i + 0.5) / n
        x = x0 + t * w
        y = v(t)
        dt = 1e-3
        slope = (v(t + dt) - v(t - dt)) / (2 * dt * w)
        L = 150
        dx = L / math.sqrt(1 + slope * slope)
        o.append(f'<line x1="{x-dx:.1f}" y1="{y-slope*dx:.1f}" x2="{x+dx:.1f}" y2="{y+slope*dx:.1f}" stroke="#fff" stroke-width="0.9" opacity="0.38"/>')
    pts = " ".join(f"{x0+w*k/60:.1f},{v(k/60):.1f}" for k in range(61))
    o.append(f'<polyline points="{pts}" fill="none" stroke="#fff" stroke-width="2.6" opacity="0.95" stroke-linejoin="round"/>')
    tx = x0 + 0.62 * w
    o.append(f'<circle cx="{tx:.1f}" cy="{v(0.62):.1f}" r="5.5" fill="#fff" opacity="0.95"/>')
    o.append(f'<line x1="{x0}" y1="{base}" x2="{x0+w}" y2="{base}" stroke="#fff" stroke-width="1" opacity="0.4"/>')
    return "".join(o)


def fig_block():
    """An Oracle data block: header, row directory growing down, rows growing up from the foot."""
    o = []
    x0, y0, w, h = 96, 200, 268, 226
    o.append(f'<rect x="{x0}" y="{y0}" width="{w}" height="{h}" rx="3" fill="none" stroke="#fff" stroke-width="2" opacity="0.9"/>')
    o.append(f'<rect x="{x0}" y="{y0}" width="{w}" height="26" fill="#fff" fill-opacity="0.22"/>')
    o.append(f'<line x1="{x0}" y1="{y0+26}" x2="{x0+w}" y2="{y0+26}" stroke="#fff" stroke-width="1.2" opacity="0.7"/>')
    for i in range(4):
        y = y0 + 36 + i * 14
        o.append(f'<rect x="{x0+12}" y="{y}" width="{w-24}" height="9" fill="#fff" fill-opacity="0.35"/>')
    o.append(f'<line x1="{x0+12}" y1="{y0+108}" x2="{x0+w-12}" y2="{y0+108}" stroke="#fff" stroke-width="0.9" opacity="0.4" stroke-dasharray="3 4"/>')
    widths = [0.9, 0.62, 0.78, 0.5, 0.86]
    for i, f in enumerate(widths):
        rw = (w - 24) * f
        y = y0 + h - 14 - i * 18
        o.append(f'<rect x="{x0+w-12-rw:.1f}" y="{y}" width="{rw:.1f}" height="12" fill="none" stroke="#fff" stroke-width="1.1" opacity="0.85"/>')
    o.append(f'<path d="M {x0+w+22} {y0+34} L {x0+w+22} {y0+96} M {x0+w+17} {y0+90} L {x0+w+22} {y0+97} L {x0+w+27} {y0+90}" fill="none" stroke="#fff" stroke-width="1.4" opacity="0.6"/>')
    o.append(f'<path d="M {x0+w+22} {y0+h-8} L {x0+w+22} {y0+h-88} M {x0+w+17} {y0+h-82} L {x0+w+22} {y0+h-89} L {x0+w+27} {y0+h-82}" fill="none" stroke="#fff" stroke-width="1.4" opacity="0.6"/>')
    return "".join(o)


def fig_lineage():
    """Papers as dots on a time axis in three lineage bands, joined by genealogy curves."""
    o = []
    x0, y0, w, h = 70, 206, 320, 218
    bands = [y0 + 40, y0 + 112, y0 + 184]
    for by in bands:
        o.append(f'<rect x="{x0}" y="{by-22}" width="{w}" height="44" fill="#fff" fill-opacity="0.07"/>')
        o.append(f'<line x1="{x0}" y1="{by}" x2="{x0+w}" y2="{by}" stroke="#fff" stroke-width="0.8" opacity="0.3"/>')
    dots = [(0, 0.08), (0, 0.32), (0, 0.55), (0, 0.8), (1, 0.2), (1, 0.44), (1, 0.66), (1, 0.9), (2, 0.14), (2, 0.5), (2, 0.72), (2, 0.94)]
    canon = {(0, 0.32), (1, 0.44), (2, 0.5), (1, 0.9)}
    P = {d: (x0 + 14 + d[1] * (w - 28), bands[d[0]]) for d in dots}
    links = [((0, 0.08), (0, 0.32)), ((0, 0.32), (1, 0.44)), ((1, 0.2), (1, 0.44)), ((1, 0.44), (2, 0.5)), ((0, 0.55), (1, 0.66)), ((2, 0.14), (2, 0.5)), ((1, 0.66), (1, 0.9)), ((2, 0.5), (2, 0.72)), ((0, 0.8), (1, 0.9)), ((2, 0.72), (2, 0.94))]
    for a, b in links:
        (ax, ay), (bx, by) = P[a], P[b]
        mx = (ax + bx) / 2
        o.append(f'<path d="M {ax:.1f} {ay:.1f} C {mx:.1f} {ay:.1f} {mx:.1f} {by:.1f} {bx:.1f} {by:.1f}" fill="none" stroke="#fff" stroke-width="1.1" opacity="0.45"/>')
    for d, (x, y) in P.items():
        if d in canon:
            o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="7" fill="none" stroke="#fff" stroke-width="1.6" opacity="0.9"/>')
            o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.6" fill="#fff" opacity="0.95"/>')
        else:
            o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4" fill="#fff" opacity="0.85"/>')
    return "".join(o)


def fig_network():
    """A small graph: a dense core, a bridge, and a hub whose edges fan out — the first picture of network science."""
    o = []
    import random
    rnd = random.Random(7)
    core = [(150 + 48 * math.cos(2 * math.pi * k / 6), 300 + 48 * math.sin(2 * math.pi * k / 6)) for k in range(6)]
    hub = (318, 326)
    leaves = [(hub[0] + 70 * math.cos(a), hub[1] + 70 * math.sin(a)) for a in [-1.3, -0.7, -0.1, 0.5, 1.1, 1.8, 2.5]]
    for i in range(6):
        for j in range(i + 1, 6):
            if rnd.random() < 0.75:
                o.append(f'<line x1="{core[i][0]:.1f}" y1="{core[i][1]:.1f}" x2="{core[j][0]:.1f}" y2="{core[j][1]:.1f}" stroke="#fff" stroke-width="1" opacity="0.5"/>')
    o.append(f'<line x1="{core[0][0]:.1f}" y1="{core[0][1]:.1f}" x2="{hub[0]}" y2="{hub[1]}" stroke="#fff" stroke-width="1.8" opacity="0.85" stroke-dasharray="5 4"/>')
    for (x, y) in leaves:
        o.append(f'<line x1="{hub[0]}" y1="{hub[1]}" x2="{x:.1f}" y2="{y:.1f}" stroke="#fff" stroke-width="1" opacity="0.5"/>')
        o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.2" fill="#fff" opacity="0.8"/>')
    for (x, y) in core:
        o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5" fill="#fff" opacity="0.95"/>')
    o.append(f'<circle cx="{hub[0]}" cy="{hub[1]}" r="9" fill="#fff" opacity="0.95"/>')
    return "".join(o)


def fig_layers():
    """The request path as a stack: browser, DNS, edge, app, queue, database — with one layer broken on purpose."""
    o = []
    x0, w = 110, 240
    names_y = [212, 252, 292, 332, 372, 412]
    for i, y in enumerate(names_y):
        broken = (i == 3)
        o.append(f'<rect x="{x0}" y="{y}" width="{w}" height="28" rx="3" fill="#fff" fill-opacity="{0.22 if broken else 0.12}" stroke="#fff" stroke-width="{1.6 if broken else 1}" opacity="0.9"{" stroke-dasharray=\"6 4\"" if broken else ""}/>')
        if i < 5:
            o.append(f'<line x1="{x0 + w / 2}" y1="{y + 28}" x2="{x0 + w / 2}" y2="{y + 40}" stroke="#fff" stroke-width="1.2" opacity="0.6"/>')
    # request arrow down the left, response arrow up the right
    o.append(f'<path d="M {x0 - 22} 214 L {x0 - 22} 430 M {x0 - 27} 423 L {x0 - 22} 431 L {x0 - 17} 423" fill="none" stroke="#fff" stroke-width="1.4" opacity="0.6"/>')
    o.append(f'<path d="M {x0 + w + 22} 438 L {x0 + w + 22} 222 M {x0 + w + 17} 229 L {x0 + w + 22} 221 L {x0 + w + 27} 229" fill="none" stroke="#fff" stroke-width="1.4" opacity="0.6"/>')
    # the break mark
    o.append(f'<path d="M {x0 + w - 34} 338 l 8 8 m 0 -8 l -8 8" stroke="#fff" stroke-width="2" opacity="0.95"/>')
    return "".join(o)


def fig_route():
    """A request's route across a map: stations joined by a polyline, with a dive into one station."""
    o = []
    pts = [(80, 400), (140, 350), (205, 372), (265, 300), (330, 318), (385, 240)]
    d = "M " + " L ".join(f"{x} {y}" for x, y in pts)
    o.append(f'<path d="{d}" fill="none" stroke="#fff" stroke-width="2" opacity="0.85" stroke-linejoin="round"/>')
    back = "M " + " L ".join(f"{x + 6} {y + 18}" for x, y in reversed(pts))
    o.append(f'<path d="{back}" fill="none" stroke="#fff" stroke-width="1" opacity="0.4" stroke-dasharray="4 4"/>')
    for i, (x, y) in enumerate(pts):
        o.append(f'<circle cx="{x}" cy="{y}" r="{7 if i in (0, 5) else 5}" fill="#fff" opacity="0.95"/>')
    # dive: a magnified station with an inner section
    cx, cy = 300, 232
    o.append(f'<circle cx="{cx}" cy="{cy}" r="34" fill="#fff" fill-opacity="0.12" stroke="#fff" stroke-width="1.2" opacity="0.8"/>')
    o.append(f'<line x1="{cx - 20}" y1="{cy - 8}" x2="{cx + 20}" y2="{cy - 8}" stroke="#fff" stroke-width="1" opacity="0.6"/>')
    o.append(f'<line x1="{cx - 20}" y1="{cy + 4}" x2="{cx + 12}" y2="{cy + 4}" stroke="#fff" stroke-width="1" opacity="0.6"/>')
    o.append(f'<line x1="{cx - 20}" y1="{cy + 16}" x2="{cx + 16}" y2="{cy + 16}" stroke="#fff" stroke-width="1" opacity="0.6"/>')
    o.append(f'<line x1="265" y1="300" x2="{cx - 12}" y2="{cy + 30}" stroke="#fff" stroke-width="0.9" opacity="0.5"/>')
    # a faint graticule
    for k in range(4):
        o.append(f'<line x1="70" y1="{220 + k * 55}" x2="400" y2="{220 + k * 55}" stroke="#fff" stroke-width="0.6" opacity="0.18"/>')
    return "".join(o)


def fig_replicas():
    """Three replicas behind one entry point; one is struck out and the others take the load — self-healing, drawn."""
    o = []
    ex, ey = 230, 222
    o.append(f'<rect x="{ex-54}" y="{ey-14}" width="108" height="28" rx="14" fill="#fff" fill-opacity="0.18" stroke="#fff" stroke-width="1.4" opacity="0.9"/>')
    reps = [(120, 320), (230, 320), (340, 320)]
    for i, (x, y) in enumerate(reps):
        dead = (i == 1)
        o.append(f'<line x1="{ex}" y1="{ey+14}" x2="{x}" y2="{y-26}" stroke="#fff" stroke-width="{1 if dead else 1.6}" opacity="{0.3 if dead else 0.7}"{" stroke-dasharray=\"4 4\"" if dead else ""}/>')
        o.append(f'<rect x="{x-38}" y="{y-26}" width="76" height="52" rx="4" fill="#fff" fill-opacity="{0.06 if dead else 0.16}" stroke="#fff" stroke-width="1.2" opacity="{0.45 if dead else 0.9}"/>')
        for k in range(3):
            o.append(f'<rect x="{x-28}" y="{y-16+k*14}" width="{56 if not dead else 56}" height="7" rx="1.5" fill="#fff" fill-opacity="{0.12 if dead else 0.4}"/>')
        if dead:
            o.append(f'<path d="M {x-16} {y-16} L {x+16} {y+16} M {x+16} {y-16} L {x-16} {y+16}" stroke="#fff" stroke-width="2.2" opacity="0.9"/>')
    # a new replica rising from the bottom: the reconcile loop
    o.append(f'<rect x="{230-38}" y="{392}" width="76" height="30" rx="4" fill="none" stroke="#fff" stroke-width="1.2" opacity="0.7" stroke-dasharray="5 3"/>')
    o.append(f'<path d="M 230 390 L 230 352 M 225 358 L 230 351 L 235 358" fill="none" stroke="#fff" stroke-width="1.4" opacity="0.8"/>')
    for k, x in enumerate((88, 372)):
        o.append(f'<circle cx="{x}" cy="{404}" r="3" fill="#fff" opacity="0.5"/>')
    return "".join(o)


def fig_bell():
    """A normal density with one tail shaded, and the likelihood curve that estimates its centre."""
    o = []
    x0, w, base = 78, 304, 414
    pts = []
    for k in range(81):
        t = k / 80
        z = (t - 0.5) * 6
        y = base - 150 * math.exp(-0.5 * z * z)
        pts.append((x0 + t * w, y))
    d = "M " + " L ".join(f"{x:.1f} {y:.1f}" for x, y in pts)
    o.append(f'<path d="{d}" fill="none" stroke="#fff" stroke-width="2.4" opacity="0.95"/>')
    tail = [p for p in pts if p[0] >= x0 + 0.78 * w]
    dt = f"M {tail[0][0]:.1f} {base} L " + " L ".join(f"{x:.1f} {y:.1f}" for x, y in tail) + f" L {tail[-1][0]:.1f} {base} Z"
    o.append(f'<path d="{dt}" fill="#fff" fill-opacity="0.28"/>')
    o.append(f'<line x1="{x0}" y1="{base}" x2="{x0+w}" y2="{base}" stroke="#fff" stroke-width="1" opacity="0.5"/>')
    cx = x0 + 0.5 * w
    o.append(f'<line x1="{cx}" y1="{base}" x2="{cx}" y2="{base-150}" stroke="#fff" stroke-width="1" opacity="0.5" stroke-dasharray="4 4"/>')
    # likelihood: a narrow bump above, peaking at the same centre
    lp = []
    for k in range(61):
        t = k / 60
        z = (t - 0.5) * 9
        lp.append((x0 + t * w, 232 - 26 * math.exp(-0.5 * z * z)))
    o.append(f'<path d="M ' + " L ".join(f"{x:.1f} {y:.1f}" for x, y in lp) + '" fill="none" stroke="#fff" stroke-width="1.2" opacity="0.6"/>')
    o.append(f'<circle cx="{cx}" cy="206" r="3.5" fill="#fff" opacity="0.9"/>')
    return "".join(o)


def fig_plan():
    """An execution plan as a tree: a nested loop over an index range scan and a table access, each with its buffer count."""
    o = []
    nodes = {"NL": (230, 236), "IX": (150, 318), "TA": (310, 318), "LF": (150, 398), "RID": (310, 398)}
    edges = [("NL", "IX"), ("NL", "TA"), ("IX", "LF"), ("TA", "RID")]
    for a, b in edges:
        (ax, ay), (bx, by) = nodes[a], nodes[b]
        o.append(f'<line x1="{ax}" y1="{ay+16}" x2="{bx}" y2="{by-16}" stroke="#fff" stroke-width="1.2" opacity="0.6"/>')
    widths = {"NL": 118, "IX": 110, "TA": 110, "LF": 86, "RID": 86}
    hot = {"TA"}
    for k, (x, y) in nodes.items():
        wd = widths[k]
        o.append(f'<rect x="{x-wd/2:.1f}" y="{y-16}" width="{wd}" height="32" rx="4" fill="#fff" fill-opacity="{0.28 if k in hot else 0.12}" stroke="#fff" stroke-width="{1.8 if k in hot else 1.1}" opacity="0.9"/>')
        o.append(f'<rect x="{x-wd/2+10:.1f}" y="{y-5}" width="{wd*0.42:.1f}" height="4" rx="2" fill="#fff" fill-opacity="0.6"/>')
        o.append(f'<rect x="{x+wd/2-26:.1f}" y="{y-5}" width="16" height="4" rx="2" fill="#fff" fill-opacity="{0.95 if k in hot else 0.4}"/>')
    # the buffers scale at the right
    o.append(f'<line x1="392" y1="222" x2="392" y2="414" stroke="#fff" stroke-width="1" opacity="0.35"/>')
    for i, h in enumerate((60, 24, 150, 10)):
        o.append(f'<line x1="386" y1="{414-i*48-h/4}" x2="398" y2="{414-i*48-h/4}" stroke="#fff" stroke-width="1" opacity="0.35"/>')
    return "".join(o)


def fig_var():
    """A profit-and-loss histogram with a fat left tail: the 99 % VaR line and the expected shortfall beyond it."""
    o = []
    x0, w, base = 78, 304, 414
    n = 26
    bw = w / n

    def dens(t):  # losses on the left; a fading exponential tail fattens it
        z = (t - 0.56) * 5.2
        return math.exp(-0.5 * z * z) + 0.16 * math.exp(-t / 0.22)

    peak = max(dens((i + 0.5) / n) for i in range(n))
    var_i = 4
    for i in range(n):
        h = 168 * dens((i + 0.5) / n) / peak
        x = x0 + i * bw
        tail = i < var_i
        o.append(f'<rect x="{x+1:.1f}" y="{base-h:.1f}" width="{bw-2:.1f}" height="{h:.1f}" fill="#fff" fill-opacity="{0.85 if tail else 0.16}" stroke="#fff" stroke-width="0.8" stroke-opacity="{0.9 if tail else 0.45}"/>')
    vx = x0 + var_i * bw
    o.append(f'<line x1="{vx:.1f}" y1="{base}" x2="{vx:.1f}" y2="{base-186}" stroke="#fff" stroke-width="1.6" opacity="0.9" stroke-dasharray="5 4"/>')
    o.append(f'<path d="M {x0+1:.1f} {base-52} L {x0+1:.1f} {base-58} L {vx-3:.1f} {base-58} L {vx-3:.1f} {base-52}" fill="none" stroke="#fff" stroke-width="1.3" opacity="0.85"/>')
    o.append(f'<circle cx="{(x0 + vx) / 2:.1f}" cy="{base-58}" r="3.2" fill="#fff" opacity="0.95"/>')
    o.append(f'<line x1="{x0}" y1="{base}" x2="{x0+w}" y2="{base}" stroke="#fff" stroke-width="1" opacity="0.5"/>')
    return "".join(o)


# ------------------------------------------------------------------ books
BOOKS = [
    dict(key="premath", dept="MATH", code="MATH 100",
         ko="수학 재건", en="Foundations before calculus",
         meta="43 chapters · 4 parts", tech="Jupyter Book", status="PUBLISHED", fig=fig_rebuild),
    dict(key="proof", dept="MATH", code="MATH 150",
         ko="증명법", en="Where proof begins",
         meta="논리 · 집합 · 증명 전략", tech="Jupyter Book", status="PUBLISHED", fig=fig_proof),
    dict(key="calculus", dept="MATH", code="MATH 101",
         ko="역사와 함께 커가는 미적분학", en="Calculus, growing with its history",
         meta="82 rooms · 6 parts · 5th c. BC → 1931", tech="Jupyter Book", status="PUBLISHED", fig=fig_calculus),
    dict(key="linalg", dept="MATH", code="MATH 110",
         ko="선형대수학", en="Linear algebra, 18.06 rebuilt",
         meta="34 lectures · 9 acts", tech="MyST · NumPy", status="PUBLISHED", fig=fig_subspaces),
    dict(key="econpy", dept="ECON", code="ECON 100",
         ko="경제학 파이썬", en="Python for economists",
         meta="8 weeks · notebooks", tech="Quarto", status="PUBLISHED", fig=fig_regression),
    dict(key="econ101", dept="ECON", code="ECON 101",
         ko="경제학원론", en="Principles of economics",
         meta="15 chapters · 4 parts", tech="MyST · open data", status="PUBLISHED", fig=fig_supply_demand),
    dict(key="linalg2", dept="MATH", code="MATH 211",
         ko="선형대수학, 다시 깊게", en="Linear algebra, again and deeper",
         meta="60 chapters · 9 parts · 45 weeks", tech="Jupyter Book · NumPy", status="IN PROGRESS", fig=fig_spectral),
    dict(key="frmrisk", dept="ECON", code="ECON 640",
         ko="잃을 수 있는 돈을 미리 가늠하는 법", en="Financial risk, assembled from scratch",
         meta="73 sessions · 190 lectures · 5 semesters", tech="notebooks · pinned market data", status="IN PROGRESS", fig=fig_var),
    dict(key="eqdiary", dept="ECON", code="ECON 510",
         ko="식 일기", en="Understanding world on equation",
         meta="24 weeks · math camp", tech="MyST · notebooks", status="IN PROGRESS", fig=fig_envelope),
    dict(key="builddb", dept="AI", code="AI 105",
         ko="DB 직접 만들기", en="Oracle, rebuilt in Python",
         meta="19 units · 3 volumes · 10,980 lines", tech="React book · pytest", status="PUBLISHED", fig=fig_block),
    dict(key="netsci", dept="NETS", code="NETS 201",
         ko="경제학자를 위한 네트워크 과학", en="Networks for economists",
         meta="56 chapters · 4 semesters · 1,487 exercises", tech="notebooks · NetworkX", status="PUBLISHED", fig=fig_network),
    dict(key="backend2", dept="DEV", code="DEV 202",
         ko="실무 백엔드 · Level 2", en="Build it, break it, bring it back",
         meta="10 stages · MiniTrade · Docker lab", tech="measured, not assumed", status="IN PROGRESS", fig=fig_layers),
    dict(key="reqpath", dept="DEV", code="DEV 210",
         ko="요청 경로 지도", en="Request path map",
         meta="22 steps · Seoul to Oregon and back", tech="three.js · Blender", status="IN PROGRESS", fig=fig_route),
    dict(key="backend3", dept="DEV", code="DEV 203",
         ko="운영 · 규모 · 신뢰성 · Level 3", en="Run it at scale, 24/7",
         meta="7 sessions · kind · chaos", tech="measured on kind", status="PUBLISHED", fig=fig_replicas),
    dict(key="mathstat", dept="MATH", code="MATH 330",
         ko="수리통계학 × 통계학의 역사", en="Mathematical statistics, with its history",
         meta="16 sessions · 790 pages · 675 exercises", tech="LaTeX · numpy", status="PUBLISHED", fig=fig_bell),
    dict(key="sqltuner", dept="AI", code="AI 100",
         ko="튜너의 1년", en="A tuner's first year",
         meta="19 episodes · 700 graded problems", tech="Oracle 26ai · Docker", status="IN PROGRESS", fig=fig_plan),
]


def build(b):
    sh = Sheet()
    c = DEPT[b["dept"]]
    o = [f'<rect width="{W}" height="{H}" fill="{c}"/>']
    o.append(f'<rect x="16" y="16" width="{W-32}" height="{H-32}" fill="none" stroke="#fff" stroke-width="1" opacity="0.22"/>')

    t, _ = sh.text(b["code"], MONO_B, "mb", 15, PAD, 76, "#ffffff", tracking=2.2, opacity=0.85)
    o.append(t)
    ko_size = sh.fit(b["ko"], NOTO_B, "nb", 31, W - 2 * PAD)
    t, _ = sh.text(b["ko"], NOTO_B, "nb", ko_size, PAD, 126, "#ffffff")
    o.append(t)
    t, _ = sh.text(b["en"], NOTO_R, "nr", 14.5, PAD, 154, "#ffffff", opacity=0.72)
    o.append(t)

    o.append(b["fig"]())

    o.append(f'<line x1="{PAD}" y1="512" x2="{W-PAD}" y2="512" stroke="#fff" stroke-width="1" opacity="0.3"/>')
    t, _ = sh.text(b["meta"], NOTO_R, "nr", 14, PAD, 542, "#ffffff", opacity=0.8)
    o.append(t)
    t, _ = sh.text(b["tech"], NOTO_R, "nr", 12.5, PAD, 566, "#ffffff", opacity=0.55)
    o.append(t)
    t, _ = sh.text(b["status"], MONO_B, "mb", 10.5, W - PAD, 542, "#ffffff",
                   anchor="end", tracking=1.8, opacity=0.85)
    o.append(t)

    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
            f'viewBox="0 0 {W} {H}" role="img" aria-label="{b["code"]} {b["en"]}">'
            + sh.defs_block() + "".join(o) + "</svg>")


if __name__ == "__main__":
    import os
    here = os.path.dirname(os.path.abspath(__file__))
    out = os.path.join(os.path.dirname(here), "img")
    os.makedirs(out, exist_ok=True)
    for b in BOOKS:
        svg = build(b)
        p = os.path.join(out, f"cover-{b['key']}.svg")
        open(p, "w", encoding="utf-8").write(svg)
        print(f"{p}  {len(svg)/1024:.1f} KB")
