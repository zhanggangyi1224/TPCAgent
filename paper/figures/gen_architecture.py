"""Generate architecture.svg (Fig. 1, system overview).
1 SVG user unit = 1 pt; width = \\textwidth = 512.15 pt, so printed size = font-size.
Text widths use the macOS Times New Roman metrics in /System/Library/Fonts/Supplemental.
Usage: python3 gen_architecture.py architecture.svg
"""
import sys
from fontTools.ttLib import TTFont
SUP = "/System/Library/Fonts/Supplemental/"
FONTS = {(False, False): "Times New Roman.ttf", (True, False): "Times New Roman Italic.ttf",
         (False, True): "Times New Roman Bold.ttf", (True, True): "Times New Roman Bold Italic.ttf"}
_m = {}
def tw(s, size, it=False, bd=False):
    k = (it, bd)
    if k not in _m:
        f = TTFont(SUP + FONTS[k]); _m[k] = (f.getBestCmap(), f["hmtx"].metrics, f["head"].unitsPerEm)
    cm, hm, upm = _m[k]
    w = 0
    for ch in s:
        g = cm.get(ord(ch)); w += hm[g][0] if g else upm * 0.5
    return w * size / upm

W, H = 512.15, 344.0
out, texts = [], []
MIN = 8.0
def esc(s): return s.replace("&", "&amp;").replace("<", "&lt;")
def T(x, y, s, size=8, anchor="start", it=False, bd=False, fill="#111", fit=None, fam=None):
    assert size >= MIN, (s, size)
    w = tw(s, size, it, bd)
    x0 = x - (w / 2 if anchor == "middle" else w if anchor == "end" else 0)
    if fit:  # (xmin, xmax): text must lie inside
        assert fit[0] - 0.01 <= x0 and x0 + w <= fit[1] + 0.01, ("overflow", s, round(x0, 1), round(x0 + w, 1), fit)
    texts.append((s, size, round(x0, 1), round(x0 + w, 1), y))
    st = (' font-style="italic"' if it else "") + (' font-weight="bold"' if bd else "")
    ff = f' font-family="{fam}"' if fam else ""
    # cairo puts the outline-less space glyph into a Type 3 font, so multi-word labels
    # are emitted word by word at measured offsets and no space glyph reaches the PDF.
    xw, sp = x0, tw(" ", size, it, bd)
    for word in s.split(" "):
        if word:
            out.append(f'<text x="{xw:.2f}" y="{y:.2f}" font-size="{size}"{st} fill="{fill}"{ff}>{esc(word)}</text>')
        xw += tw(word, size, it, bd) + sp
    return x0, x0 + w
def R(x, y, w, h, fill="#fff", stroke="#555", sw=0.8, rx=2, dash=None, extra=""):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    out.append(f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}{extra}/>')
def P(d, stroke="#333", sw=0.8, fill="none", dash=None, arrow=False, color_arrow=None, extra=""):
    a = f' marker-end="url(#{color_arrow or "ah"})"' if arrow else ""
    ds = f' stroke-dasharray="{dash}"' if dash else ""
    out.append(f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{ds}{a}{extra}/>')
def cube(x, y, s, face, top, side):
    d = s * 0.35
    out.append(f'<path d="M{x},{y} h{s} v{s} h{-s} z" fill="{face}" stroke="#555" stroke-width="0.5"/>')
    out.append(f'<path d="M{x},{y} l{d},{-d} h{s} l{-d},{d} z" fill="{top}" stroke="#555" stroke-width="0.5"/>')
    out.append(f'<path d="M{x+s},{y} l{d},{-d} v{s} l{-d},{d} z" fill="{side}" stroke="#555" stroke-width="0.5"/>')
CUBES = [("#fbe3e3", "#fdf1f1", "#e8c4c4"), ("#dcebf8", "#eef5fc", "#bcd3ea"), ("#e1efe1", "#f0f8f0", "#c3dbc3")]
def cells(x, y, w, h, n, hl=()):
    ch = h / n
    d = 2.2
    P(f"M{x},{y} l{d},{-d} h{w} v{h} l{-d},{d} v{-h} z", stroke="#666", sw=0.5, fill="#e3e7eb")
    for i in range(n):
        R(x, y + i * ch, w, ch, fill="#f39c12" if i in hl else "#fff", stroke="#666", sw=0.5, rx=0)
def heat(x, y, cols, rows, c, seed=7):
    vals = [0.15, 0.55, 0.3, 0.8, 0.2, 0.45, 0.65, 0.25, 0.4, 0.9, 0.35, 0.5]
    k = seed
    for r in range(rows):
        for q in range(cols):
            v = vals[k % len(vals)]; k += 5
            col = f"rgb({int(250-12*v)},{int(232-120*v)},{int(222-150*v)})"
            out.append(f'<rect x="{x+q*c:.2f}" y="{y+r*c:.2f}" width="{c}" height="{c}" fill="{col}" stroke="#fff" stroke-width="0.4"/>')
def xmark(cx, cy, s=3.2, sw=1.1):
    P(f"M{cx-s},{cy-s} L{cx+s},{cy+s} M{cx+s},{cy-s} L{cx-s},{cy+s}", stroke="#e02424", sw=sw)
def check(cx, cy, s=4.5, box=False):
    if box:
        R(cx - s, cy - s, 2 * s, 2 * s, fill="#2e9d46", stroke="#2e9d46", rx=1.2)
        P(f"M{cx-s*0.55},{cy} L{cx-s*0.1},{cy+s*0.5} L{cx+s*0.6},{cy-s*0.5}", stroke="#fff", sw=1.2)
    else:
        P(f"M{cx-s*0.6},{cy} L{cx-s*0.1},{cy+s*0.55} L{cx+s*0.7},{cy-s*0.6}", stroke="#2e9d46", sw=1.6)
def chip(x, y, s, size=8, it=True, fill="#fbd9e0", stroke="#f0a3b4", pad=3.0, h=None):
    w = tw(s, size, it) + 2 * pad; h = h or size + 4.5
    R(x, y, w, h, fill=fill, stroke=stroke, sw=0.6, rx=2)
    T(x + w / 2, y + h / 2 + size * 0.33, s, size, "middle", it=it)
    return x + w
def doc(x, y, w, h, lines=(0.35, 0.5, 0.65, 0.8)):
    f = 7
    P(f"M{x},{y} h{w-f} l{f},{f} v{h-f} h{-w} z", stroke="#444", sw=0.7, fill="#fff")
    P(f"M{x+w-f},{y} v{f} h{f}", stroke="#444", sw=0.6, fill="#ddd")
    for t in lines:
        R(x + 5, y + h * t, w - 10, 2.6, fill="#bfc4ca", stroke="none", rx=0)
def cyl(cx, y, w, h, label):
    e = 3.5
    P(f"M{cx-w/2},{y+e} v{h-2*e} a{w/2},{e} 0 0 0 {w},0 v{-(h-2*e)}", stroke="#444", sw=0.7, fill="#fff")
    out.append(f'<ellipse cx="{cx}" cy="{y+e}" rx="{w/2}" ry="{e}" fill="#f4f4f4" stroke="#444" stroke-width="0.7"/>')
    T(cx, y + h * 0.68, label, 8, "middle", fit=(cx - w / 2 + 1, cx + w / 2 - 1))
def harrow(x, y, w=9, h=16):  # hollow block arrow between panels
    t = h * 0.28
    P(f"M{x},{y-t} h{w*0.45} v{-h/2+t} l{w*0.55},{h/2} l{-w*0.55},{h/2} v{-h/2+t} h{-w*0.45} z", stroke="#333", sw=0.8, fill="#fff")

# ---------------- background frames ----------------
R(352, 4, 156, 34, fill="#c9ccd0", stroke="#8d969f", sw=0.8, rx=7)
R(341, 16, 166, 26, fill="#dadde1", stroke="#8d969f", sw=0.8, rx=7)
T(490, 15.5, "Worker 8", 8, "end")
T(488, 28.5, "Worker 2", 8, "end")
for (bx, by) in ((494.5, 15.5), (492.5, 28.5)):
    for i in range(3):
        out.append(f'<circle cx="{bx+2.6*i:.1f}" cy="{by-2.6*i:.1f}" r="0.75" fill="#222"/>')
R(3, 32, 506, 210, fill="#eef1f4", stroke="#8d969f", sw=0.9, rx=8)
x0, x1 = T(11, 50, "Worker-", 9, bd=True)
T(x1, 50, "i", 9, it=True, bd=True)
PAN = {"a": (9, 126), "b": (136, 253), "c": (263, 380), "d": (390, 506)}
PY0, PY1 = 57, 236
COL = {"a": "#dde8f7", "b": "#e2e7ee", "c": "#f4f0d6", "d": "#dde8f7"}
for k, (a, b) in PAN.items():
    R(a, PY0, b - a, PY1 - PY0, fill=COL[k], stroke="none", rx=7)
TITLES = {"a": "(a) Request Interpretation", "b": "(b) Constraint Stabilization",
          "c": "(c) Symbolic Planning", "d": "(d) Verified Refinement"}
for k, (a, b) in PAN.items():
    T(a + 4, PY1 - 6, TITLES[k], 8, fit=(a + 2, b - 2))
for xg in (126.5, 253.5, 380.5):
    harrow(xg, 128)

# ---------------- Travel DB ----------------
R(196, 3, 132, 50, fill="#f3f5f7", stroke="#8d969f", sw=0.9, rx=9)
for cx, lab in ((222, "POI"), (262, "Hotel"), (302, "Transit")):
    cyl(cx, 7, 34, 25, lab)
T(262, 47, "Travel DB", 8, "middle")

# ---------------- (a) Request Interpretation ----------------
T(13, 70, "reference fields", 8, fit=(10, 66))
for i in range(3):
    R(13 + 16 * i, 74, 13, 11, fill="#fff", stroke="#c9ccd0", sw=0.6, rx=1.5)
    xmark(19.5 + 16 * i, 79.5, 2.6, 1.0)
doc(13, 103, 42, 62)
T(32, 115, "Request", 8, "middle", fit=(14, 50))
# LLM cube
lx, ly, ls = 66, 123, 27
d = 7
P(f"M{lx},{ly} l{d},{-d} h{ls} l{-d},{d} z", stroke="#555", sw=0.6, fill="#f3c9cf")
P(f"M{lx+ls},{ly} l{d},{-d} v{ls} l{-d},{d} z", stroke="#555", sw=0.6, fill="#d9a3ab")
R(lx, ly, ls, ls, fill="#f8d7dc", stroke="#555", sw=0.6, rx=0)
T(lx + ls / 2, ly + ls / 2 + 3.2, "LLM", 8, "middle", fit=(lx, lx + ls))
# requirements and DSL stacks
cells(108, 79, 9, 30, 4)
T(122, 71, "requirements", 8, "end", fit=(70, 123))
cells(108, 136, 9, 30, 4)
T(112.5, 131, "DSL", 8, "middle")
P(f"M{55},{136} H{65}", arrow=True)                      # request -> LLM
P(f"M{84},{ly-d} V{92} H{107}", arrow=True)               # LLM -> requirements
P(f"M{112},{109.5} V{112.5} H{94} V{ly-d-0.4}", arrow=True)  # requirements -> LLM
out.append(f'<circle cx="112" cy="110.5" r="1.3" fill="#222"/>')
P(f"M{lx+ls+d/2},{146} H{107}", arrow=True)              # LLM -> DSL

# ---------------- (b) Constraint Stabilization ----------------
R(166, 82, 56, 16, fill="#e8f1fb", stroke="#555", sw=0.7, rx=2)
T(194, 93.3, "Checks", 8, "middle", fit=(167, 221))
R(166, 108, 56, 16, fill="#e8f1fb", stroke="#555", sw=0.7, rx=2)
T(194, 119.3, "Disjunction", 8, "middle", fit=(167, 221))
R(158, 135, 72, 19, fill="#fff", stroke="#f08a24", sw=1.6, rx=3)
T(194, 147.6, "Clause Verifier", 8, "middle", fit=(160, 228))
P("M194,98 V107", arrow=True); P("M194,124 V134", arrow=True)
cells(239, 92, 8, 64, 8, hl=(3, 4))
T(243, 86, "C", 8.5, "middle", it=True)
P("M230,144.5 H238", arrow=True)
# reflect: Checks -> LLM (dashed, gray)
P(f"M166,90 C152,90 152,61.5 138,61.5 H75 V{ly-d+1.2}", stroke="#888", sw=0.8, dash="2.2,1.6", arrow=True, color_arrow="ahg")
# "lect" sits on a baseline 0.01 pt lower: cairo (rsvg-convert) pulls a glyph that follows an
# overhanging italic glyph (f, X, /) left by the overhang, and a new baseline makes it place the glyph absolutely.
T(170, 77.5, "ref", 8, it=True, fit=(167, 212))
T(170 + tw("ref", 8, True), 77.51, "lect", 8, it=True, fit=(167, 212))
# DB -> Checks
P("M214,53 V81", stroke="#888", sw=0.8, dash="2.2,1.6", arrow=True, color_arrow="ahg")
# request text (orange dashed): Request -> Clause Verifier
P("M30,165 V196 H186 V155", stroke="#f08a24", sw=1.0, dash="3,1.8", arrow=True, color_arrow="aho")
chip(58, 190, "request text", 8)
# zoom connector: Clause Verifier -> panel (e)
P("M166,154 V170 H131 V255", stroke="#999", sw=0.7, dash="2.2,1.6")

# ---------------- (c) Symbolic Planning ----------------
R(268, 70, 107, 108, fill="none", stroke="#666", sw=0.8, rx=4, dash="3,2")
cx2 = chip(312, 63, "UrbanTrip base", 8, it=False, fill="#f2f2f2", stroke="#bbb")
assert cx2 <= 378, cx2
P("M300,53 V69", stroke="#888", sw=0.8, dash="2.2,1.6", arrow=True, color_arrow="ahg")
T(273, 98, "{", 16)
xs = 284
for i, (pair) in enumerate(((0, 1), (2,), (0, 1), (2,))):
    pass
cube(283, 86, 7, *CUBES[0]); cube(283, 94, 7, *CUBES[1]); cube(294, 90, 7, *CUBES[2])
cube(311, 86, 7, *CUBES[0]); cube(311, 94, 7, *CUBES[1]); cube(322, 90, 7, *CUBES[2])
T(345, 97, "…", 10, "middle")
T(364, 98, "}", 16)
T(321.5, 112, "bundles", 8, "middle", fit=(270, 373))
P("M321.5,114 V121", arrow=True)
P("M276,142 C272,126 296,118 316,121 C340,124 352,117 364,128 C374,138 368,160 344,161 "
  "C326,162 318,157 300,160 C282,163 279,154 276,142 Z", stroke="#2a3f9e", sw=1.1, fill="#e3e9f8")
for (ccx, ccy) in ((290, 133), (310, 129), (343, 131), (298, 143.5), (357, 146)):
    out.append(f'<circle cx="{ccx}" cy="{ccy}" r="3.4" fill="#fff" stroke="#2a3f9e" stroke-width="0.8"/>')
out.append('<ellipse cx="316" cy="140" rx="17" ry="7.5" fill="none" stroke="#2a3f9e" stroke-width="0.7" stroke-dasharray="2,1.4"/>')
xmark(322, 140, 2.8, 1.0); xmark(346, 147, 2.8, 1.0)
T(321.5, 157, "Memoized DFS", 8, "middle", fit=(282, 362))
P("M311,162 V183", arrow=True)
heat(283, 185, 8, 3, 6.2)
T(308, 213, "Itinerary", 8, "middle")
R(346, 183, 24, 21, fill="#fbd9e0", stroke="#f0a3b4", sw=0.6, rx=2)
T(352.5, 197.5, "h", 9.5, it=True)
T(358.3, 200.5, "i", 8, it=True)
P("M358,183 V163", arrow=True)

# ---------------- (d) Verified Refinement ----------------
T(397, 68, "C", 8.5, "middle", it=True)
cells(393, 72, 8, 72, 8, hl=(2, 3))
STAGES = ["dedupmeal", "deoverlap", "fixspace", "mustpoi"]
for i, s in enumerate(STAGES):
    y = 72 + 19 * i
    P(f"M401.5,{y+6.5} H406", stroke="#888", sw=0.6, dash="1.5,1")
    R(406, y, 23, 13, fill="#fbd9e0", stroke="#f0a3b4", sw=0.6, rx=2)
    T(417.5, y + 9.4, "gate", 8, "middle", it=True, fit=(406, 429))
    R(433, y, 70, 13, fill="#fff", stroke="#555", sw=0.7, rx=2)
    T(468, y + 9.4, s, 8, "middle", fit=(434, 502))
    if i < 3:
        P(f"M468,{y+13} V{y+18.5}", arrow=True, sw=0.7)
P("M468,142 V148 H420 V151", arrow=True, sw=0.7)
for (bx, by, lab) in ((404, 152, "DDR"), (400, 163, "DAV"), (396, 174, "ATT")):
    R(bx, by, 40, 13, fill="#fff", stroke="#555", sw=0.7, rx=2)
    T(bx + 20, by + 9.4, lab, 8, "middle", fit=(bx + 1, bx + 39))
R(448, 166, 23, 13, fill="#fbd9e0", stroke="#f0a3b4", sw=0.6, rx=2)
T(459.5, 175.4, "gate", 8, "middle", it=True)
P("M444,172.5 H447", sw=0.7)
T(449, 162, "×12", 8)
P("M471,172.5 H478", arrow=True, sw=0.7)
heat(480, 154, 4, 4, 6.2, seed=3)
check(501, 154, 4.2, box=True)
T(505, 189, "Final plan", 8, "end", fit=(468, 506))

# ---------------- (e) Source-anchored polarity repair ----------------
out.append('<g transform="translate(0,4)">')
R(4, 251, 210, 78, fill="#fff", stroke="#999", sw=0.8, rx=6, dash="3,2")
doc(10, 258, 58, 50, lines=(0.18, 0.32, 0.78, 0.9))
chip(11.5, 277, "do not visit X", 8)
P("M68,286 H76", arrow=True)
R(77, 276, 55, 20, fill="#e8f1fb", stroke="#555", sw=0.7, rx=2)
R(149, 276, 55, 20, fill="#e8f1fb", stroke="#555", sw=0.7, rx=2)
def formula(cx, y, rel):
    """{X} cap S rel emptyset: braces and X, S are Times text; cap, rel and emptyset are
    drawn as paths so no fallback or Type 3 font enters the PDF."""
    size = 8
    gap = 2.2; sym = 5.2
    w_open = tw("{", size); w_x = tw("X", size, True); w_close = tw("}", size); w_s = tw("S", size, True)
    total = w_open + w_x + w_close + gap + sym + gap + w_s + gap + sym + gap + sym
    x = cx - total / 2; start = x
    T(x, y, "{", size); x += w_open
    T(x, y, "X", size, it=True); x += w_x
    T(x, y + 0.01, "}", size); x += w_close + gap  # own baseline after the italic X (see "reflect")
    P(f"M{x:.2f},{y:.2f} V{y-3.2:.2f} A{sym/2:.2f},{sym/2:.2f} 0 0 1 {x+sym:.2f},{y-3.2:.2f} V{y:.2f}", stroke="#111", sw=0.75)
    x += sym + gap
    T(x, y, "S", size, it=True); x += w_s + gap
    P(f"M{x:.2f},{y-1.9:.2f} H{x+sym:.2f} M{x:.2f},{y-4.0:.2f} H{x+sym:.2f}", stroke="#111", sw=0.7)
    if rel == "\u2260":
        P(f"M{x+1.2:.2f},{y+0.6:.2f} L{x+4.0:.2f},{y-6.4:.2f}", stroke="#111", sw=0.7)
    x += sym + gap
    out.append(f'<circle cx="{x+sym/2:.2f}" cy="{y-2.95:.2f}" r="{sym/2-0.1:.2f}" fill="none" stroke="#111" stroke-width="0.7"/>')
    P(f"M{x+0.1:.2f},{y+0.3:.2f} L{x+sym-0.1:.2f},{y-6.2:.2f}", stroke="#111", sw=0.7)
    x += sym
    return start, x
fa = formula(104.5, 289, "≠"); assert 78 < fa[0] and fa[1] < 131, fa
fb = formula(176.5, 289, "="); assert 150 < fb[0] and fb[1] < 203, fb
P("M132,286 H148", arrow=True)
xmark(140, 280.5, 2.8, 1.1)
check(209, 286, 4.2)
T(10, 322, "(e) Source-anchored polarity repair", 8, fit=(6, 212))

# ---------------- Execution Layer ----------------
R(222, 251, 287, 78, fill="#fbf6e1", stroke="#999", sw=0.8, rx=6, dash="3,2")
T(229, 265, "Execution Layer", 9, bd=True)
R(229, 271, 74, 15, fill="#3b4450", stroke="#3b4450", sw=0.7, rx=3)
T(266, 281.5, "Supervisor", 8, "middle", fill="#fff", fit=(230, 302))
P("M266,286 V292", sw=0.6)
xs = [230 + 9.5 * i for i in range(8)]
P(f"M{xs[0]+3.5},292 H{xs[-1]+3.5}", sw=0.6)
for x in xs:
    P(f"M{x+3.5},292 V{301.5}", sw=0.6, arrow=True)
    cube(x, 304, 7, *CUBES[1])
# resume marker (bookmark)
P("M315,270 h12 v20 l-6,-5 l-6,5 z", stroke="#333", sw=1.1, fill="#fff")
T(321, 302, "resume", 8, "middle", fit=(308, 336))
T(321, 311, "markers", 8, "middle", fit=(308, 336))
# deadline (clock)
out.append('<circle cx="351" cy="280" r="9" fill="#fff" stroke="#333" stroke-width="1.2"/>')
P("M351,274 V280 L355.5,283", stroke="#333", sw=1.1)
T(351, 302, "deadline", 8, "middle", fit=(337, 368))
r1 = T(323, 302, "", 8, "middle") if False else None
# Fallback plan
R(370, 271, 60, 40, fill="#fff", stroke="#555", sw=0.7, rx=4)
T(400, 282, "Fallback plan", 8, "middle", fit=(371, 429))
cube(378, 293, 9, *CUBES[0]); cube(394, 293, 9, *CUBES[1]); cube(410, 293, 9, *CUBES[2])
# timeout / crash: fallback -> final plan
P("M420,271 V246 H487 V193", stroke="#555", sw=1.0, arrow=True)
x_to = T(425, 264, "timeout /", 8, it=True, fit=(424, 488))[1]
T(x_to + tw(" ", 8, True), 264.01, "crash", 8, it=True, fit=(424, 488))  # own baseline after the italic / (see "reflect")
# self-check
R(452, 268, 54, 15, fill="#fff", stroke="#555", sw=0.7, rx=3)
T(479, 278.8, "Self-check", 8, "middle", fit=(453, 505))
P("M499,193 V267", arrow=True, sw=0.8)
# retry, new seed
P("M455,296 A8,8 0 1 1 461,308", stroke="#f08a24", sw=1.6, arrow=True, color_arrow="aho")
T(474, 299, "retry,", 8)
T(474, 308, "new seed", 8, fit=(474, 507))
P("M462,309 V335 H6 V134 H12", stroke="#f08a24", sw=1.0, arrow=True, color_arrow="aho")

out.append('</g>')
# ---------------- write ----------------
defs = """<defs>
<marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="4.2" markerHeight="4.2" markerUnits="userSpaceOnUse" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="#333"/></marker>
<marker id="ahg" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="4.2" markerHeight="4.2" markerUnits="userSpaceOnUse" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="#888"/></marker>
<marker id="aho" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="4.6" markerHeight="4.6" markerUnits="userSpaceOnUse" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="#f08a24"/></marker>
</defs>"""
svg = (f'<svg xmlns="http://www.w3.org/2000/svg" version="1.1" width="{W}pt" height="{H}pt" viewBox="0 0 {W} {H}" '
       f'font-family="Times New Roman">\n<!-- Generated by gen_architecture.py (2026-11-21 redraw for FIG-11: every label is live text '
       f'at >= 8 pt; 1 user unit = 1 pt at \\textwidth = 512.15 pt). Edit the script, not this file. -->\n'
       + defs + "\n" + "\n".join(out) + "\n</svg>\n")
open(sys.argv[1], "w").write(svg)
sizes = sorted(set(t[1] for t in texts))
print("texts", len(texts), "sizes", sizes, "min", min(sizes))
