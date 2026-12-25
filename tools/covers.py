"""Generates the book covers shown in the README's department strips.

The covers wear the clothes of www.voidmain443.com: its light page, Pretendard set heavy for
the title, JetBrains Mono for the small labels, and a line drawing in the site's vocabulary
(hairlines, dashed construction lines, round nodes, boxed tags) of one exact thing from the
book. The title takes the top of the cover and the drawing takes the room that is left.
See "Editing the covers" in README.md.

Run: python fonts.py (once), then python covers.py   -> ../img/cover-<key>.svg
"""

import itertools
import math
import os
import re

from profile_readme import BOOKS as README_BOOKS
from svgtext import Sheet, compact, jetbrains_mono, live, noto_serif, pretendard

# -------------------------------------------------------------- the grid
W, H = 460, 620
L, R = 36, 424                       # measure shared by type and drawing
HEAD_Y = 50
TITLE = dict(y=126, size=66, lead=74, gap=36)      # up to three lines
TITLE4 = dict(y=120, size=54, lead=61, gap=32)     # four
TITLE_MIN = 48                       # 13 px on screen at the README's 127 px width
FIG_TOP, FIG_BASE = 300, 556         # the drawing starts below the type, never above FIG_TOP
FOOT_Y = 578.5
# the site's light tokens: --bg, --surface, --ink, --ink-2, --ink-3, and a border grey
PAPER, SURF, INK, INK2, INK3, RULE = "#eceef1", "#f8f9fb", "#0e1116", "#3a414d", "#5a616d", "#c3c8d0"

# department -> the field name at the head, as the README names it
FIELD = {"MATH": "수학", "ECON": "경제학", "NETS": "네트워크 과학", "AI": "인공지능", "DEV": "소프트웨어"}

FACE = {"p": lambda w: live(pretendard(w)), "m": lambda w: live(jetbrains_mono(w)),
        "s": lambda w: live(noto_serif(w))}


def n(v):
    s = f"{v:.1f}"
    s = s[:-2] if s.endswith(".0") else s
    return "0" if s == "-0" else s


def pts(ps):
    return "L".join(f"{n(x)} {n(y)}" for x, y in ps)


def hangul(s):
    return any("\uac00" <= c <= "\ud7a3" for c in s)


class Cv:
    """One cover. Fonts are named by kind and weight: p800 is Pretendard ExtraBold, m500 mono."""

    def __init__(self):
        self.sh, self.out, self.specs = Sheet(), [], {}

    def spec(self, key):
        if key not in self.specs:
            self.specs[key] = FACE[key[0]](int(key[1:]))
        return self.specs[key]

    def has(self, key, s):
        face = self.sh.face(self.spec(key), key)
        return all(c == " " or face.gname(c) for c in s)

    def measure(self, s, key, size, tr=0):
        return self.sh.measure(s, self.spec(key), key, size, tr)

    def text(self, s, key, size, x, y, fill=INK, anchor="start", tr=0):
        assert self.has(key, s), f"{key} cannot set {s!r}"
        frag, w = self.sh.text(s, self.spec(key), key, size, x, y, fill=fill, anchor=anchor, tracking=tr)
        if frag:
            self.out.append(compact(frag))
        return w

    def path(self, d, stroke=None, w=1.0, fill="none", dash=None, op=None, cap=None, join=None):
        a = f' fill="{fill}"'
        if stroke:
            a += f' stroke="{stroke}" stroke-width="{n(w)}"'
        if dash:
            a += f' stroke-dasharray="{dash}"'
        if op is not None:
            a += f' opacity="{op}"'
        if cap:
            a += f' stroke-linecap="{cap}"'
        if join:
            a += f' stroke-linejoin="{join}"'
        self.out.append(f'<path d="{d}"{a}/>')

    def rect(self, x, y, w, h, fill="none", stroke=None, sw=1.0, op=None):
        self.path(f"M{n(x)} {n(y)}h{n(w)}v{n(h)}h{n(-w)}z", stroke, sw, fill, op=op)

    def dot(self, x, y, r, fill=INK, stroke=None, w=1.2):
        a = f' fill="{fill}"' + (f' stroke="{stroke}" stroke-width="{n(w)}"' if stroke else "")
        self.out.append(f'<circle cx="{n(x)}" cy="{n(y)}" r="{n(r)}"{a}/>')

    def arrow(self, x1, y1, x2, y2, w=1.6, head=8, c=INK):
        a = math.atan2(y2 - y1, x2 - x1)
        bx, by = x2 - head * math.cos(a), y2 - head * math.sin(a)
        k = head * .4
        self.path(f"M{n(x1)} {n(y1)}L{n(bx)} {n(by)}", c, w)
        self.path(f"M{pts([(x2, y2), (bx - k * math.sin(a), by + k * math.cos(a)), (bx + k * math.sin(a), by - k * math.cos(a))])}Z",
                  fill=c)

    def hatch(self, x, y, w, h, step=6, c=INK2, sw=.8):
        """45-degree hairlines clipped to a rectangle."""
        d, k = "", x + y + step / 2
        while k < x + w + y + h:
            xa, xb = max(x, k - (y + h)), min(x + w, k - y)
            if xb > xa:
                d += f"M{n(xa)} {n(k - xa)}L{n(xb)} {n(k - xb)}"
            k += step
        self.path(d, c, sw)

    def chip(self, s, x, y, size=10.5, anchor="start", strong=False):
        """A boxed tag, the way the site labels its drawings."""
        key = next(k for k in (("p500",) if hangul(s) else ("m500", "p500", "s400")) if self.has(k, s))
        w = self.measure(s, key, size)
        pad, h = 5, size + 8
        x0 = x - {"start": 0, "middle": w / 2 + pad, "end": w + 2 * pad}[anchor]
        self.rect(x0, y - h / 2, w + 2 * pad, h, INK if strong else SURF, None if strong else RULE)
        self.text(s, key, size, x0 + pad, y + size * .36, PAPER if strong else INK2)
        return x0, x0 + w + 2 * pad


# ================================================================ drawings
# Each takes the cover and its box (x0, y0, x1, y1) and stays inside it. Mathematics is
# asserted here; data carry their source in the docstring; a drawing that is only a
# schematic says so with a 모식도 tag.

def fig_premath(cv, box):
    """(a + b)^2 cut into a^2, b^2 and the two ab, then taken apart. The two ab are hatched."""
    x0, y0, x1, y1 = box
    g = 12
    s = min(y1 - y0 - 74, (x1 - x0 - 72 - g) / 2)
    a = round(s * .62)
    b = s - a
    X0, Y0 = x0 + 22, y0 + 28
    pieces = [(0, 0, a, a, "a²"), (a, 0, b, a, "ab"), (0, a, a, b, "ab"), (a, a, b, b, "b²")]
    assert sum(w * h for *_, w, h, _ in pieces) == s * s == (a + b) ** 2 == a * a + 2 * a * b + b * b
    for u, v, w, h, name in pieces:
        if name == "ab":
            cv.hatch(X0 + u, Y0 + v, w, h)
    cv.rect(X0, Y0, s, s, "none", INK, 2.2)
    cv.path(f"M{n(X0 + a)} {n(Y0)}v{n(s)}M{n(X0)} {n(Y0 + a)}h{n(s)}", INK, 1.4)
    for (p0, p1, label) in ((0, a, "a"), (a, s, "b")):                 # dimension lines
        cv.path(f"M{n(X0 + p0)} {n(Y0 - 15)}H{n(X0 + p1)}M{n(X0 + p0)} {n(Y0 - 20)}v10M{n(X0 + p1)} {n(Y0 - 20)}v10",
                INK3, 1)
        cv.chip(label, X0 + (p0 + p1) / 2, Y0 - 15, 10, "middle")
        cv.path(f"M{n(X0 - 15)} {n(Y0 + p0)}V{n(Y0 + p1)}M{n(X0 - 20)} {n(Y0 + p0)}h10M{n(X0 - 20)} {n(Y0 + p1)}h10",
                INK3, 1)
    XR = x1 - s - g
    cv.text("=", "m500", 24, (X0 + s + XR) / 2, Y0 + s / 2 + 8, INK2, "middle")
    for u, v, w, h, name in pieces:
        x, y = XR + u + (g if u else 0), Y0 + v + (g if v else 0)
        if name == "ab":
            cv.hatch(x, y, w, h)
        cv.rect(x, y, w, h, "none", INK, 1.6)
        cv.chip(name, x + w / 2, y + h / 2, 10.5, "middle", strong=name != "ab")
    cv.chip("(a + b)² = a² + 2ab + b²", x1, y1 - 8, 10.5, "end")


def fig_proof(cv, box):
    """The subsets of {a, b, c} ordered by inclusion: a line joins sets that differ by one element."""
    x0, y0, x1, y1 = box
    ranks = [[frozenset(s) for s in r] for r in ([""], "abc", ["ab", "ac", "bc"], ["abc"])]
    cx, d = (x0 + x1) / 2 + 10, (x1 - x0) * .29
    ys = [y1 - 30 - k * (y1 - y0 - 58) / 3 for k in range(4)]
    name = lambda s: "{" + ", ".join(sorted(s)) + "}" if s else "∅"
    at = {s: (cx + (i - (len(r) - 1) / 2) * d, ys[k]) for k, r in enumerate(ranks) for i, s in enumerate(r)}
    for k, y in enumerate(ys):
        cv.path(f"M{n(x0 + 16)} {n(y)}H{n(x1)}", INK3, .8, dash="2 3")
        cv.text(str(k), "m600", 10.5, x0, y + 4, INK3)
    edges = ""
    for lo, hi in zip(ranks, ranks[1:]):
        for s in lo:
            for t in hi:
                if s < t:
                    edges += f"M{pts([at[s], at[t]])}"
    assert len(at) == 2 ** 3 and edges.count("M") == 3 * 2 ** 2
    cv.path(edges, INK2, 1.4)
    for s, (x, y) in at.items():
        cv.chip(name(s), x, y, 11, "middle", strong=len(s) in (0, 3))
    cv.chip("원소 수", x0, y0 + 4, 10)


def fig_calculus(cv, box):
    """Archimedes: each generation of inscribed triangles adds a quarter of the one before."""
    x0, y0, x1, y1 = box
    top, bot = y0 + 18, y1 - 34
    Pt = lambda t: (x0 + 10 + (x1 - x0 - 20) * (t + 1) / 2, top + (bot - top) * t * t)
    tri = lambda a, b, c: abs((b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])) / 2
    areas = [sum(tri(*[Pt(-1 + (2 * i + j) / 2 ** g) for j in range(3)]) for i in range(2 ** g)) for g in range(4)]
    assert all(abs(v / areas[0] - 4.0 ** -g) < 1e-9 for g, v in enumerate(areas))
    apex = [[Pt(-1 + (2 * i + 1) / 2 ** g) for i in range(2 ** g)] for g in range(4)]
    cv.path("".join(f"M{n(x)} {n(y)}V{n(bot)}" for g in apex for x, y in g), INK3, .8, dash="2 3")
    for g, (c, w) in enumerate(((INK, 2.2), (INK, 1.5), (INK2, 1.1), (INK3, .9))):
        k = 2 ** g
        cv.path("".join("M" + pts([Pt(-1 + (2 * i + j) / k) for j in range(3)]) for i in range(k)), c, w,
                join="round")
    A, B = Pt(-1), Pt(1)
    # a parabola is one quadratic Bezier; its control point is where the end tangents meet
    cv.path(f"M{pts([A])}Q{n(Pt(0)[0])} {n(top - (bot - top))} {pts([B])}", INK, 2.8)
    cv.path(f"M{pts([A, B])}", INK, 1.6)
    cv.path("".join(f"M{n(Pt(-1 + i / 8)[0])} {n(bot + 7)}v{12 if i % 4 == 0 else 6}" for i in range(17)), INK3, 1)
    for g, r in enumerate((6.5, 4.6, 3.4, 2.6)):
        for x, y in apex[g]:
            cv.dot(x, y, r, INK if g < 2 else INK2)
    for x, y in (A, B):
        cv.dot(x, y, 5.5, PAPER, INK, 2)
    cv.chip("1", Pt(0)[0], (top + 2 * bot) / 3 + 4, 12, "middle")
    for t in (-.5, .5):
        a, b, c = Pt(t - .5), Pt(t), Pt(t + .5)
        cv.chip("1/4", (a[0] + b[0] + c[0]) / 3, (a[1] + b[1] + c[1]) / 3 + 3, 10, "middle")
    cv.chip("1 + 1/4 + 1/16 + ... = 4/3", x1, y1 - 2, 10.5, "end")


def fig_linalg(cv, box):
    """Strang's four subspaces. Lengths are in proportion to the dimensions, for r = 3, n = 5, m = 4."""
    x0, y0, x1, y1 = box
    r, nn, m, k, w, q = 3, 5, 4, 26, 40, math.sqrt(.5)
    cx = (x0 + x1) / 2
    oy = (y0 + y1) / 2 + ((r * k + w) - ((nn - r) * k + w)) * q / 2 - 2
    o1, o2 = cx - 100, cx + 100
    frames = []
    for ox, side, lower in ((o1, 1, nn - r), (o2, -1, m - r)):
        e1, e2 = (-side * q, -q), (side * q, -q)
        assert abs(e1[0] * e2[0] + e1[1] * e2[1]) < 1e-12          # the two spaces are perpendicular
        P = lambda u, v, ox=ox, e1=e1, e2=e2: (ox + u * e1[0] + v * e2[0], oy + u * e1[1] + v * e2[1])
        for (a, b), ruled in (((r * k, w), False), ((-lower * k, -w), True)):
            if ruled:                                               # the nullspaces, ruled lengthwise
                cv.path("".join(f"M{pts([P(0, b * j / 5), P(a, b * j / 5)])}" for j in range(1, 5)), INK3, .9)
            cv.path(f"M{pts([P(0, 0), P(a, 0), P(a, b), P(0, b)])}Z", INK, 1.8, join="round")
        frames.append((P, lower))
    cv.arrow(o1 + 36, oy - 42, o2 - 36, oy - 42, 1.6)
    cv.chip("A", cx, oy - 42, 11, "middle", strong=True)
    cv.path(f"M{n(o1 + 22)} {n(oy + 24)}Q{n(cx)} {n(oy + 58)} {n(o2 - 6)} {n(oy + 3)}", INK3, 1, dash="3 3")
    cv.dot(o1, oy, 3.6)
    cv.dot(o2, oy, 3.6)
    cv.chip("0", o2 - 14, oy - 2, 10, "end")
    for (P, lower), up, down, a in zip(frames, ("행공간 · r", "열공간 · r"), ("영공간 · n − r", "좌영공간 · m − r"),
                                       ("middle", "middle")):
        tx, ty = P(r * k, w)
        cv.chip(up, tx, ty - 14, 10, a)
        bx, by = P(-lower * k, -w)
        cv.chip(down, bx, by + 14, 10, a)


def fig_linalg2(cv, box):
    """p = A(A'A)^-1 A'b computed for a plane in R^3, then seen from 25 degrees above it."""
    x0, y0, x1, y1 = box
    dot = lambda u, v: sum(a * b for a, b in zip(u, v))
    mul = lambda k, u: [k * a for a in u]
    add = lambda *vs: [sum(c) for c in zip(*vs)]
    cross = lambda u, v: [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]]
    unit = lambda u: mul(1 / math.sqrt(dot(u, u)), u)
    a1, a2 = [2, 1, 0], [1, -1, 1]                          # columns of A
    s, nrm = unit(a1), unit(cross(a1, a2))
    t = cross(nrm, s)
    b = add(mul(196, s), mul(30, t), mul(66, nrm))
    g11, g12, g22, c1, c2 = dot(a1, a1), dot(a1, a2), dot(a2, a2), dot(a1, b), dot(a2, b)
    det = g11 * g22 - g12 ** 2
    pr = add(mul((g22 * c1 - g12 * c2) / det, a1), mul((g11 * c2 - g12 * c1) / det, a2))
    e = add(b, mul(-1, pr))
    assert max(abs(dot(e, a1)), abs(dot(e, a2))) < 1e-9
    cs, sn = math.cos(math.radians(25)), math.sin(math.radians(25))
    ox, oy = x0 + 78, y1 - 46
    S = lambda v: (ox + dot(v, s), oy - dot(v, nrm) * cs - dot(v, t) * sn)
    corner = lambda u, v: S(add(mul(u + v * .45, s), mul(v, t)))
    quad = [corner(u, v) for u, v in ((-42, -30), (300, -30), (262, 112), (-80, 112))]
    grid = "".join(f"M{pts([corner(-42 + 342 * i / 6 + 0, -30), corner(-80 + 342 * i / 6, 112)])}" for i in range(1, 6))
    grid += "".join(f"M{pts([corner(-42 - 38 * j / 4, -30 + 142 * j / 4), corner(300 - 38 * j / 4, -30 + 142 * j / 4)])}"
                    for j in range(1, 4))
    cv.path(grid, INK3, .8, dash="2 3")
    cv.path(f"M{pts(quad)}Z", INK2, 1.4, join="round")
    O, B, Q = S([0, 0, 0]), S(b), S(pr)
    cv.path(f"M{pts([Q, B])}", INK2, 1.6, dash="4 3")
    m1, m2 = mul(-12, unit(pr)), mul(12, nrm)
    cv.path(f"M{pts([S(add(pr, m1)), S(add(pr, m1, m2)), S(add(pr, m2))])}", INK2, 1.1)
    cv.arrow(*O, *Q, 2.6, 10)
    cv.arrow(*O, *B, 2.6, 10)
    cv.dot(*O, 4)
    cv.dot(*Q, 3.4)
    cv.chip("b", (O[0] + B[0]) / 2 - 14, (O[1] + B[1]) / 2 - 10, 11, "end", strong=True)
    cv.chip("e = b − p", B[0] + 14, (B[1] + Q[1]) / 2, 10.5)
    cv.chip("p = Pb", Q[0] + 14, Q[1] + 16, 10.5)
    cv.chip("평면 C(A)", quad[3][0] + 6, quad[3][1] - 14, 10)


def fig_mathstat(cv, box):
    """Bin(36, 1/2) as columns of balls, a ball for every pitch of probability, under the
    N(18, 9) density on the same scale."""
    x0, y0, x1, y1 = box
    N, lo, hi = 36, 8, 28
    pmf = lambda k: math.comb(N, k) / 2 ** N
    pdf = lambda x: math.exp(-(x - N / 2) ** 2 / (N / 2)) / math.sqrt(math.pi * N / 2)
    assert max(abs(pmf(k) - pdf(k)) for k in range(N + 1)) < .001
    base, cw = y1 - 32, (x1 - x0) / (hi - lo + 1)
    ky = (base - y0 - 22) / pdf(N / 2)
    X = lambda x: x0 + (x - lo + .5) * cw
    ball = cw * .6
    pitch = ball + 2.4
    for k in range(lo, hi + 1):
        count = round(pmf(k) * ky / pitch)
        if count:
            cv.path(f"M{n(X(k))} {n(base - ball / 2 - 1)}V{n(base - ball / 2 - 1 - (count - 1) * pitch)}", INK2, ball,
                    dash=f"0 {n(pitch)}", cap="round")
    cv.path(f"M{n(X(N / 2))} {n(base)}V{n(y0 + 4)}", INK3, .9, dash="2 3")
    xs = [lo - .5 + (hi - lo + 1) * i / 96 for i in range(97)]
    cv.path("M" + pts([(X(x), base - pdf(x) * ky) for x in xs]), INK, 2.4, join="round")
    cv.path(f"M{n(x0)} {n(base + 1)}H{n(x1)}", INK2, 1.2)
    for k in (12, 18, 24):
        cv.path(f"M{n(X(k))} {n(base + 1)}v6", INK3, 1)
        cv.text(str(k), "m500", 10, X(k), base + 19, INK3, "middle")
    cv.chip("B(36, 1/2)", x0, y0 + 14, 10.5)
    cv.chip("N(18, 9)", x1, y0 + 14, 10.5, "end", strong=True)


def fig_econpy(cv, box):
    """The converging cobweb of section 6.11, with the book's own parameters."""
    x0, y0, x1, y1 = box
    a, b, c, d, price = 100, 3, 10, 2, 16
    prices = [price]
    for _ in range(6):
        prices.append((a - (c + d * prices[-1])) / b)
    assert [round(v, 2) for v in prices] == [16, 19.33, 17.11, 18.59, 17.6, 18.26, 17.82]   # printed in the book
    ps = (a - c) / (b + d)
    assert ps == 18 and a - b * ps == c + d * ps == 46
    q0, q1, p0, p1 = 40.6, 50.4, 15.6, 19.75
    gx0, gx1, gy0, gy1 = x0 + 26, x1, y0 + 10, y1 - 28
    X = lambda q: gx0 + (gx1 - gx0) * (q - q0) / (q1 - q0)
    Y = lambda v: gy1 - (gy1 - gy0) * (v - p0) / (p1 - p0)
    cv.path(f"M{n(gx0)} {n(gy0 - 4)}V{n(gy1)}H{n(gx1)}", INK2, 1.2)
    cv.text("p", "m600", 11, x0 + 4, gy0 + 8, INK3)
    cv.text("q", "m600", 11, gx1, gy1 + 18, INK3, "end")
    cv.path(f"M{n(gx0)} {n(Y(ps))}H{n(X(46))}V{n(gy1)}", INK3, .9, dash="2 3")
    seg = lambda f, lo, hi: f"M{pts([(X(f(lo)), Y(lo)), (X(f(hi)), Y(hi))])}"
    cv.path(seg(lambda v: a - b * v, 16.55, 19.75), INK2, 1.5)
    cv.path(seg(lambda v: c + d * v, 15.6, 19.75), INK2, 1.5)
    web = [(X(c + d * prices[0]), Y(prices[0]))]
    for old, new in zip(prices, prices[1:]):
        web += [(X(c + d * old), Y(new)), (X(c + d * new), Y(new))]
    cv.path(f"M{pts(web)}", INK, 2.4, join="round")
    for x, y in web[::2]:
        cv.dot(x, y, 3)
    cv.dot(X(46), Y(ps), 6, "none", INK, 1.3)
    cv.chip("p0 = 16", web[0][0] + 12, web[0][1] + 2, 10.5)
    cv.chip("p* = 18", gx0 + 6, Y(ps) - 14, 10.5, strong=True)
    cv.chip("공급", X(c + d * 19.5) + 8, Y(19.5) + 2, 10.5)
    cv.chip("수요", X(a - b * 16.75) + 8, Y(16.75) + 2, 10.5)


MADDISON = dict(   # GDP per capita, 2011 international dollars, 1911 to 2022; "-" is no observation
    KOR="""1108 1090 1171 1254 1261 1315 1366 1427 1363 1429 1474 1493 1506 1422 1470 1530 1612 1493 1496
1637 1621 1621 1655 1673 1760 1693 2006 1935 1611 1975 2107 1646 1686 - - 916 937 1099 1189 998
991 1038 1317 1373 1411 1382 1467 1518 1556 1548 1606 1620 1721 1835 1917 2094 2232 2468 2764 2975
3222 3388 3822 4113 4362 4856 5368 5856 6266 6064 6399 6821 7612 8304 8859 9756 10865 12040 12759
13874 15056 15712 16503 17720 19089 20205 21056 19625 21541 23108 23804 25251 25679 26647 27443
28516 29717 30118 29968 31538 32225 32826 33712 34573 35358 36255 37296 38214 38936 38607 40278
41321""",
    GBR="""7874 7954 8212 8131 8639 8702 8665 8630 7605 7017 6792 7391 7587 7844 8199 7868 8472 8539 8772
8673 8190 8206 8411 8939 9244 9620 9911 9988 9982 10928 11926 12176 12344 11803 11247 10751 10527
10753 11088 11061 11354 11303 11709 12145 12541 12639 12779 12698 13134 13780 14118 14131 14583
15251 15545 15757 16018 16593 16820 17162 17440 18002 19168 18903 18884 19311 19740 20448 20988
20612 20319 20650 21366 21869 22579 23498 24536 25679 26164 26189 25792 25790 26349 27278 27861
28472 29260 30077 30933 31946 32660 33271 34232 34866 35624 36214 36817 36265 34402 34754 34971
35244 35661 36522 37101 37594 38284 38705 39113 34651 37134 38407""",
)


def fig_econ101(cv, box):
    """Maddison Project Database 2023 (Bolt and van Zanden) through Our World in Data, the
    mirror the book's own notebook reads: grapher/gdp-per-capita-maddison-project-database."""
    x0, y0, x1, y1 = box
    data = {k: [None if v == "-" else int(v) for v in s.split()] for k, s in MADDISON.items()}
    assert all(len(v) == 112 for v in data.values())
    lead = [1911 + i for i, (k, g) in enumerate(zip(data["KOR"], data["GBR"])) if k and k > g]
    assert lead == [2020, 2021, 2022]                       # Korea passes the UK only at the end
    gx0, gx1, gy0, gy1 = x0 + 30, x1, y0 + 6, y1 - 26
    lo, hi = math.log(800), math.log(45000)
    X = lambda yr: gx0 + (gx1 - gx0) * (yr - 1911) / 111
    Y = lambda v: gy1 - (gy1 - gy0) * (math.log(v) - lo) / (hi - lo)
    for v, s in ((1000, "1k"), (2000, "2k"), (5000, "5k"), (10000, "10k"), (20000, "20k"), (40000, "40k")):
        cv.path(f"M{n(gx0)} {n(Y(v))}H{n(gx1)}", INK3, .8, dash="2 3")
        cv.text(s, "m500", 10, x0, Y(v) + 3.5, INK3)
    for yr in (1911, 1950, 1980, 2022):
        cv.path(f"M{n(X(yr))} {n(gy1)}v6", INK3, 1)
        cv.text(str(yr), "m500", 10, X(yr), gy1 + 18, INK3, {1911: "start", 2022: "end"}.get(yr, "middle"))
    cv.path(f"M{n(gx0)} {n(gy1)}H{n(gx1)}", INK2, 1.2)
    for key, c, w in (("GBR", INK3, 1.8), ("KOR", INK, 3)):
        d, pen = "", "M"
        for i, v in enumerate(data[key]):
            if v is None:
                pen = "M"
                continue
            d, pen = d + f"{pen}{n(X(1911 + i))} {n(Y(v))}", "L"
        cv.path(d, c, w, join="round")
        for i in (0, 111):
            cv.dot(X(1911 + i), Y(data[key][i]), 3.6, c)
    xc, yc = X(2020), Y(data["KOR"][109])
    cv.dot(xc, yc, 7.5, "none", INK, 1.4)
    cv.chip("2020 한국 > 영국", xc - 12, yc + 26, 10.5, "end")
    cv.chip("영국", X(1922), Y(data["GBR"][11]) - 15, 10.5, "middle")
    cv.chip("한국", X(1922), Y(data["KOR"][11]) + 17, 10.5, "middle")


def fig_eqdiary(cv, box):
    """The consumption Euler equation as week 13 writes it, every symbol given its name."""
    x0, y0, x1, y1 = box
    lines = [[("u′", 0, "한계효용"), ("(c", 0, None), ("t", 1, None), (")", 0, None), (" =", 0, None)],
             [("β", 0, "할인인자"), ("R", 0, "총수익률"), (" ", 0, None), ("E", 0, "조건부 기댓값"),
              ("t", 1, None), ("[u′(", 0, None), ("c", 0, "다음 기 소비"), ("t+1", 1, None), (")]", 0, None)]]
    size = 60
    sz = lambda k: size * .56 if k == 1 else size
    wide = lambda ln: sum(cv.measure(s, "s400", sz(k)) for s, k, _ in ln)
    size = min(size, (x1 - x0) / wide(lines[1]) * size)
    lead, base, marks = size * 1.22, y0 + size * .9, []
    for li, ln in enumerate(lines):
        x = x0 if li == 0 else x1 - wide(ln)
        for s, k, label in ln:
            w = cv.text(s, "s400", sz(k), x, base + li * lead + (size * .2 if k == 1 else 0))
            if label:
                marks.append((x + w / 2, base + li * lead + size * .3, label))
            x += w
    yl = base + lead + size * .3 + 14
    cv.path(f"M{n(x0)} {n(yl)}H{n(x1)}", INK3, .8, dash="2 3")
    ws = [cv.measure(s, "p500", 10.5) + 10 for *_, s in marks]
    gap = (x1 - x0 - sum(ws)) / (len(ws) - 1)
    x, rows = x0, [yl + 42, yl + 76]
    for i, ((mx, my, s), w) in enumerate(zip(marks, ws)):
        cv.dot(mx, my, 2.6)
        cv.path(f"M{n(mx)} {n(my)}V{n(yl)}L{n(x + w / 2)} {n(rows[i % 2] - 9)}", INK2, 1)
        cv.chip(s, x + w / 2, rows[i % 2], 10.5, "middle")
        x += w + gap
    cv.chip("13주 차", x0, y1 - 8, 10.5)


def fig_frmrisk(cv, box):
    """Student t(4) loss density in closed form: the 95% VaR and the expected shortfall beyond it."""
    x0, y0, x1, y1 = box
    f = lambda t: .375 * (1 + t * t / 4) ** -2.5
    F = lambda t: .5 + .375 * t / math.sqrt(1 + t * t / 4) * (1 - t * t / (12 * (1 + t * t / 4)))
    a, b = 0.0, 10.0
    for _ in range(80):
        m = (a + b) / 2
        a, b = (m, b) if F(m) < .95 else (a, m)
    var = a
    es = f(var) * (4 + var * var) / (3 * .05)
    h = .005                                                # check ES against the integral it is
    num = sum((var + (i + .5) * h) * f(var + (i + .5) * h) * h for i in range(200000)) / .05
    assert abs(var - 2.1318) < 1e-4 and abs(es - num) < 1e-3
    lo, hi = -3.6, 7.4
    base, top = y1 - 30, y0 + 34
    X = lambda t: x0 + (x1 - x0) * (t - lo) / (hi - lo)
    Y = lambda t: base - (base - top) * f(t) / f(0)
    d, t = "", var + .06
    while t < hi:
        d += f"M{n(X(t))} {n(base)}V{n(Y(t))}"
        t += .09
    cv.path(d, INK2, .9)
    cv.path("M" + pts([(X(lo + (hi - lo) * i / 160), Y(lo + (hi - lo) * i / 160)) for i in range(161)]), INK, 2.4,
            join="round")
    cv.path(f"M{n(x0)} {n(base)}H{n(x1)}", INK2, 1.2)
    for v in (-2, 0, 2, 4, 6):
        cv.path(f"M{n(X(v))} {n(base)}v6", INK3, 1)
        cv.text(str(v), "m500", 10, X(v), base + 19, INK3, "middle")
    cv.path(f"M{n(X(var))} {n(base)}V{n(top - 8)}", INK, 1.6)
    cv.path(f"M{n(X(es))} {n(base)}V{n(top + 30)}", INK, 1.6, dash="4 3")
    cv.chip(f"VaR 95% {var:.2f}", X(var) + 8, top - 8, 10.5, strong=True)
    cv.chip(f"ES {es:.2f}", X(es) + 8, top + 26, 10.5)
    cv.chip("t(4) 손실", x0, top - 8, 10.5)


# Zachary's karate club (1977): 34 members, 78 ties. GROUPS is the partition of maximum
# modularity; chapter 27 of the book reaches the same Q = 0.4198 with its own Louvain.
KARATE = {0: "1 2 3 4 5 6 7 8 10 11 12 13 17 19 21 31", 1: "2 3 7 13 17 19 21 30", 2: "3 7 8 9 13 27 28 32",
          3: "7 12 13", 4: "6 10", 5: "6 10 16", 6: "16", 8: "30 32 33", 9: "33", 13: "33", 14: "32 33",
          15: "32 33", 18: "32 33", 19: "33", 20: "32 33", 22: "32 33", 23: "25 27 29 32 33", 24: "25 27 31",
          25: "31", 26: "29 33", 27: "33", 28: "31 33", 29: "32 33", 30: "32 33", 31: "32 33", 32: "33"}
GROUPS = [[16, 6, 5, 4, 10], [11, 12, 17, 21, 19, 7, 13, 3, 1, 0, 2],
          [28, 31, 24, 25, 27, 23], [9, 32, 33, 29, 30, 8, 26, 14, 15, 18, 20, 22]]


def fig_netsci(cv, box):
    """The club on four stacked rings, one ring a community, the way the site draws a network.
    A member sits toward the back of its ring when its ties lead up, toward the front when down."""
    x0, y0, x1, y1 = box
    E = [(a, int(b)) for a, s in KARATE.items() for b in s.split()]
    deg = [sum(i in e for e in E) for i in range(34)]
    home = {v: i for i, g in enumerate(GROUPS) for v in g}
    Q = sum(sum(home[a] == home[b] == i for a, b in E) / 78 - (sum(deg[v] for v in g) / 156) ** 2
            for i, g in enumerate(GROUPS))
    assert len(E) == 78 and len(home) == 34 and abs(Q - .4198) < 1e-4, Q
    order = min(itertools.permutations(range(4)),
                key=lambda o: (sum(abs(o[home[a]] - o[home[b]]) for a, b in E), o))
    nb = {v: [b if a == v else a for a, b in E if v in (a, b)] for v in range(34)}
    cx, rx = (x0 + x1) / 2, (x1 - x0) / 2 - 6
    ry = min(30, (y1 - y0) / 11)
    ys = [y0 + ry + 26 + k * (y1 - y0 - 2 * ry - 62) / 3 for k in range(4)]
    pos = {}
    for gi, g in enumerate(GROUPS):
        lay = order[gi]
        pull = lambda v: sum(order[home[u]] - lay for u in nb[v]) / len(nb[v])
        vs = sorted(g, key=lambda v: (pull(v), -deg[v], v))
        for r, v in enumerate(vs):
            th = -math.pi / 2 + math.pi * (r + .5) / len(vs)
            th = th if r % 2 == 0 else math.pi - th
            pos[v] = (cx + rx * math.cos(th), ys[lay] + ry * math.sin(th), math.sin(th))
    for cy in ys:
        cv.path(f"M{n(cx - rx)} {n(cy)}a{n(rx)} {n(ry)} 0 1 0 {n(2 * rx)} 0a{n(rx)} {n(ry)} 0 1 0 {n(-2 * rx)} 0",
                INK3, .9, dash="3 4")
    inner, cross = "", ""
    for a, b in E:
        (xa, ya, _), (xb, yb, _) = pos[a], pos[b]
        if home[a] == home[b]:
            inner += f"M{n(xa)} {n(ya)}Q{n((xa + xb) / 2)} {n(min(ya, yb) - .14 * abs(xa - xb) - 6)} {n(xb)} {n(yb)}"
        else:
            k = (yb - ya) * .62
            cross += f"M{n(xa)} {n(ya)}C{n(xa)} {n(ya + k)} {n(xb)} {n(yb - k)} {n(xb)} {n(yb)}"
    cv.path(cross, INK3, .9)
    cv.path(inner, INK2, 1)
    for v, (x, y, z) in sorted(pos.items(), key=lambda kv: kv[1][2]):
        r = 1.9 + 1.1 * math.sqrt(deg[v])
        cv.dot(x, y, r, INK if z > -.3 else INK3)
        if deg[v] >= 16:
            cv.dot(x, y, r + 4.5, "none", INK, 1.1)
    cv.chip("34명 · 78개 연결", x0, y1 - 8, 10.5)
    cv.chip("Q = 0.4198", x1, y1 - 8, 10.5, "end")


def fig_builddb(cv, box):
    """One 2,048-byte block to scale, 128 bytes a line, in the format the book fixes in unit 4:
    32 B header, 2 B per slot from the front, rows from the end (3 B row header, then a length
    byte and the data for each column, which makes SMITH 24 bytes and KIM 22). The 56 rows
    are an example, hence the 모식도 tag."""
    x0, y0, x1, y1 = box
    size = lambda name: 3 + (1 + 4) + (1 + len(name)) + (1 + 4) + (1 + 4)
    assert size("SMITH") == 24 and size("KIM") == 22        # the two sizes the book prints
    emp = "SMITH ALLEN WARD JONES MARTIN BLAKE CLARK SCOTT KING TURNER ADAMS JAMES FORD MILLER".split()
    rows, end = [], 2048
    for name in emp * 4:
        rows.append((end - size(name), end))
        end -= size(name)
    front = 32 + 2 * len(rows)
    assert front < end
    per = 128
    top, lh = y0 + 26, (y1 - y0 - 62) / 16
    cell = (x1 - x0) / per

    def run(a, b):
        out = []
        while a < b:
            k = a // per
            e = min(b, (k + 1) * per)
            out.append((x0 + (a - k * per) * cell, top + k * lh, (e - a) * cell, lh))
            a = e
        return out
    cv.path("".join(f"M{n(x0)} {n(top + k * lh)}H{n(x1)}" for k in range(1, 16)), RULE, .8)
    for x, y, w, h in run(0, 32):
        cv.rect(x, y + 1, w, h - 2, INK)
    for i in range(len(rows)):
        for x, y, w, h in run(32 + 2 * i, 34 + 2 * i):
            cv.rect(x + .3, y + 2.5, w - .6, h - 5, INK2)
    for a, b in rows:
        for x, y, w, h in run(a, b):
            cv.rect(x + .5, y + 1.5, w - 1, h - 3, SURF, INK, .9)
    cv.rect(x0, top, x1 - x0, 16 * lh, "none", INK, 1.6)
    k0, k1 = front // per, end // per
    cv.chip(f"빈 공간 {end - front:,}바이트", (x0 + x1) / 2, top + (k0 + k1 + 1) / 2 * lh, 10.5, "middle")
    cv.chip("헤더 32 B · 슬롯 →", x0, top - 13, 10)
    cv.chip("← 행", x1, top - 13, 10, "end")
    cv.chip("2,048바이트 블록", x0, y1 - 8, 10.5)
    cv.chip("모식도", x1, y1 - 8, 10.5, "end")


def fig_sqltuner(cv, box):
    """Logical reads for the same answer, a mark a block, before (5,826) and after (91), both to
    scale. Both numbers are on the book's front page."""
    x0, y0, x1, y1 = box
    before, after, cols = 5826, 91, 97
    pitch = (x1 - x0) / cols
    full, rem = divmod(before, cols)
    assert full * cols + rem == before and 13 * 7 == after
    rh = min(pitch, (y1 - y0 - 84) / (full + 1 + 7))
    yf = y0 + 4 + rh / 2
    dash, sw = f"{n(pitch - 1)} 1", rh - 1
    d = "".join(f"M{n(x0)} {n(yf + i * rh)}h{n(cols * pitch)}" for i in range(full))
    d += f"M{n(x0)} {n(yf + full * rh)}h{n(rem * pitch)}"
    cv.path(d, INK3, sw, dash=dash, op=.5)
    ya = yf + (full + 1) * rh + 30
    xa = x1 - 13 * pitch
    cv.path("".join(f"M{n(xa)} {n(ya + i * rh)}h{n(13 * pitch)}" for i in range(7)), INK, sw, dash=dash)
    yb = yf + full * rh + rh / 2 + 6
    cv.path(f"M{n(x0)} {n(yb)}v6H{n(x1)}v-6M{n(x1 - 6.5 * pitch)} {n(yb + 6)}V{n(ya - rh / 2 - 6)}", INK2, 1)
    cv.chip("고치기 전 5,826 블록", x0, yb + 24, 10.5)
    cv.chip("고친 뒤 91", xa - 12, ya + 3 * rh, 10.5, "end", strong=True)
    cv.chip("같은 답, 읽은 블록 (Buffers)", x0, y1 - 6, 10.5)


def fig_backend2(cv, box):
    """The failure map of the course page: seven layers of the request path against ten stages.
    Stages 7 to 10 (deploy, observe, secure, architecture) cut through every layer."""
    x0, y0, x1, y1 = box
    layers = dict(WEB=(2, 5), DNS=(1,), EDGE=(1, 3), WS=(5,), APP=(3, 9), MQ=(6,), DB=(4,))
    assert set(sum(layers.values(), ())) | {7, 8, 10} == set(range(1, 11))
    gx = x0 + 44
    cw = (x1 - gx) / 10
    rh = min(cw, (y1 - y0 - 66) / len(layers))
    gy = y0 + 22
    for s in range(1, 11):
        cv.text(str(s), "m600", 10, gx + (s - .5) * cw, gy - 8, INK3, "middle")
    for i, (name, stages) in enumerate(layers.items()):
        y = gy + i * rh
        cv.text(name, "m600", 10.5, x0, y + rh / 2 + 4, INK2)
        for s in range(1, 11):
            hit = s in stages or s >= 7
            fill = INK if s in stages else (INK3 if s >= 7 else SURF)
            cv.rect(gx + (s - 1) * cw + 1.5, y + 1.5, cw - 3, rh - 3, fill, None if hit else RULE)
    cv.path(f"M{n(gx + 6 * cw)} {n(gy - 20)}V{n(gy + len(layers) * rh + 6)}", INK, 1.2, dash="3 3")
    cv.chip("층 7 × 단계 10", x0, y1 - 8, 10.5)
    cv.chip("7–10단계는 모든 층에 걸친다", x1, y1 - 8, 10.5, "end")


def fig_backend3(cv, box):
    """Six pods replaced one at a time, never fewer than six serving: a schematic, hence the
    모식도 tag. The other tag quotes stage 1 of the course page (8 s, 0 failures in 250)."""
    x0, y0, x1, y1 = box
    pods, T, lead, start = 6, 8.0, .8, 1.0
    old = [start + lead * (i + 1) for i in range(pods)]     # old pod i leaves when new pod i is ready
    ready = [start + lead * (i + 1) for i in range(pods)]
    for k in range(400):                                    # never fewer than six pods serving
        t = T * k / 400
        assert sum(t < e for e in old) + sum(t >= r for r in ready) == pods
    gx = x0 + 40
    X = lambda t: gx + (x1 - gx) * t / T
    rh = min(30, (y1 - y0 - 66) / pods)
    gy = y0 + 18
    for i in range(pods):
        y = gy + i * rh
        cv.text(f"pod {i + 1}", "m500", 10, x0, y + rh / 2 + 3.5, INK3)
        cv.hatch(X(0), y + 4, X(old[i]) - X(0), rh - 8, 5)
        cv.rect(X(0), y + 4, X(old[i]) - X(0), rh - 8, "none", INK2, 1)
        cv.path(f"M{n(X(ready[i] - lead))} {n(y + rh / 2)}H{n(X(ready[i]))}", INK, 1.2, dash="2 2")
        cv.dot(X(ready[i] - lead), y + rh / 2, 2.4)
        cv.rect(X(ready[i]), y + 4, X(T) - X(ready[i]), rh - 8, INK)
    yb = gy + pods * rh + 8
    cv.path(f"M{n(gx)} {n(yb)}H{n(x1)}", INK2, 1.2)
    for t in range(0, 9, 2):
        cv.path(f"M{n(X(t))} {n(yb)}v6", INK3, 1)
    cv.chip("v1", X(.4), gy - 12, 10)
    cv.chip("v2", X(T) - 2, gy - 12, 10, "end", strong=True)
    cv.chip("롤링 업데이트 8초 · 실패 0/250", x0, y1 - 8, 10.5)
    cv.chip("모식도", x1, y1 - 8, 10.5, "end")


def fig_reqpath(cv, box):
    """Seoul to Hillsboro on an orthographic globe, 20 degrees a meridian. The book gives the
    great-circle distance as 8,432 km."""
    x0, y0, x1, y1 = box
    A, B = (37.5665, 126.9780), (45.5229, -122.9898)
    vec = lambda la, lo: (math.cos(math.radians(la)) * math.cos(math.radians(lo)),
                          math.cos(math.radians(la)) * math.sin(math.radians(lo)), math.sin(math.radians(la)))
    u, v = vec(*A), vec(*B)
    w = math.acos(sum(a * b for a, b in zip(u, v)))
    assert abs(6371 * w / 8432 - 1) < .005                  # the book gives 8,432 km, on the ellipsoid
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2 + 2
    rg = min((x1 - x0) / 2 - 52, (y1 - y0) / 2 - 22)
    la0, lo0 = math.radians(22), math.radians(184)

    def proj(la, lo):
        la, lo = math.radians(la), math.radians(lo)
        c = math.sin(la0) * math.sin(la) + math.cos(la0) * math.cos(la) * math.cos(lo - lo0)
        x = math.cos(la) * math.sin(lo - lo0)
        y = math.cos(la0) * math.sin(la) - math.sin(la0) * math.cos(la) * math.cos(lo - lo0)
        return cx + rg * x, cy - rg * y, c > 0

    def curve(ps):
        d, pen = "", "M"
        for x, y, vis in ps:
            if not vis:
                pen = "M"
                continue
            d, pen = d + f"{pen}{n(x)} {n(y)}", "L"
        return d
    orbit = lambda t: (cx + rg * 1.42 * math.cos(t), cy + rg * .3 * math.sin(t) - rg * .22 * math.cos(t))
    cv.path("M" + pts([orbit(2 * math.pi * i / 90) for i in range(91)]), INK3, .9, dash="3 4")
    cv.dot(cx, cy, rg, PAPER, INK2, 1.6)
    grat = "".join(curve([proj(la, lo) for la in range(-80, 81, 4)]) for lo in range(0, 360, 20))
    grat += "".join(curve([proj(la, lo) for lo in range(0, 361, 4)]) for la in range(-60, 76, 15))
    cv.path(grat, INK3, .7, op=.85)
    cv.path("M" + pts([orbit(math.pi * i / 45) for i in range(46)]), INK3, .9, dash="3 4")
    route = []
    for i in range(81):
        a, b = math.sin(w * (1 - i / 80)) / math.sin(w), math.sin(w * i / 80) / math.sin(w)
        x, y, z = (a * q + b * r for q, r in zip(u, v))
        route.append(proj(math.degrees(math.asin(z)), math.degrees(math.atan2(y, x))))
    assert all(vis for *_, vis in route)
    cv.path(curve(route), INK, 3, cap="round")
    (ax, ay, _), (bx, by, _) = route[0], route[-1]
    for x, y in ((ax, ay), (bx, by)):
        cv.dot(x, y, 5.5)
        cv.dot(x, y, 10, "none", INK, 1)
    cv.chip("서울", ax - 16, ay + 2, 10.5, "end")
    cv.chip("힐즈버러", bx + 16, by + 2, 10.5)
    mx, my, _ = route[40]
    cv.chip("8,432 km", mx, my - 22, 10.5, "middle", strong=True)
    sx, sy = orbit(.5)
    cv.rect(sx - 4, sy - 4, 8, 8, INK)


# ================================================================ volumes
# ko: the title broken by hand, one string per line. note: series name or edition, set small.
# Title and status are checked against BOOKS in profile_readme.py, which owns them.
BOOKS = [
    dict(key="premath", ko=["수학", "재건"], en="Foundations before Calculus", fig=fig_premath),
    dict(key="proof", ko=["차근히", "시작하는", "증명법"], en="Where Proof Begins", fig=fig_proof),
    dict(key="calculus", ko=["역사와 함께", "커가는", "미적분학"], en="Calculus, growing with its history",
         fig=fig_calculus),
    dict(key="linalg", ko=["선형대수 —", "서술과", "파이썬 구현"], en="Linear Algebra, 18.06 rebuilt", fig=fig_linalg),
    dict(key="linalg2", ko=["선형대수학,", "다시 그리고", "깊게"], en="Linear Algebra, Again and Deeper",
         fig=fig_linalg2),
    dict(key="mathstat", ko=["수리통계학 ×", "통계학의", "역사"], en="Mathematical Statistics, with its history",
         fig=fig_mathstat),
    dict(key="econpy", ko=["경제학과", "1학년을 위한", "파이썬"], en="Python for Economists", note="2판",
         fig=fig_econpy),
    dict(key="econ101", ko=["경제학", "원론"], en="Principles of Economics", fig=fig_econ101),
    dict(key="eqdiary", ko=["식 일기"], en="Understanding World on Equation", fig=fig_eqdiary),
    dict(key="frmrisk", ko=["잃을 수 있는", "돈을 미리", "가늠하는 법"], en="Financial Risk, assembled from scratch",
         note="FRM", fig=fig_frmrisk),
    dict(key="netsci", ko=["경제학자를", "위한", "네트워크 과학"], en="Networks for Economists", fig=fig_netsci),
    dict(key="builddb", ko=["Oracle 을", "파이썬으로", "처음부터 만들며", "이해하기"], en="Build a Database",
         fig=fig_builddb),
    dict(key="sqltuner", ko=["튜너의", "1년"], en="A Tuner’s First Year", note="SQL_in_deep", fig=fig_sqltuner),
    dict(key="backend2", ko=["실무", "백엔드"], en="Build it, break it, bring it back", note="Level 2",
         fig=fig_backend2),
    dict(key="backend3", ko=["운영", "규모", "신뢰성"], en="Run it at scale, 24/7", note="Level 3", fig=fig_backend3),
    dict(key="reqpath", ko=["요청 경로", "지도"], en="Request Path Map", fig=fig_reqpath),
]


def readme_row(b):
    """The README's row for this cover; refuses a title that has drifted from it."""
    row = next(r for r in README_BOOKS if r["cover"] == b["key"])
    bare = lambda s: re.sub(r"[\s·()]", "", s)
    left = bare(row["ko"]).replace(bare(b.get("note", "")), "", 1)
    assert left == bare("".join(b["ko"])), f'{b["key"]}: cover says {b["ko"]}, README says {row["ko"]}'
    return row


def build(b):
    row = readme_row(b)
    dept = row["code"].split()[0]
    cv = Cv()
    cv.rect(0, 0, W, H, PAPER)

    w = cv.text(row["code"], "m700", 13.5, L, HEAD_Y, INK, tr=.6)       # MATH 101 —— 수학, as the site heads a section
    cv.path(f"M{n(L + w + 11)} {HEAD_Y - 4.5}h36", INK3, 1)
    cv.text(FIELD[dept], "p600", 13.5, L + w + 58, HEAD_Y, INK2)
    if row["status"] == "wip":
        cv.chip("집필 중", R, HEAD_Y - 5, 11, "end")

    T = TITLE4 if len(b["ko"]) > 3 else TITLE
    assert len(b["ko"]) <= 4 and T["size"] >= TITLE_MIN
    for i, line in enumerate(b["ko"]):
        tr = -T["size"] * .035
        assert cv.measure(line, "p800", T["size"], tr) <= R - L, f'{b["key"]}: "{line}" is too wide'
        cv.text(line, "p800", T["size"], L - 3, T["y"] + i * T["lead"], tr=tr)
    y = T["y"] + (len(b["ko"]) - 1) * T["lead"] + T["gap"]
    size = 18.5
    while cv.measure(b["en"], "p500", size) > R - L:
        size -= .25
    assert size >= 15, b["en"]
    cv.text(b["en"], "p500", size, L, y, INK3)
    if b.get("note"):
        y += 22
        cv.text(b["note"], "p500" if hangul(b["note"]) else "m500", 12.5, L, y, INK3)

    b["fig"](cv, (L, max(y + 44, FIG_TOP), R, FIG_BASE))

    cv.path(f"M{L} {FOOT_Y}H{R}", RULE, 1)
    for i in range(2):                                                    # the site's 2 x 2 mark
        for j in range(2):
            cv.rect(L + i * 7, 591 + j * 7, 5, 5, INK)
    cv.text("voidmain443", "m600", 12, L + 20, 601, INK2)
    cv.text("공부 기록", "p500", 12, R, 601, INK3, "end")
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
            f'role="img" aria-label="{row["code"]} {row["ko"]}">' + "".join(cv.out) + "</svg>")


if __name__ == "__main__":
    out = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "img")
    total = 0
    for b in BOOKS:
        svg = build(b)
        path = os.path.join(out, f"cover-{b['key']}.svg")
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(svg)
        kb = len(svg.encode("utf-8")) / 1024
        total += kb
        assert kb <= 55, f'{b["key"]} is {kb:.1f} KB'
        print(f"cover-{b['key']}.svg  {kb:.1f} KB")
    assert total <= 750
    print(f"{len(BOOKS)} covers  {total:.1f} KB")
