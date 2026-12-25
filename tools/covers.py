"""Generates the book covers shown in the README's department strips.

One numbered series: warm paper, the Korean title set large, one figure taken from the
book's own subject, and a band in the department colour carrying the course code. Every
volume sits on the same grid (the constants below); volumes differ by how the title breaks
and by the figure, never by the layout. See "Editing the covers" in README.md.

Run: python covers.py   -> ../img/cover-<key>.svg
"""

import math
import os
import re

from profile_readme import BOOKS as README_BOOKS
from svgtext import Sheet, NOTO_R, NOTO_M, compact, live, noto_serif

SANS_R, SANS_M = live(NOTO_R), live(NOTO_M)
SERIF_R, SERIF_SB, SERIF_B = (live(noto_serif(w)) for w in (400, 600, 700))

# -------------------------------------------------------------- the grid
W, H = 460, 620
L, R = 34, 426                       # measure shared by type and figure
HEAD_Y = 38
TITLE = dict(y=112, lead=71, size=63)        # up to three lines
TITLE4 = dict(y=104, lead=60, size=54)       # four lines
TITLE_MIN = 48                       # 13 px on screen at the README's 127 px width
FIG_TOP, FIG_BASE = 340, 428         # the figure box is x:[L, R], y:[FIG_TOP, FIG_BASE]
CAP_Y = 452
BAND_Y, CODE_Y = 474, 590
PAPER, INK, EDGE = "#f5f0e4", "#211e19", "#b9b09c"

# department -> (ink, field name at the head; the names the README uses)
DEPT = {"MATH": ("#2f6a45", "수학"), "ECON": ("#1c4a78", "경제학"), "NETS": ("#5d4688", "네트워크 과학"),
        "AI": ("#98591a", "인공지능"), "DEV": ("#137378", "소프트웨어")}


def n(v):
    s = f"{v:.1f}"
    s = s[:-2] if s.endswith(".0") else s
    return "0" if s == "-0" else s


def pts(ps):
    return "L".join(f"{n(x)} {n(y)}" for x, y in ps)


class Pen:
    """Marks in one department ink. Figures draw with this and return nothing."""

    def __init__(self, sheet, ink):
        self.sh, self.c, self.out = sheet, ink, []

    def line(self, d, w=1.6, op=None):
        o = f' stroke-opacity="{op}"' if op else ""
        self.out.append(f'<path d="{d}" fill="none" stroke="{self.c}" stroke-width="{n(w)}"{o}/>')

    def fill(self, d, op=None, c=None):
        o = f' fill-opacity="{op}"' if op else ""
        self.out.append(f'<path d="{d}" fill="{c or self.c}"{o}/>')

    def poly(self, ps, op=None, c=None):
        self.fill(f"M{pts(ps)}Z", op, c)

    def rect(self, x, y, w, h, op=None, c=None):
        self.fill(f"M{n(x)} {n(y)}h{n(w)}v{n(h)}h{n(-w)}z", op, c)

    def arrow(self, x1, y1, x2, y2, w=2.2, head=9, op=None):
        a = math.atan2(y2 - y1, x2 - x1)
        bx, by = x2 - head * math.cos(a), y2 - head * math.sin(a)
        self.line(f"M{n(x1)} {n(y1)}L{n(bx)} {n(by)}", w, op)
        k = head * .42
        self.poly([(x2, y2), (bx - k * math.sin(a), by + k * math.cos(a)),
                   (bx + k * math.sin(a), by - k * math.cos(a))], op)

    def text(self, s, size, x, y, face="serif", anchor="start", c=None, tracking=0):
        spec, tag = {"serif": (SERIF_R, "s4"), "semi": (SERIF_SB, "s6"), "bold": (SERIF_B, "s7"),
                     "sans": (SANS_R, "g4"), "sansm": (SANS_M, "g5")}[face]
        frag, w = self.sh.text(s, spec, tag, size, x, y, fill=c or self.c, anchor=anchor, tracking=tracking)
        self.out.append(compact(frag))
        return w


# ================================================================ figures
# Each takes a Pen, stays inside the figure box and returns its caption. Mathematics is
# asserted here; data carry their source; anything invented is captioned as such.

def fig_premath(p):
    """(a + b)^2 cut into a^2, b^2 and the two ab that chapter 13 warns are always dropped."""
    s, b = FIG_BASE - FIG_TOP, 34
    a = s - b
    assert (a + b) ** 2 == a * a + 2 * a * b + b * b
    B, gap = FIG_BASE, (R - L - (s + a + b + a + b)) / 4
    x = L                                                   # the whole square
    p.rect(x, B - s, a, a, .3); p.rect(x + a, B - b, b, b, .3)
    p.rect(x + a, B - s, b, a); p.rect(x, B - b, a, b)
    p.out.append(f'<path d="M{x + a} {B - s}v{s}M{x} {B - b}h{s}" stroke="{PAPER}" stroke-width="2"/>')
    x += s + gap
    p.text("=", 24, x - gap / 2, B - s / 2 + 8, anchor="middle")
    for w, h, op, name, sign in ((a, a, .3, "a²", "+"), (b, a, None, "ab", "+"),
                                 (a, b, None, "ab", "+"), (b, b, .3, "b²", "")):
        p.rect(x, B - h, w, h, op)
        p.text(name, 18, x + w / 2, B - h / 2 + 6, anchor="middle", c=PAPER if op is None else None)
        x += w + gap
        if sign:
            p.text(sign, 20, x - gap / 2, B - b / 2 + 7, anchor="middle")
    return "(a + b)² = a² + 2ab + b², 짙은 두 조각이 빠뜨리기 쉬운 2ab"


def fig_proof(p):
    """Subsets of {a, b, c} ordered by inclusion; a line joins sets that differ by one element."""
    ranks = [[frozenset(s) for s in r] for r in ([""], "abc", ["ab", "ac", "bc"], ["abc"])]
    X, mid, dy, size = (46, 150, 266, 386), 384, 34, 19
    name = lambda s: "{" + ", ".join(sorted(s)) + "}" if s else "∅"
    at, edges = {}, 0
    for x, r in zip(X, ranks):
        for i, s in enumerate(r):
            at[s] = (x, mid + (i - (len(r) - 1) / 2) * dy, p.sh.measure(name(s), SERIF_R, "s4", size) / 2 + 6)
    for lo, hi in zip(ranks, ranks[1:]):
        for s in lo:
            for t in hi:
                if s < t:
                    edges += 1
                    (x1, y1, w1), (x2, y2, w2) = at[s], at[t]
                    p.line(f"M{n(x1 + w1)} {n(y1)}L{n(x2 - w2)} {n(y2)}", 1.8)
    assert len(at) == 2 ** 3 and edges == 3 * 2 ** 2
    for s, (x, y, _) in at.items():
        p.text(name(s), size, x, y + 6, anchor="middle")
    return "세 원소 집합의 부분집합 여덟 개와 포함 관계"


def fig_calculus(p):
    """Archimedes: each generation of inscribed triangles adds 1/4 of the one before."""
    h = FIG_BASE - FIG_TOP
    P = lambda t: (L + (R - L) * (t + 1) / 2, FIG_TOP + h * t * t)
    tri = lambda a, b, c: abs((b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])) / 2
    areas = []
    for g, op in enumerate((None, .62, .36, .18)):
        k, d, s = 2 ** g, "", 0
        for i in range(k):
            t = [P(-1 + (2 * i + j) / k) for j in range(3)]
            d += f"M{pts(t)}Z"
            s += tri(*t)
        p.fill(d, op)
        areas.append(s)
    assert all(abs(v / areas[0] - 4.0 ** -g) < 1e-9 for g, v in enumerate(areas))
    # a parabola is one quadratic Bezier; its control point is where the end tangents meet
    p.line(f"M{pts([P(-1)])}Q{n(P(0)[0])} {n(FIG_TOP - h)} {pts([P(1)])}")
    p.line(f"M{L} {FIG_BASE}H{R}")
    return "아르키메데스, 포물선의 구적: 1 + 1/4 + 1/16 + … = 4/3"


def fig_linalg(p):
    """Strang's picture. Side lengths are in proportion to the dimensions, for r = 3, n = 5, m = 4."""
    r, nn, m, k, w, q = 3, 5, 4, 13.5, 27, math.sqrt(.5)
    oy = FIG_TOP + (r * k + w) * q

    def pair(ox, side, lower):
        e1, e2 = (-side * q, -q), (side * q, -q)
        assert abs(e1[0] * e2[0] + e1[1] * e2[1]) < 1e-12        # the two spaces are perpendicular
        for a, b, op in ((r * k, w, None), (-lower * k, -w, .38)):
            c = [(0, 0), (a, 0), (a, b), (0, b)]
            p.poly([(ox + u * e1[0] + v * e2[0], oy + u * e1[1] + v * e2[1]) for u, v in c], op)

    x1, x2 = 146, 304
    pair(x1, 1, nn - r)
    pair(x2, -1, m - r)
    p.arrow(x1 + 24, oy - 24, x2 - 24, oy - 24, 1.8)
    p.text("A", 20, (x1 + x2) / 2, oy - 31, anchor="middle")
    p.arrow(x1 + 24, oy + 20, x2 - 6, oy + 2, 1.4, 8, .6)          # the nullspace goes to zero
    for x, y, s, a in ((x1 - 34, oy - 20, "행공간 r", "end"), (x1 - 26, oy + 26, "영공간 n − r", "end"),
                       (x2 + 34, oy - 20, "열공간 r", "start"), (x2 + 25, oy + 26, "좌영공간 m − r", "start")):
        p.text(s, 14, x, y, "sansm", a)
    return "네 개의 기본 부분공간. 마주 닿은 두 공간은 서로 수직이다"


def fig_linalg2(p):
    """p = A(A'A)^-1 A'b computed for a plane in R^3, then seen from 25 degrees above it."""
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
    S = lambda v: (112 + dot(v, s), 412 - dot(v, nrm) * cs - dot(v, t) * sn)
    p.poly([S(add(mul(u + v * .45, s), mul(v, t))) for u, v in ((-61, -38), (299, -38), (259, 120), (-101, 120))], .25)
    O, B, Q = S([0, 0, 0]), S(b), S(pr)
    p.arrow(*O, *Q, 3)
    p.arrow(*O, *B, 3)
    p.line(f"M{pts([Q, B])}", 1.8)
    m1, m2 = mul(-11, unit(pr)), mul(11, nrm)
    p.line(f"M{pts([S(add(pr, m1)), S(add(pr, m1, m2)), S(add(pr, m2))])}", 1.2)
    p.text("b", 23, (O[0] + B[0]) / 2 - 12, (O[1] + B[1]) / 2 - 7, "semi", "end")
    p.text("e", 23, B[0] + 10, (B[1] + Q[1]) / 2 + 7, "semi")
    p.text("p", 23, Q[0] + 9, Q[1] + 11, "semi")
    return "b를 평면에 사영하면 p = Pb, 남은 e = b − p는 평면에 수직"


def fig_mathstat(p):
    """Bin(36, 1/2) as bars, the N(18, 9) density as the curve, on one scale."""
    N, lo, hi = 36, 8, 28
    pmf = lambda k: math.comb(N, k) / 2 ** N
    pdf = lambda x: math.exp(-(x - N / 2) ** 2 / (N / 2)) / math.sqrt(math.pi * N / 2)
    assert max(abs(pmf(k) - pdf(k)) for k in range(N + 1)) < .001
    cw, ky = (R - L) / (hi - lo + 1), (FIG_BASE - FIG_TOP - 2) / pdf(N / 2)
    d = "".join(f"M{n(L + (k - lo) * cw + 1.5)} {FIG_BASE}v{n(-pmf(k) * ky)}h{n(cw - 3)}V{FIG_BASE}z"
                for k in range(lo, hi + 1))
    p.fill(d, .42)
    xs = [lo - .5 + (hi - lo + 1) * i / 84 for i in range(85)]
    p.line("M" + pts([(L + (x - lo + .5) * cw, FIG_BASE - pdf(x) * ky) for x in xs]), 2.6)
    p.line(f"M{L} {FIG_BASE}H{R}", 1.2)
    return "드무아브르의 근사: 이항분포 B(36, 1/2)과 정규곡선"


def fig_econpy(p):
    """The converging cobweb of section 6.11, with the book's own parameters."""
    a, b, c, d, price = 100, 3, 10, 2, 16
    prices = [price]
    for _ in range(6):
        prices.append((a - (c + d * prices[-1])) / b)
    assert [round(v, 2) for v in prices] == [16, 19.33, 17.11, 18.59, 17.6, 18.26, 17.82]   # printed in the book
    q0, q1, p0, p1 = 40.6, 50.4, 15.6, 19.75
    X = lambda q: L + (R - L) * (q - q0) / (q1 - q0)
    Y = lambda v: FIG_BASE - (FIG_BASE - FIG_TOP) * (v - p0) / (p1 - p0)
    seg = lambda f, lo, hi: f"M{pts([(X(f(lo)), Y(lo)), (X(f(hi)), Y(hi))])}"
    p.line(seg(lambda v: a - b * v, 16.55, 19.75), 2, .5)          # demand, quantity on the x axis
    p.line(seg(lambda v: c + d * v, 15.6, 19.75), 2, .5)           # supply
    web = [(X(c + d * prices[0]), Y(prices[0]))]
    for old, new in zip(prices, prices[1:]):
        q = c + d * old
        web += [(X(q), Y(new)), (X(c + d * new), Y(new))]
    p.line(f"M{pts(web)}", 2.8)
    p.text("공급", 14, X(49.5) + 5, Y(19.0), "sansm")
    p.text("수요", 14, X(50.2) + 2, Y(16.95), "sansm", "end")
    return "반복문으로 그린 거미집 모형, 가격은 16에서 18로 수렴한다"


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


def fig_econ101(p):
    """Maddison Project Database 2023 (Bolt and van Zanden) through Our World in Data, the
    mirror the book's own notebook reads: grapher/gdp-per-capita-maddison-project-database."""
    data = {k: [None if v == "-" else int(v) for v in s.split()] for k, s in MADDISON.items()}
    assert all(len(v) == 112 for v in data.values())
    lead = [1911 + i for i, (k, g) in enumerate(zip(data["KOR"], data["GBR"])) if k and k > g]
    assert lead == [2020, 2021, 2022]                       # Korea passes the UK only at the end
    lo, hi = math.log(900), math.log(42000)
    X = lambda i: L + (R - L) * i / 111
    Y = lambda v: FIG_BASE - (FIG_BASE - FIG_TOP) * (math.log(v) - lo) / (hi - lo)
    for key, w in (("GBR", 1.6), ("KOR", 3.4)):
        d, pen = "", "M"
        for i, v in enumerate(data[key]):
            if v is None:
                pen = "M"
                continue
            d, pen = d + f"{pen}{n(X(i))} {n(Y(v))}", "L"
        p.line(d, w)
    p.text("영국", 15, L, Y(data["GBR"][0]) - 8, "sansm")
    p.text("한국", 15, L, Y(data["KOR"][0]) - 11, "sansm")
    return "1인당 GDP 1911–2022, 로그 눈금 (매디슨 프로젝트 2023)"


def fig_eqdiary(p):
    """The consumption Euler equation as week 13 writes it, each symbol named."""
    size, base = 39, 374
    runs = [("u′", 0, "한계효용"), ("(c", 0, None), ("t", 1, None), (")", 0, None), (" = ", 0, None),
            ("β", 0, "할인인자"), ("R", 0, "총수익률"), (" ", 0, None), ("E", 2, "조건부 기댓값"),
            ("t", 1, None), ("[u′(", 0, None), ("c", 0, "다음 기 소비"), ("t+1", 1, None), (")]", 0, None)]
    font = lambda k: (SERIF_SB, "s6") if k == 2 else (SERIF_R, "s4")
    sz = lambda k: size * .56 if k == 1 else size
    total = sum(p.sh.measure(s, *font(k), sz(k)) for s, k, _ in runs)
    x, marks = (L + R - total) / 2, []
    assert total <= R - L, total
    for s, k, label in runs:
        w = p.text(s, sz(k), x, base + (8 if k == 1 else 0), "semi" if k == 2 else "serif")
        if label:
            marks.append((x + w / 2, label))
        x += w
    lw = [p.sh.measure(s, SANS_M, "g5", 14) for _, s in marks]
    gap, lx = (R - L - sum(lw)) / (len(lw) - 1), L
    for (mx, s), w in zip(marks, lw):
        p.text(s, 14, lx, FIG_BASE - 1, "sansm")
        p.line(f"M{n(mx)} {base + 12}L{n(lx + w / 2)} {FIG_BASE - 17}", 1.3)
        lx += w + gap
    return "소비의 오일러 방정식, 기호마다 이름을 붙여 읽는다"


def fig_frmrisk(p):
    """Student t(4) loss density in closed form: 95% VaR and the ES beyond it."""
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
    X = lambda t: L + (R - L) * (t - lo) / (hi - lo)
    Y = lambda t: FIG_BASE - (FIG_BASE - FIG_TOP) * f(t) / f(0)
    area = lambda u, v: [(X(u), FIG_BASE)] + [(X(u + (v - u) * i / 60), Y(u + (v - u) * i / 60))
                                              for i in range(61)] + [(X(v), FIG_BASE)]
    p.poly(area(lo, var), .36)
    p.poly(area(var, hi))
    p.line(f"M{L} {FIG_BASE}H{R}", 1.4)
    p.line(f"M{n(X(var))} {FIG_BASE}V{FIG_TOP + 6}", 3)
    p.line(f"M{n(X(es))} {FIG_BASE}V{FIG_TOP + 46}", 3)
    p.text("VaR", 30, X(var) + 9, FIG_TOP + 28, "semi")
    p.text("ES", 30, X(es) + 9, FIG_TOP + 68, "semi")
    return f"손실이 자유도 4인 t 분포일 때 95% VaR {var:.2f}, ES {es:.2f}"


# Zachary's karate club (1977): 34 members, 78 ties. GROUPS is the partition of maximum
# modularity; chapter 27 of the book reaches the same Q = 0.4198 with its own Louvain.
KARATE = {0: "1 2 3 4 5 6 7 8 10 11 12 13 17 19 21 31", 1: "2 3 7 13 17 19 21 30", 2: "3 7 8 9 13 27 28 32",
          3: "7 12 13", 4: "6 10", 5: "6 10 16", 6: "16", 8: "30 32 33", 9: "33", 13: "33", 14: "32 33",
          15: "32 33", 18: "32 33", 19: "33", 20: "32 33", 22: "32 33", 23: "25 27 29 32 33", 24: "25 27 31",
          25: "31", 26: "29 33", 27: "33", 28: "31 33", 29: "32 33", 30: "32 33", 31: "32 33", 32: "33"}
GROUPS = [[16, 6, 5, 4, 10], [11, 12, 17, 21, 19, 7, 13, 3, 1, 0, 2],
          [28, 31, 24, 25, 27, 23], [9, 32, 33, 29, 30, 8, 26, 14, 15, 18, 20, 22]]


def fig_netsci(p):
    """The club as an arc diagram: members in community order, ties inside a community solid."""
    E = [(a, int(b)) for a, s in KARATE.items() for b in s.split()]
    deg = [sum(i in e for e in E) for i in range(34)]
    home = {v: i for i, g in enumerate(GROUPS) for v in g}
    Q = sum(sum(home[a] == home[b] == i for a, b in E) / 78 - (sum(deg[v] for v in g) / 156) ** 2
            for i, g in enumerate(GROUPS))
    assert len(E) == 78 and len(home) == 34 and abs(Q - .4198) < 1e-4, Q
    gap, order = 2.2, [v for g in GROUPS for v in g]
    step = (R - L - 8) / (33 + gap * 3)
    X = {v: L + 4 + step * (i + gap * home[v]) for i, v in enumerate(order)}
    base = FIG_BASE - 9
    ky = (base - FIG_TOP) / max(abs(X[a] - X[b]) / 2 for a, b in E)
    for inside, w, op in ((False, 1.1, .5), (True, 2, None)):
        d = ""
        for a, b in E:
            if (home[a] == home[b]) == inside:
                x1, x2 = sorted((X[a], X[b]))
                r = (x2 - x1) / 2
                d += f"M{n(x1)} {base}A{n(r)} {n(r * ky)} 0 0 1 {n(x2)} {base}"
        p.line(d, w, op)
    for g in GROUPS:
        x = X[g[0]] - 4
        p.rect(x, base + 3, X[g[-1]] + 4 - x, 6)
    return "가라테 클럽 34명의 관계 78개와 커뮤니티 넷, Q = 0.4198"


def fig_builddb(p):
    """One 2,048-byte block to scale, 128 bytes a line, in the format the book fixes in unit 4:
    32 B header, 2 B per slot from the front, rows from the end (3 B row header, then a length
    byte and the data for each column, which makes SMITH 24 bytes and KIM 22)."""
    size = lambda name: 3 + (1 + 4) + (1 + len(name)) + (1 + 4) + (1 + 4)
    assert size("SMITH") == 24 and size("KIM") == 22        # the two sizes the book prints
    emp = "SMITH ALLEN WARD JONES MARTIN BLAKE CLARK SCOTT KING TURNER ADAMS JAMES FORD MILLER".split()
    rows, end = [], 2048
    for name in emp * 4:
        rows.append((end - size(name), end))
        end -= size(name)
    front = 32 + 2 * len(rows)
    assert front < end
    per, lh = 128, (FIG_BASE - FIG_TOP) / 16
    cell = (R - L) / per

    def run(a, b, trim=0.0):
        d = ""
        while a < b:
            k = a // per
            e = min(b, (k + 1) * per)
            x, w = L + (a - k * per) * cell, (e - a) * cell - (trim if e == b else 0)
            d += f"M{n(x)} {n(FIG_TOP + k * lh + .5)}h{n(w)}v{n(lh - 1)}h{n(-w)}z"
            a = e
        return d

    p.fill(run(0, 32))
    p.fill("".join(run(32 + 2 * i, 34 + 2 * i, 2) for i in range(len(rows))), .75)
    p.fill("".join(run(a, b, 2) for a, b in rows), .8)
    p.text(f"빈 공간 {end - front}바이트", 14, (L + R) / 2, FIG_TOP + lh * (front / per + end / per) / 2 + 5,
           "sansm", "middle")
    p.line(f"M{L - 3} {FIG_TOP - 3}H{R + 3}V{FIG_BASE + 3}H{L - 3}Z", 1.2)
    return "2,048바이트 블록 모식도: 행 디렉터리는 앞에서, 행은 끝에서"


def fig_sqltuner(p):
    """Logical reads before and after, to scale. Both numbers are on the book's front page."""
    before, after, h = 5826, 91, 38
    full = R - L
    p.rect(L, FIG_TOP, full, h)
    p.text(f"{before:,}", 31, L + 12, FIG_TOP + 30, "semi", c=PAPER)
    w = full * after / before
    assert abs(w / full - .0156) < 1e-4
    p.rect(L, FIG_BASE - h, w, h)
    p.text(str(after), 31, L + w + 12, FIG_BASE - 8, "semi")
    return "같은 답을 내려고 읽은 블록 수, 고치기 전과 뒤 (Buffers)"


def fig_backend2(p):
    """The failure map of the course page: seven layers of the request path against ten stages.
    Stages 7 to 10 (deploy, observe, secure, architecture) cut through every layer."""
    layers = dict(WEB=(2, 5), DNS=(1,), EDGE=(1, 3), WS=(5,), APP=(3, 9), MQ=(6,), DB=(4,))
    assert set(sum(layers.values(), ())) | {7, 8, 10} == set(range(1, 11))
    x0, rh = L + 44, (FIG_BASE - FIG_TOP) / len(layers)
    cw = (R - x0) / 10
    for i, (name, stages) in enumerate(layers.items()):
        y = FIG_TOP + i * rh
        p.text(name, 11, L, y + rh - 2.4, "sansm")
        p.line(f"M{x0} {n(y + rh / 2)}H{n(x0 + 6 * cw)}", .8, .55)
        for s in stages:
            if s < 7:
                p.rect(x0 + (s - 1) * cw + 1.5, y + 1, cw - 3, rh - 2)
    for s in (7, 8, 9, 10):
        p.rect(x0 + (s - 1) * cw + 1.5, FIG_TOP + 1, cw - 3, FIG_BASE - FIG_TOP - 2, .42)
    y = FIG_TOP + list(layers).index("APP") * rh            # stage 9 also breaks APP itself
    p.rect(x0 + 8 * cw + 1.5, y + 1, cw - 3, rh - 2)
    return "실패 지도: 요청 경로의 일곱 층과 그 층을 깨뜨리는 열 단계"


def fig_backend3(p):
    """Rolling update of six pods with maxSurge 1 and maxUnavailable 0."""
    pods, T, lead, start = 6, 8.0, .8, 1.0
    rh = (FIG_BASE - FIG_TOP) / (pods + 1)
    X = lambda t: L + (R - L) * t / T
    old = [start + lead * (i + 1) for i in range(pods)]     # old pod i leaves when new pod i is ready
    ready = [start + lead * (i + 1) for i in range(pods)]
    for k in range(400):                                    # never fewer than six pods serving
        t = T * k / 400
        assert sum(t < e for e in old) + sum(t >= r for r in ready) == pods
    d_old = "".join(f"M{L} {n(FIG_BASE - rh * (i + 1.5))}H{n(X(e))}" for i, e in enumerate(old))
    d_new = "".join(f"M{n(X(r))} {n(FIG_BASE - rh * (i + .5))}H{R}" for i, r in enumerate(ready))
    d_wait = "".join(f"M{n(X(r - lead) + 4)} {n(FIG_BASE - rh * (i + .5))}H{n(X(r))}" for i, r in enumerate(ready))
    p.line(d_old, rh * .66, .38)
    p.line(d_wait, 1.4)
    p.line(d_new, rh * .66)
    return "롤링 배포 모식도: 파드 여섯 개를 하나씩 새 버전으로"


def fig_reqpath(p):
    """Great circle from Seoul to Hillsboro on an equirectangular graticule, 10 degrees a cell."""
    A, B = (37.5665, 126.9780), (45.5229, -122.9898)
    vec = lambda la, lo: (math.cos(math.radians(la)) * math.cos(math.radians(lo)),
                          math.cos(math.radians(la)) * math.sin(math.radians(lo)), math.sin(math.radians(la)))
    u, v = vec(*A), vec(*B)
    w = math.acos(sum(a * b for a, b in zip(u, v)))
    assert abs(6371 * w / 8432 - 1) < .005                  # the book gives 8,432 km, on the ellipsoid
    route = []
    for i in range(61):
        a, b = math.sin(w * (1 - i / 60)) / math.sin(w), math.sin(w * i / 60) / math.sin(w)
        x, y, z = (a * q + b * r for q, r in zip(u, v))
        route.append((math.degrees(math.atan2(y, x)) % 360, math.degrees(math.asin(z))))
    k, lon0 = (R - L) / 130, 120
    lat0 = 32.5
    top = lat0 + (FIG_BASE - FIG_TOP) / k
    P = lambda lo, la: (L + (lo - lon0) * k, FIG_BASE - (la - lat0) * k)
    assert max(la for _, la in route) < top
    d = "".join(f"M{n(P(lo, 0)[0])} {FIG_TOP}V{FIG_BASE}" for lo in range(120, 251, 10))
    d += "".join(f"M{L} {n(P(0, la)[1])}H{R}" for la in range(40, int(top) + 1, 10))
    p.line(d, .9, .45)
    ends = [P(*route[0]), P(*route[-1])]
    p.rect(ends[0][0] + 10, ends[0][1] - 8, 34, 19, c=PAPER)    # no grid lines through the names
    p.rect(ends[1][0] - 76, ends[1][1] + 2, 66, 19, c=PAPER)
    p.line("M" + pts([P(*q) for q in route]), 3.6)
    for x, y in ends:
        p.rect(x - 5, y - 5, 10, 10)
    p.text("서울", 16, ends[0][0] + 12, ends[0][1] + 7, "sansm")
    p.text("힐즈버러", 16, ends[1][0] - 12, ends[1][1] + 17, "sansm", "end")
    return "서울에서 오리건주 힐즈버러까지 대권 경로, 8,432 km"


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
    dept, number = row["code"].split()
    ink, field = DEPT[dept]
    p = Pen(Sheet(), ink)
    width = lambda s, spec, tag, size, tr=0: p.sh.measure(s, spec, tag, size, tr)

    p.out.append(f'<rect width="{W}" height="{H}" fill="{PAPER}"/>')
    p.text(field, 14, L, HEAD_Y, "sansm")
    p.text("voidmain443", 14, R, HEAD_Y, anchor="end", c=INK)

    T = TITLE4 if len(b["ko"]) > 3 else TITLE
    assert len(b["ko"]) <= 4 and T["size"] >= TITLE_MIN
    for i, line in enumerate(b["ko"]):
        assert width(line, SERIF_B, "s7", T["size"], -1.5) <= R - L + 2, f'{b["key"]}: "{line}" is too wide'
        p.text(line, T["size"], L - 2, T["y"] + i * T["lead"], "bold", c=INK, tracking=-1.5)
    y = T["y"] + (len(b["ko"]) - 1) * T["lead"] + T["size"] * .62
    assert width(b["en"], SERIF_R, "s4", 20) <= R - L, b["en"]
    p.text(b["en"], 20, L, y, c=INK)
    if b.get("note"):
        p.text(b["note"], 15, L, y + 23, "sansm")

    cap = b["fig"](p)
    assert width(cap, SANS_R, "g4", 13) <= R - L, cap
    p.text(cap, 13, L, CAP_Y, "sans")

    p.out.append(f'<rect y="{BAND_Y}" width="{W}" height="{H - BAND_Y}" fill="{ink}"/>')
    if row["status"] == "wip":
        p.text("집필 중", 15, L, BAND_Y + 30, "sans", c=PAPER)
    p.text(dept, 46, L - 1, CODE_Y, "semi", c=PAPER, tracking=.5)
    p.text(number, 130, R + 4, CODE_Y, "semi", anchor="end", c=PAPER, tracking=-2)
    # a hairline keeps the paper's edge on a white page; the band is its own edge
    p.out.append(f'<path d="M.5 {BAND_Y}V.5H{W - .5}V{BAND_Y}" fill="none" stroke="{EDGE}"/>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
            f'role="img" aria-label="{row["code"]} {row["ko"]}">' + "".join(p.out) + "</svg>")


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
