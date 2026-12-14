"""Konu notlarını HTML kaynaktan PDF'e derler.

Kullanım:  python build.py            (tüm *.html)
           python build.py 01_laplace (tek dosya)

Kaynak HTML içinde:
  <pre class="sch"> ... </pre>   -> şematik (aşağıdaki DSL), SVG'ye çevrilir
  <pre class="plot"> {json} </pre> -> grafik (bode / xy), SVG'ye çevrilir
  \\frac{a}{b}, \\sqrt{x}, _{alt}, ^{üst}  -> HTML formül işaretlemesi
  <meta name="out" content="Konular/.../dosya.pdf"> -> çıktı yolu (repo köküne göre)

Şematik DSL (ızgara birimi, 1 birim = 40 px, y aşağı doğru):
  R|C|CP|L|V|VAC|I|D|DZ|DS|SW|Z|AM|VM  x1,y1 x2,y2 ["etiket"] [alt] [c=acc|blue|gray] [d]
  W x1,y1 x2,y2 ...      tel (çoklu nokta)
  G x,y                  toprak
  DOT x,y  /  PORT x,y   bağlantı noktası / açık uç
  NMOS x,y ["etiket"] [bd] [alt]   D=(x,y-1)  S=(x,y+1)  G=(x-1,y)
  NPN  x,y ["etiket"]              C=(x,y-1)  E=(x,y+1)  B=(x-1,y)
  B x1,y1 x2,y2 ["metin"]          kutu
  A x1,y1 x2,y2 ["etiket"]         ok
  SUM x,y                          toplama noktası
  OP x,y ["etiket"]                op-amp: (−)=(x,y-0.5)  (+)=(x,y+0.5)  çıkış=(x+2,y)
  T x,y "metin" [a=start|end] [s=13]
"""
import html
import json
import math
import os
import pathlib
import re
import shlex
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent
REPO = ROOT.parent
U = 40
INK = "#1b1b1b"
COLORS = {"acc": "#c0392b", "blue": "#1f5fa8", "gray": "#8a8a8a", "green": "#2e8b57"}
PALETTE = ["#1f5fa8", "#c0392b", "#2e8b57", "#8e44ad", "#d35400", "#555555"]
EDGE = [r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Google\Chrome\Application\chrome.exe"]


def esc(s):
    return html.escape(s, quote=False)


def svg_text(x, y, s, anchor="middle", size=13, color=INK, italic=False):
    out = []
    for p in re.split(r"(_\{[^}]*\}|\^\{[^}]*\})", s):
        if not p:
            continue
        if p.startswith("_{"):
            out.append(f'<tspan baseline-shift="sub" font-size="{size*0.72:.1f}">{esc(p[2:-1])}</tspan>')
        elif p.startswith("^{"):
            out.append(f'<tspan baseline-shift="super" font-size="{size*0.72:.1f}">{esc(p[2:-1])}</tspan>')
        else:
            out.append(esc(p))
    st = ' font-style="italic"' if italic else ""
    return (f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}" dominant-baseline="central" '
            f'font-size="{size}" fill="{color}" stroke="none"{st}>{"".join(out)}</text>')


def ln(x1, y1, x2, y2, w=None):
    sw = f' stroke-width="{w}"' if w else ""
    return f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}"{sw}/>'


def plus(cx, cy, r=3.2):
    return ln(cx - r, cy, cx + r, cy) + ln(cx, cy - r, cx, cy + r)


# ---- iki uçlu semboller: yerel eksen +x, gövde -h..+h -------------------------
def zig():
    xs = [-20 + 5 * k for k in range(9)]
    ys = [0] + [(-7 if k % 2 else 7) for k in range(1, 8)] + [0]
    pts = " ".join(f"{x},{y}" for x, y in zip(xs, ys))
    return ln(-24, 0, -20, 0) + f'<polyline points="{pts}" fill="none"/>' + ln(20, 0, 24, 0)


SYM = {
    "R": zig,
    "C": lambda: ln(-24, 0, -4, 0) + ln(-4, -13, -4, 13, 2.4) + ln(4, -13, 4, 13, 2.4) + ln(4, 0, 24, 0),
    "CP": lambda: (ln(-24, 0, -4, 0) + ln(-4, -13, -4, 13, 2.4) + '<path d="M 9 -13 Q 2 0 9 13" fill="none" stroke-width="2.4"/>'
                   + ln(5, 0, 24, 0) + plus(-11, -9)),
    "L": lambda: '<path d="M -24 0 a 6 6 0 0 1 12 0 a 6 6 0 0 1 12 0 a 6 6 0 0 1 12 0 a 6 6 0 0 1 12 0" fill="none"/>',
    "V": lambda: ln(-24, 0, -15, 0) + '<circle r="15" fill="white"/>' + ln(15, 0, 24, 0) + plus(-7, 0) + ln(4, 0, 10, 0),
    "VAC": lambda: (ln(-24, 0, -15, 0) + '<circle r="15" fill="white"/>' + ln(15, 0, 24, 0)
                    + '<path d="M 0 -9 Q -8 -4.5 0 0 T 0 9" fill="none"/>'),
    "I": lambda: (ln(-24, 0, -15, 0) + '<circle r="15" fill="white"/>' + ln(15, 0, 24, 0)
                  + ln(-8, 0, 4, 0) + '<polygon points="9,0 2,-4.5 2,4.5" fill="currentColor"/>'),
    "D": lambda: ln(-24, 0, -8, 0) + '<polygon points="-8,-9 -8,9 7,0" fill="currentColor"/>' + ln(7, -10, 7, 10, 2.2) + ln(7, 0, 24, 0),
    "DZ": lambda: (ln(-24, 0, -8, 0) + '<polygon points="-8,-9 -8,9 7,0" fill="currentColor"/>'
                   + '<polyline points="3,-12 7,-10 7,10 11,12" fill="none" stroke-width="2.2"/>' + ln(7, 0, 24, 0)),
    "DS": lambda: (ln(-24, 0, -8, 0) + '<polygon points="-8,-9 -8,9 7,0" fill="currentColor"/>'
                   + '<polyline points="11,-6 11,-10 7,-10 7,10 3,10 3,6" fill="none" stroke-width="2.2"/>' + ln(7, 0, 24, 0)),
    "SW": lambda: (ln(-24, 0, -12, 0) + '<circle cx="-12" r="2.5" fill="white"/>' + ln(-11, -1, 11, -13)
                   + '<circle cx="12" r="2.5" fill="white"/>' + ln(12, 0, 24, 0)),
    "Z": lambda: ln(-24, 0, -18, 0) + '<rect x="-18" y="-8" width="36" height="16" fill="white"/>' + ln(18, 0, 24, 0),
    "AM": lambda: ln(-24, 0, -14, 0) + '<circle r="14" fill="white"/>' + ln(14, 0, 24, 0),
    "VM": lambda: ln(-24, 0, -14, 0) + '<circle r="14" fill="white"/>' + ln(14, 0, 24, 0),
}
LETTER = {"AM": "A", "VM": "V"}


class Sch:
    def __init__(self):
        self.parts = []
        self.xs = []
        self.ys = []

    def box(self, x, y, w=0, h=0):
        self.xs += [x - w, x + w]
        self.ys += [y - h, y + h]

    def text(self, x, y, s, anchor="middle", size=13, color=INK, italic=False):
        plain = re.sub(r"[_^]\{([^}]*)\}", r"\1", s)
        w = len(plain) * size * 0.55
        x0 = x - w / 2 if anchor == "middle" else (x if anchor == "start" else x - w)
        self.xs += [x0, x0 + w]
        self.ys += [y - size * 0.7, y + size * 0.7]
        self.parts.append(svg_text(x, y, s, anchor, size, color, italic))


def P(s):
    x, y = s.split(",")
    return float(x) * U, float(y) * U


def render_sch(src):
    sc = Sch()
    for raw in src.replace(";", "\n").splitlines():
        raw = raw.strip()
        if not raw or raw.startswith("#"):
            continue
        tok = shlex.split(raw)
        kind, args = tok[0].upper(), tok[1:]
        pts = [P(a) for a in args if re.fullmatch(r"-?[\d.]+,-?[\d.]+", a)]
        rest = [a for a in args if not re.fullmatch(r"-?[\d.]+,-?[\d.]+", a)]
        opts = {}
        labels = []
        for r in rest:
            if "=" in r and re.fullmatch(r"[a-z]+=\S+", r):
                k, v = r.split("=", 1)
                opts[k] = v
            elif r in ("alt", "bd", "d"):
                opts[r] = True
            else:
                labels.append(r)
        label = labels[0] if labels else ""
        color = COLORS.get(opts.get("c", ""), INK)
        dash = ' stroke-dasharray="5 4"' if opts.get("d") else ""
        g0 = f'<g stroke="{color}" color="{color}"{dash}>'
        if kind in SYM:
            (x1, y1), (x2, y2) = pts[0], pts[1]
            dx, dy = x2 - x1, y2 - y1
            L = math.hypot(dx, dy)
            ux, uy = dx / L, dy / L
            mx, my = (x1 + x2) / 2, (y1 + y2) / 2
            h = 24
            ang = math.degrees(math.atan2(dy, dx))
            body = (ln(x1, y1, mx - ux * h, my - uy * h) + ln(mx + ux * h, my + uy * h, x2, y2)
                    + f'<g transform="translate({mx:.1f},{my:.1f}) rotate({ang:.1f})">{SYM[kind]()}</g>')
            if kind in LETTER:
                body += svg_text(mx, my, LETTER[kind], size=13, color=color)
            sc.parts.append(g0 + body + "</g>")
            sc.box(x1, y1); sc.box(x2, y2); sc.box(mx, my, 16, 16)
            if label:
                if abs(dx) >= abs(dy):
                    sc.text(mx, my + (26 if opts.get("alt") else -26), label, color=color)
                else:
                    if opts.get("alt"):
                        sc.text(mx - 22, my, label, "end", color=color)
                    else:
                        sc.text(mx + 22, my, label, "start", color=color)
        elif kind == "W":
            p = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
            sc.parts.append(f'{g0}<polyline points="{p}" fill="none"/></g>')
            for x, y in pts:
                sc.box(x, y)
        elif kind == "G":
            x, y = pts[0]
            sc.parts.append(g0 + ln(x, y, x, y + 8) + ln(x - 11, y + 8, x + 11, y + 8) + ln(x - 7, y + 12.5, x + 7, y + 12.5)
                            + ln(x - 3, y + 17, x + 3, y + 17) + "</g>")
            sc.box(x, y + 10, 11, 10)
        elif kind == "DOT":
            x, y = pts[0]
            sc.parts.append(f'<circle cx="{x}" cy="{y}" r="3.2" fill="{color}" stroke="none"/>')
        elif kind == "PORT":
            x, y = pts[0]
            sc.parts.append(f'<circle cx="{x}" cy="{y}" r="3.5" fill="white" stroke="{color}"/>')
            sc.box(x, y, 4, 4)
            if label:
                sc.text(x, y - 16, label, color=color)
        elif kind in ("NMOS", "NPN"):
            x, y = pts[0]
            a = []
            if kind == "NMOS":
                a += [ln(x - 40, y, x - 15, y), ln(x - 15, y - 14, x - 15, y + 14, 2.2)]
                for s0, s1 in ((-17, -8), (-4, 4), (8, 17)):
                    a.append(ln(x - 8, y + s0, x - 8, y + s1, 2.4))
                a += [ln(x - 8, y - 12.5, x, y - 12.5), ln(x, y - 12.5, x, y - 40),
                      ln(x - 8, y + 12.5, x, y + 12.5), ln(x, y + 12.5, x, y + 40),
                      ln(x - 1, y, x, y), ln(x, y, x, y + 12.5),
                      ln(x - 2, y, x - 4, y), f'<polygon points="{x-8},{y} {x-2},{y-4} {x-2},{y+4}" fill="currentColor"/>',
                      ln(x - 2, y, x, y)]
                if opts.get("bd"):
                    bx = x + 16
                    a += [ln(x, y - 26, bx, y - 26), ln(bx, y - 26, bx, y - 7), ln(x, y + 26, bx, y + 26), ln(bx, y + 26, bx, y + 7),
                          f'<polygon points="{bx-7},{y+7} {bx+7},{y+7} {bx},{y-5}" fill="currentColor"/>', ln(bx - 7, y - 6, bx + 7, y - 6, 2),
                          f'<circle cx="{x}" cy="{y-26}" r="2.6" fill="currentColor" stroke="none"/>',
                          f'<circle cx="{x}" cy="{y+26}" r="2.6" fill="currentColor" stroke="none"/>']
                    sc.box(bx, y, 8, 8)
            else:
                a += [ln(x - 40, y, x - 12, y), ln(x - 12, y - 15, x - 12, y + 15, 2.6),
                      ln(x - 12, y - 6, x, y - 16), ln(x, y - 16, x, y - 40),
                      ln(x - 12, y + 6, x, y + 16), ln(x, y + 16, x, y + 40),
                      f'<polygon points="{x},{y+16} {x-8.5},{y+14.5} {x-4},{y+8}" fill="currentColor"/>']
            sc.parts.append(g0 + "".join(a) + "</g>")
            sc.box(x - 40, y); sc.box(x, y - 40); sc.box(x, y + 40)
            if label:
                if opts.get("alt"):
                    sc.text(x - 22, y - 26, label, "end", color=color)
                else:
                    sc.text(x + (30 if opts.get("bd") else 12), y - 2, label, "start", color=color)
        elif kind == "B":
            (x1, y1), (x2, y2) = pts
            sc.parts.append(f'{g0}<rect x="{min(x1,x2)}" y="{min(y1,y2)}" width="{abs(x2-x1)}" height="{abs(y2-y1)}" '
                            f'fill="white" rx="3"/></g>')
            sc.box(x1, y1); sc.box(x2, y2)
            if label:
                lines = label.split("|")
                for i, s in enumerate(lines):
                    sc.text((x1 + x2) / 2, (y1 + y2) / 2 + (i - (len(lines) - 1) / 2) * 16, s, color=color)
        elif kind == "A":
            (x1, y1), (x2, y2) = pts
            c = color if "c" in opts else COLORS["blue"]
            L = math.hypot(x2 - x1, y2 - y1)
            ux, uy = (x2 - x1) / L, (y2 - y1) / L
            hx, hy = x2 - ux * 9, y2 - uy * 9
            sc.parts.append(f'<g stroke="{c}" color="{c}"{dash}>' + ln(x1, y1, hx, hy) +
                            f'<polygon points="{x2:.1f},{y2:.1f} {hx-uy*4.5:.1f},{hy+ux*4.5:.1f} {hx+uy*4.5:.1f},{hy-ux*4.5:.1f}" '
                            f'fill="currentColor"/></g>')
            sc.box(x1, y1); sc.box(x2, y2)
            if label:
                mx, my = (x1 + x2) / 2, (y1 + y2) / 2
                if abs(x2 - x1) >= abs(y2 - y1):
                    sc.text(mx, my + (16 if opts.get("alt") else -14), label, color=c)
                else:
                    sc.text(mx + (-10 if opts.get("alt") else 10), my, label, "end" if opts.get("alt") else "start", color=c)
        elif kind == "SUM":
            x, y = pts[0]
            sc.parts.append(f'{g0}<circle cx="{x}" cy="{y}" r="12" fill="white"/>' + ln(x - 8.5, y - 8.5, x + 8.5, y + 8.5)
                            + ln(x - 8.5, y + 8.5, x + 8.5, y - 8.5) + "</g>")
            sc.box(x, y, 12, 12)
        elif kind == "OP":
            x, y = pts[0]
            a = [f'<polygon points="{x},{y-U} {x},{y+U} {x+2*U},{y}" fill="white"/>',
                 ln(x + 6, y - U / 2, x + 14, y - U / 2), plus(x + 10, y + U / 2, 4)]
            sc.parts.append(g0 + "".join(a) + "</g>")
            sc.box(x, y - U); sc.box(x, y + U); sc.box(x + 2 * U, y)
            if label:
                sc.text(x + 0.75 * U, y + U * 1.05, label, "start", 12, color)
        elif kind == "T":
            x, y = pts[0]
            sc.text(x, y, label, opts.get("a", "middle"), int(opts.get("s", 13)), color, italic=opts.get("i") == "1")
        else:
            raise ValueError(f"bilinmeyen şematik öğesi: {kind}")
    pad = 14
    x0, x1 = min(sc.xs) - pad, max(sc.xs) + pad
    y0, y1 = min(sc.ys) - pad, max(sc.ys) + pad
    w, h = x1 - x0, y1 - y0
    return (f'<svg class="schsvg" viewBox="{x0:.0f} {y0:.0f} {w:.0f} {h:.0f}" width="{w*0.78:.0f}" '
            f'xmlns="http://www.w3.org/2000/svg" stroke="{INK}" stroke-width="1.6" stroke-linecap="round" '
            f'stroke-linejoin="round" font-family="Cambria, Georgia, serif">{"".join(sc.parts)}</svg>')


# ---- grafikler -----------------------------------------------------------------
MATH = {k: getattr(math, k) for k in dir(math) if not k.startswith("_")}
MATH.update(abs=abs, min=min, max=max)


def eng(v):
    for p, s in ((1e9, "G"), (1e6, "M"), (1e3, "k"), (1, ""), (1e-3, "m"), (1e-6, "µ"), (1e-9, "n")):
        if abs(v) >= p * 0.999:
            r = v / p
            return (f"{r:.0f}" if abs(r - round(r)) < 1e-6 else f"{r:g}") + s
    return f"{v:g}"


def nice_step(span, n=6):
    raw = span / n
    m = 10 ** math.floor(math.log10(raw))
    for k in (1, 2, 2.5, 5, 10):
        if raw <= k * m:
            return k * m
    return 10 * m


class Axes:
    def __init__(self, x0, y0, w, h, xr, yr, logx=False, logy=False):
        self.x0, self.y0, self.w, self.h = x0, y0, w, h
        self.xr, self.yr, self.logx, self.logy = xr, yr, logx, logy

    def X(self, x):
        a, b = self.xr
        if self.logx:
            return self.x0 + (math.log10(x) - math.log10(a)) / (math.log10(b) - math.log10(a)) * self.w
        return self.x0 + (x - a) / (b - a) * self.w

    def Y(self, y):
        a, b = self.yr
        if self.logy:
            return self.y0 + self.h - (math.log10(y) - math.log10(a)) / (math.log10(b) - math.log10(a)) * self.h
        return self.y0 + self.h - (y - a) / (b - a) * self.h

    def frame(self, xlabel, ylabel, ystep=None, xticks=True, xunit=""):
        o = []
        a, b = self.xr
        if self.logx:
            d = math.floor(math.log10(a))
            while 10 ** d <= b * 1.0001:
                for m in range(1, 10):
                    v = m * 10 ** d
                    if a <= v <= b * 1.0001:
                        X = self.X(v)
                        o.append(f'<line x1="{X:.1f}" y1="{self.y0}" x2="{X:.1f}" y2="{self.y0+self.h}" stroke="#{"c8c8c8" if m==1 else "ececec"}"/>')
                        if m == 1 and xticks:
                            o.append(svg_text(X, self.y0 + self.h + 13, eng(v) + xunit, size=11, color="#444"))
                d += 1
        else:
            st = nice_step(b - a)
            v = math.ceil(a / st) * st
            while v <= b + 1e-9:
                X = self.X(v)
                o.append(f'<line x1="{X:.1f}" y1="{self.y0}" x2="{X:.1f}" y2="{self.y0+self.h}" stroke="#e2e2e2"/>')
                if xticks:
                    o.append(svg_text(X, self.y0 + self.h + 13, f"{v:g}", size=11, color="#444"))
                v += st
        a, b = self.yr
        if self.logy:
            d = math.floor(math.log10(a))
            while 10 ** d <= b * 1.0001:
                for m in range(1, 10):
                    v = m * 10 ** d
                    if a <= v <= b * 1.0001:
                        Y = self.Y(v)
                        o.append(f'<line x1="{self.x0}" y1="{Y:.1f}" x2="{self.x0+self.w}" y2="{Y:.1f}" stroke="#{"c8c8c8" if m==1 else "ececec"}"/>')
                        if m == 1:
                            o.append(svg_text(self.x0 - 6, Y, eng(v), "end", 11, "#444"))
                d += 1
        else:
            st = ystep or nice_step(b - a, 5)
            v = math.ceil(a / st - 1e-9) * st
            while v <= b + 1e-9:
                Y = self.Y(v)
                o.append(f'<line x1="{self.x0}" y1="{Y:.1f}" x2="{self.x0+self.w}" y2="{Y:.1f}" stroke="#e2e2e2"/>')
                o.append(svg_text(self.x0 - 6, Y, f"{round(v, 6):g}", "end", 11, "#444"))
                v += st
        o.append(f'<rect x="{self.x0}" y="{self.y0}" width="{self.w}" height="{self.h}" fill="none" stroke="#777"/>')
        if xlabel:
            o.append(svg_text(self.x0 + self.w / 2, self.y0 + self.h + 30, xlabel, size=12, color="#222"))
        if ylabel:
            cx, cy = self.x0 - 44, self.y0 + self.h / 2
            o.append(f'<g transform="rotate(-90 {cx} {cy})">{svg_text(cx, cy, ylabel, size=12, color="#222")}</g>')
        return "".join(o)

    def curve(self, xs, ys, color, width=2, dash=None):
        segs, cur = [], []
        ya, yb = sorted(self.yr)
        for x, y in zip(xs, ys):
            if y is None or isinstance(y, complex) or math.isnan(y) or math.isinf(y) or (self.logy and y <= 0):
                if cur:
                    segs.append(cur); cur = []
                continue
            if y < ya or y > yb:
                if cur:
                    segs.append(cur); cur = []
                continue
            cur.append(f"{self.X(x):.1f},{self.Y(y):.1f}")
        if cur:
            segs.append(cur)
        da = f' stroke-dasharray="{dash}"' if dash else ""
        return "".join(f'<polyline points="{" ".join(s)}" fill="none" stroke="{color}" stroke-width="{width}"{da}/>' for s in segs)


def samples(a, b, log, n=500):
    if log:
        la, lb = math.log10(a), math.log10(b)
        return [10 ** (la + (lb - la) * i / (n - 1)) for i in range(n)]
    return [a + (b - a) * i / (n - 1) for i in range(n)]


def polyval(c, s):
    if c and isinstance(c[0], list):
        r = 1
        for f in c:
            r *= polyval(f, s)
        return r
    r = 0
    for k in c:
        r = r * s + k
    return r


def ev(expr, var, v):
    try:
        return eval(expr, {"__builtins__": {}}, dict(MATH, **{var: v}))
    except (ValueError, ZeroDivisionError, OverflowError):
        return None


def legend(items, x, y):
    o = []
    for i, (lab, col, dash) in enumerate(items):
        yy = y + i * 17
        da = f' stroke-dasharray="{dash}"' if dash else ""
        o.append(f'<line x1="{x}" y1="{yy}" x2="{x+22}" y2="{yy}" stroke="{col}" stroke-width="2.2"{da}/>')
        o.append(svg_text(x + 28, yy, lab, "start", 11.5, "#222"))
    w = max((len(re.sub(r"[_^]\{([^}]*)\}", r"\1", l)) for l, _, _ in items), default=0) * 6.4 + 40
    return f'<rect x="{x-6}" y="{y-10}" width="{w}" height="{len(items)*17+4}" fill="white" fill-opacity="0.9" stroke="#ccc"/>' + "".join(o), w


def render_plot(spec):
    spec = json.loads(spec)
    W = spec.get("w", 640)
    curves = spec["curves"]
    out = []
    items = []
    if spec["type"] == "bode":
        fa, fb = spec["f"]
        fs = samples(fa, fb, True)
        showph = spec.get("phase", True)
        hm = spec.get("hm", 190)
        hp = 150 if showph else 0
        H = 24 + hm + (30 + hp if showph else 0) + 46
        ax1 = Axes(70, 14, W - 90, hm, (fa, fb), spec.get("mag", [-60, 20]), logx=True)
        ax2 = Axes(70, 14 + hm + 26, W - 90, hp, (fa, fb), spec.get("ph", [-180, 0]), logx=True) if showph else None
        out.append(ax1.frame("" if showph else "frekans f (Hz)", "|H| (dB)", spec.get("magstep"), xticks=not showph))
        if showph:
            out.append(ax2.frame("frekans f (Hz)", "faz (°)", spec.get("phstep", 45)))
        for i, c in enumerate(curves):
            col = c.get("color", PALETTE[i % len(PALETTE)])
            dash = c.get("dash")
            if "tf" in c:
                tf = c["tf"]
                mags, phs, prev, off = [], [], None, 0
                for f in fs:
                    s = 2j * math.pi * f
                    h = tf.get("k", 1) * polyval(tf["num"], s) / polyval(tf["den"], s)
                    if "delay" in tf:
                        h *= complex(math.cos(-2 * math.pi * f * tf["delay"]), math.sin(-2 * math.pi * f * tf["delay"]))
                    mags.append(20 * math.log10(abs(h)))
                    p = math.degrees(math.atan2(h.imag, h.real))
                    if prev is not None:
                        while p + off - prev > 180:
                            off -= 360
                        while p + off - prev < -180:
                            off += 360
                    p += off
                    prev = p
                    phs.append(p)
                if "phase0" in tf:
                    shift = round((tf["phase0"] - phs[0]) / 360) * 360
                    phs = [p + shift for p in phs]
            else:
                mags = [ev(c["mag"], "f", f) for f in fs]
                phs = [ev(c["ph"], "f", f) for f in fs] if "ph" in c else None
            out.append(ax1.curve(fs, mags, col, c.get("width", 2), dash))
            if showph and phs:
                out.append(ax2.curve(fs, phs, col, c.get("width", 2), dash))
            if c.get("label"):
                items.append((c["label"], col, dash))
        for m in spec.get("marks", []):
            ax = ax1 if m.get("panel", "mag") == "mag" else ax2
            out.append(mark(ax, m))
    else:
        xa, xb = spec["x"]
        ya, yb = spec["y"]
        H = spec.get("h", 260) + 60
        ax = Axes(70, 14, W - 90, spec.get("h", 260), (xa, xb), (ya, yb), spec.get("logx", False), spec.get("logy", False))
        out.append(ax.frame(spec.get("xlabel", ""), spec.get("ylabel", ""), spec.get("ystep")))
        xs = samples(xa, xb, spec.get("logx", False))
        for i, c in enumerate(curves):
            col = c.get("color", PALETTE[i % len(PALETTE)])
            dash = c.get("dash")
            if "pts" in c:
                px = [p[0] for p in c["pts"]]
                py = [p[1] for p in c["pts"]]
                out.append(ax.curve(px, py, col, c.get("width", 2), dash))
            else:
                out.append(ax.curve(xs, [ev(c["expr"], "x", x) for x in xs], col, c.get("width", 2), dash))
            if c.get("label"):
                items.append((c["label"], col, dash))
        for m in spec.get("marks", []):
            out.append(mark(ax, m))
    if items:
        lp = spec.get("legend", "tr")
        if lp != "none":
            _, lw = legend(items, 0, 0)
            lx = 70 + 10 if lp in ("tl", "bl") else W - 20 - lw
            ly = 28 if lp in ("tr", "tl") else spec.get("h", spec.get("hm", 190)) - len(items) * 17 + 4
            out.append(legend(items, lx, ly)[0])
    return (f'<svg class="plotsvg" viewBox="0 0 {W} {H}" width="{W*0.82:.0f}" xmlns="http://www.w3.org/2000/svg" '
            f'font-family="Segoe UI, Arial, sans-serif">{"".join(out)}</svg>')


def mark(ax, m):
    col = m.get("color", "#444")
    if "text" in m:
        return svg_text(ax.X(m["x"]), ax.Y(m["y"]), m["text"], m.get("a", "middle"), m.get("s", 11.5), col)
    if "vline" in m:
        X = ax.X(m["vline"])
        return f'<line x1="{X:.1f}" y1="{ax.y0}" x2="{X:.1f}" y2="{ax.y0+ax.h}" stroke="{col}" stroke-dasharray="4 3"/>'
    if "hline" in m:
        Y = ax.Y(m["hline"])
        return f'<line x1="{ax.x0}" y1="{Y:.1f}" x2="{ax.x0+ax.w}" y2="{Y:.1f}" stroke="{col}" stroke-dasharray="4 3"/>'
    if "dot" in m:
        x, y = m["dot"]
        return f'<circle cx="{ax.X(x):.1f}" cy="{ax.Y(y):.1f}" r="3.5" fill="{col}"/>'
    return ""


# ---- formül makroları ----------------------------------------------------------
def group(s, i):
    """s[i] == '{' ise eşleşen kapanışa kadar içeriği ve sonraki indeksi döndürür."""
    depth = 0
    for j in range(i, len(s)):
        if s[j] == "{":
            depth += 1
        elif s[j] == "}":
            depth -= 1
            if depth == 0:
                return s[i + 1:j], j + 1
    raise ValueError("kapanmayan parantez: " + s[i:i + 40])


def macros(s):
    out, i = [], 0
    pat = re.compile(r"\\frac\{|\\sqrt\{|_\{|\^\{")
    while True:
        m = pat.search(s, i)
        if not m:
            out.append(s[i:])
            break
        out.append(s[i:m.start()])
        tok = m.group()
        a, j = group(s, m.end() - 1)
        if tok == "\\frac{":
            b, j = group(s, j)
            out.append(f'<span class="fr"><span>{macros(a)}</span><span>{macros(b)}</span></span>')
        elif tok == "\\sqrt{":
            out.append(f'<span class="sq">√<span>{macros(a)}</span></span>')
        elif tok == "_{":
            out.append(f"<sub>{macros(a)}</sub>")
        else:
            out.append(f"<sup>{macros(a)}</sup>")
        i = j
    return "".join(out)


def build(src: pathlib.Path):
    text = src.read_text(encoding="utf-8")
    out_rel = re.search(r'<meta name="out" content="([^"]+)"', text).group(1)
    css = (ROOT / "notlar.css").read_text(encoding="utf-8")
    foot = re.search(r'<meta name="footer" content="([^"]+)"', text)
    if foot:
        css = css.replace("Aşama 0 — Temeller", foot.group(1))
    holders = []

    def sub_fig(m):
        body = html.unescape(m.group(2))
        svg = render_sch(body) if m.group(1) == "sch" else render_plot(body)
        holders.append(svg)
        return f"@@FIG{len(holders)-1}@@"

    text = re.sub(r'<pre class="(sch|plot)">(.*?)</pre>', sub_fig, text, flags=re.S)
    head, body = text.split("<body>", 1)
    body = macros(body.replace("\\left", "").replace("\\right", ""))
    text = head + "<body>" + body
    for k, svg in enumerate(holders):
        text = text.replace(f"@@FIG{k}@@", svg)
    text = text.replace('<link rel="stylesheet" href="notlar.css">', f"<style>{css}</style>")
    bdir = ROOT / "build"
    bdir.mkdir(exist_ok=True)
    out_html = bdir / src.name
    out_html.write_text(text, encoding="utf-8")
    pdf = REPO / out_rel
    pdf.parent.mkdir(parents=True, exist_ok=True)
    edge = next(p for p in EDGE if os.path.exists(p))
    with tempfile.TemporaryDirectory() as prof:
        subprocess.run([edge, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", f"--user-data-dir={prof}",
                        f"--print-to-pdf={pdf}", out_html.as_uri()], check=True, capture_output=True, timeout=120)
    print("PDF:", pdf.relative_to(REPO))


if __name__ == "__main__":
    names = sys.argv[1:]
    files = sorted(ROOT.glob("*.html"))
    if names:
        files = [f for f in files if any(n in f.stem for n in names)]
    for f in files:
        build(f)
