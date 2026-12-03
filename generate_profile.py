"""Generates every animated SVG scene used by README.md into ./assets.

Theme: an original ninja village (sakura, torii, pagodas, scrolls, a forest
shrine). Every character and scene is drawn here from scratch; all motion is
CSS inside the SVG, so the files stay small, need no external fonts or images
and load instantly through GitHub's image proxy.

    python generate_profile.py
"""
import math
import os
import random

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
os.makedirs(OUT, exist_ok=True)

# ---- palette ---------------------------------------------------------------
INK = "#221E19"
PAPER = "#E9D9B4"
VERM = "#C8452E"      # torii vermilion
SAKURA = "#F2B3C6"
SAKURA2 = "#E58AA6"
MOSS = "#567D3E"
GOLD = "#E3A33B"
WOOD = "#7A5232"
NAVY = "#26304A"
NAVY2 = "#1A2135"
SKIN = "#E2B58F"
BONE = "#EDE4CF"
STEEL = "#9AA3AA"
BLUE = "#3F7F9E"

SANS = "'Segoe UI', 'Helvetica Neue', Helvetica, Arial, sans-serif"
HEAVY = "'Arial Black', 'Segoe UI Black', 'Helvetica Neue', Arial, sans-serif"
SERIF = "Georgia, 'Times New Roman', serif"
MONO = "Consolas, 'SF Mono', Menlo, 'DejaVu Sans Mono', monospace"
HAND = "'Segoe Print', 'Bradley Hand', 'Chalkboard SE', 'Comic Sans MS', cursive"

REDUCED = "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"
BASE_CSS = (".flut{transform-box:fill-box;transform-origin:0 50%;animation:flut .45s ease-in-out infinite alternate}"
            "@keyframes flut{to{transform:skewY(9deg) scaleX(.92)}}"
            ".pt{animation-name:fall;animation-timing-function:linear;animation-iteration-count:infinite}"
            ".sway{transform-box:fill-box;transform-origin:50% 100%;animation:sway 5s ease-in-out infinite alternate}"
            "@keyframes sway{to{transform:rotate(1.6deg)}}"
            ".blink{animation:blink 1.4s steps(2) infinite}@keyframes blink{50%{opacity:.25}}"
            ".lglow{animation:lg 2.4s ease-in-out infinite alternate}@keyframes lg{to{opacity:.55}}")


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def save(name, svg_text):
    with open(os.path.join(OUT, name), "w", encoding="utf-8", newline="\n") as f:
        f.write(" ".join(l.strip() for l in svg_text.strip().splitlines()))


def svg(W, H, body, css="", title=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
            f'role="img" aria-label="{esc(title)}"><title>{esc(title)}</title>'
            f'<style>{BASE_CSS}{css}{REDUCED}</style>{body}</svg>')


def pts(*ps):
    return " ".join(f"{x:.1f},{y:.1f}" for x, y in ps)


def frame(W, H):
    return f'<rect x=".75" y=".75" width="{W - 1.5}" height="{H - 1.5}" rx="15.5" fill="none" stroke="#2E353B" stroke-width="1.5"/>'


# ---- timeline helpers ------------------------------------------------------
def kf(name, frames):
    return f"@keyframes {name}{{{''.join(f'{t * 100:.3f}%{{{d}}}' for t, d in frames)}}}"


def window(name, a, b, f=.012):
    fr = []
    if a <= 0:
        fr.append((0, "opacity:1"))
    else:
        fr += [(0, "opacity:0"), (max(0, a - f), "opacity:0"), (a, "opacity:1")]
    if b >= 1:
        fr.append((1, "opacity:1"))
    else:
        fr += [(b, "opacity:1"), (min(1, b + f), "opacity:0"), (1, "opacity:0")]
    return kf(name, fr)


def kenburns(name, a, b, cx, cy, s0=1.0, s1=1.08, dx=0, dy=0):
    t0 = f"transform:translate({cx}px,{cy}px) scale({s0}) translate({-cx}px,{-cy}px)"
    t1 = f"transform:translate({cx + dx}px,{cy + dy}px) scale({s1}) translate({-cx}px,{-cy}px)"
    return kf(name, [(0, t0), (a, t0), (b, t1), (1, t1)])


# ---- the ninja (original character: masked, navy gi, red scarf) ------------
POSES = {
    "stand": dict(hip=(0, -52), neck=(0, -102), head=(0, -124), shL=(-17, -97), shR=(17, -97), elL=(-25, -75), elR=(25, -75),
                  hL=(-23, -55), hR=(23, -55), kL=(-9, -27), kR=(9, -27), fL=(-11, -4), fR=(11, -4), face=0),
    "crouch": dict(hip=(-4, -36), neck=(14, -80), head=(26, -98), shL=(8, -76), shR=(20, -78), elL=(2, -44), elR=(40, -72),
                   hL=(-6, -7), hR=(60, -88), kL=(-34, -14), kR=(26, -42), fL=(-60, -6), fR=(30, -5), face=1),
    "dive": dict(hip=(14, 0), neck=(-38, 0), head=(-60, -4), shL=(-34, -5), shR=(-34, 5), elL=(-12, -17), elR=(-12, 17),
                 hL=(10, -24), hR=(10, 25), kL=(40, -7), kR=(42, 11), fL=(66, -15), fR=(68, 17), face=-1),
    "leap": dict(hip=(0, -40), neck=(14, -86), head=(24, -106), shL=(20, -82), shR=(8, -84), elL=(44, -70), elR=(-18, -96),
                 hL=(60, -58), hR=(-38, -104), kL=(30, -30), kR=(-26, -52), fL=(38, -4), fR=(-48, -34), face=1),
}


def ninja(pose, scarf_dir=None):
    p = POSES[pose]
    f = p["face"]
    sd = scarf_dir if scarf_dir is not None else (-f if f else 1)

    def limb(a, b, w, c=NAVY, cap="round"):
        return f'<path d="M{a[0]} {a[1]} L{b[0]} {b[1]}" stroke="{c}" stroke-width="{w}" stroke-linecap="{cap}"/>'

    hx, hy = p["head"]
    nx, ny = p["neck"]
    hp = p["hip"]
    b0 = (hp[0] + (nx - hp[0]) * .12, hp[1] + (ny - hp[1]) * .12)
    b1 = (hp[0] + (nx - hp[0]) * .24, hp[1] + (ny - hp[1]) * .24)
    return f'''<g>
<path class="flut" d="M{nx} {ny - 3} q{sd * 22} 4 {sd * 48} -6 q{sd * -12} 12 {sd * -44} 14 Z" fill="{VERM}"/>
<path class="flut" d="M{hx - sd * -12} {hy - 10} q{sd * 18} -2 {sd * 36} 8 l{sd * -4} 5 q{sd * -16} -6 {sd * -32} -5 Z" fill="#8E2F20"/>
{limb(hp, p["kL"], 13, NAVY2)}{limb(p["kL"], p["fL"], 12, NAVY2)}
{limb(p["shL"], p["elL"], 10, NAVY2)}{limb(p["elL"], p["hL"], 9, NAVY2)}
<circle cx="{p["hL"][0]}" cy="{p["hL"][1]}" r="5" fill="{SKIN}"/>
<circle cx="{p["fL"][0]}" cy="{p["fL"][1]}" r="6.5" fill="#14171D"/>
{limb(hp, (nx, ny), 30)}{limb(b0, b1, 30.5, VERM, "butt")}
{limb(hp, p["kR"], 13)}{limb(p["kR"], p["fR"], 12)}
<circle cx="{p["fR"][0]}" cy="{p["fR"][1]}" r="6.5" fill="#14171D"/>
{limb(p["shR"], p["elR"], 10)}{limb(p["elR"], p["hR"], 9)}
<circle cx="{p["hR"][0]}" cy="{p["hR"][1]}" r="5" fill="{SKIN}"/>
<circle cx="{hx}" cy="{hy}" r="17" fill="{NAVY}"/>
<rect x="{hx + f * 5 - 11}" y="{hy - 5}" width="22" height="9" rx="4" fill="{SKIN}"/>
<circle cx="{hx + f * 5 - 5}" cy="{hy - .5}" r="2" fill="{INK}"/><circle cx="{hx + f * 5 + 5}" cy="{hy - .5}" r="2" fill="{INK}"/>
<rect x="{hx - 17}" y="{hy - 14}" width="34" height="6" rx="2" fill="{STEEL}"/>
<rect x="{hx + f * 4 - 7}" y="{hy - 15.5}" width="14" height="9" rx="1.5" fill="#CDD3D7"/>
<text x="{hx + f * 4}" y="{hy - 8.6}" text-anchor="middle" font-family="{MONO}" font-size="6" font-weight="700" fill="{INK}">&lt;/&gt;</text>
</g>'''


# ---- scenery ---------------------------------------------------------------
def petals(n, W, H, seed=1, colors=(SAKURA, SAKURA2, "#F7D3DE")):
    rnd = random.Random(seed)
    out = []
    for _ in range(n):
        x = rnd.uniform(0, W + 160)
        dur = rnd.uniform(7, 13)
        s = rnd.uniform(.7, 1.4)
        out.append(f'<g transform="translate({x:.0f} 0) scale({s:.2f})"><path class="pt" style="animation-duration:{dur:.1f}s;animation-delay:-{rnd.uniform(0, dur):.1f}s" '
                   f'd="M0 0 q5 -6 11 -1 q-4 7 -11 1Z" fill="{rnd.choice(colors)}"/></g>')
    css = f"@keyframes fall{{from{{transform:translate(0,-30px) rotate(0)}}to{{transform:translate(-170px,{H + 60}px) rotate(640deg)}}}}"
    return "".join(out), css


def cloud(x, y, s=1.0, c="#FFFFFF", o=.95):
    return (f'<g transform="translate({x:.0f} {y:.0f}) scale({s:.2f})" opacity="{o:.2f}"><ellipse cx="0" cy="0" rx="60" ry="20" fill="{c}"/>'
            f'<ellipse cx="-30" cy="-10" rx="30" ry="22" fill="{c}"/><ellipse cx="18" cy="-18" rx="34" ry="26" fill="{c}"/>'
            f'<ellipse cx="50" cy="-4" rx="26" ry="16" fill="{c}"/></g>')


def sakura(cx, cy, r, seed, trunk_x=None, ground=None):
    rnd = random.Random(seed)
    tx = trunk_x if trunk_x is not None else cx
    out = []
    if ground is not None:
        out.append(f'<path d="M{tx - 14} {ground} Q{tx - 6} {cy + r * .5:.0f} {cx - 10} {cy + 10} L{cx + 8} {cy + 14} Q{tx + 14} {cy + r * .55:.0f} {tx + 16} {ground} Z" fill="#4A2F22"/>'
                   f'<path d="M{cx} {cy + 30} Q{cx - r * .4:.0f} {cy} {cx - r * .7:.0f} {cy - 10}" stroke="#4A2F22" stroke-width="9" fill="none"/>'
                   f'<path d="M{cx} {cy + 26} Q{cx + r * .3:.0f} {cy - 10} {cx + r * .6:.0f} {cy - 30}" stroke="#4A2F22" stroke-width="8" fill="none"/>')
    blobs = []
    for _ in range(int(r * .55)):
        a = rnd.uniform(0, 2 * math.pi)
        d = r * math.sqrt(rnd.random())
        x, y = cx + d * math.cos(a), cy + d * math.sin(a) * .7
        rr = rnd.uniform(r * .12, r * .24)
        col = rnd.choice(["#F5C4D2", SAKURA, "#EFA2B9", "#F8D9E2", SAKURA2])
        blobs.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{rr:.0f}" fill="{col}"/>')
    out.append(f'<g class="sway">{"".join(blobs)}</g>')
    return "".join(out)


def house(x, base, w, h, roof="#3E4A5C", wall="#EDE6D6", seed=0, lit=False):
    rnd = random.Random(seed)
    rh = h * .38
    out = [f'<rect x="{x:.0f}" y="{base - h:.0f}" width="{w:.0f}" height="{h:.0f}" fill="{wall}"/>',
           f'<path d="M{x:.0f} {base - h:.0f} V{base:.0f} M{x + w:.0f} {base - h:.0f} V{base:.0f} M{x:.0f} {base - h * .55:.0f} H{x + w:.0f}" stroke="#4A3626" stroke-width="3"/>']
    n = max(1, int(w // 34))
    for i in range(n):
        wx = x + 8 + i * (w - 16) / n
        ww = (w - 16) / n - 8
        col = "#F6C66E" if lit and rnd.random() < .7 else "#C9C0AC"
        out.append(f'<rect x="{wx:.0f}" y="{base - h * .45:.0f}" width="{ww:.0f}" height="{h * .25:.0f}" fill="{col}"/>'
                   f'<path d="M{wx + ww / 2:.0f} {base - h * .45:.0f} v{h * .25:.0f}" stroke="#4A3626" stroke-width="1.5"/>')
    out.append(f'<path d="M{x - 14:.0f} {base - h + 2:.0f} Q{x + w * .15:.0f} {base - h - rh * .2:.0f} {x + w * .22:.0f} {base - h - rh:.0f} H{x + w * .78:.0f} '
               f'Q{x + w * .85:.0f} {base - h - rh * .2:.0f} {x + w + 14:.0f} {base - h + 2:.0f} Z" fill="{roof}"/>'
               f'<path d="M{x + w * .22:.0f} {base - h - rh:.0f} H{x + w * .78:.0f}" stroke="#1E242D" stroke-width="4"/>')
    return "".join(out)


def pagoda(cx, base, s=1.0, tiers=4, roof="#3B3F4C", body="#B3402B"):
    out = []
    y = base
    w = 120 * s
    for _ in range(tiers):
        bh = 34 * s
        bw = w * .62
        out.append(f'<rect x="{cx - bw / 2:.1f}" y="{y - bh:.1f}" width="{bw:.1f}" height="{bh:.1f}" fill="{body}"/>'
                   f'<rect x="{cx - bw / 2 + 4 * s:.1f}" y="{y - bh + 6 * s:.1f}" width="{bw - 8 * s:.1f}" height="{bh * .45:.1f}" fill="#E8D9B8" opacity=".85"/>')
        y -= bh
        rw = w * .72
        out.append(f'<path d="M{cx - rw:.1f} {y + 4 * s:.1f} Q{cx - rw * .55:.1f} {y - 2 * s:.1f} {cx - rw * .35:.1f} {y - 16 * s:.1f} H{cx + rw * .35:.1f} '
                   f'Q{cx + rw * .55:.1f} {y - 2 * s:.1f} {cx + rw:.1f} {y + 4 * s:.1f} Z" fill="{roof}"/>')
        y -= 16 * s
        w *= .8
    out.append(f'<rect x="{cx - 2.5 * s:.1f}" y="{y - 44 * s:.1f}" width="{5 * s:.1f}" height="{44 * s:.1f}" fill="#C9A24A"/>'
               + "".join(f'<ellipse cx="{cx}" cy="{y - k * 9 * s:.1f}" rx="{7 * s:.1f}" ry="{2.2 * s:.1f}" fill="#C9A24A"/>' for k in range(1, 5)))
    return "".join(out)


def torii(cx, base, w, h, c=VERM):
    pl, pr = cx - w * .36, cx + w * .36
    pw = w * .06
    return (f'<rect x="{pl - pw / 2:.1f}" y="{base - h:.1f}" width="{pw:.1f}" height="{h:.1f}" fill="{c}"/>'
            f'<rect x="{pr - pw / 2:.1f}" y="{base - h:.1f}" width="{pw:.1f}" height="{h:.1f}" fill="{c}"/>'
            f'<rect x="{pl - pw * .8:.1f}" y="{base - pw * .9:.1f}" width="{pw * 1.6:.1f}" height="{pw * .9:.1f}" fill="#1E1A17"/>'
            f'<rect x="{pr - pw * .8:.1f}" y="{base - pw * .9:.1f}" width="{pw * 1.6:.1f}" height="{pw * .9:.1f}" fill="#1E1A17"/>'
            f'<rect x="{cx - w * .45:.1f}" y="{base - h * .78:.1f}" width="{w * .9:.1f}" height="{h * .06:.1f}" fill="{c}"/>'
            f'<path d="M{cx - w * .56:.1f} {base - h * .97:.1f} Q{cx:.1f} {base - h * .9:.1f} {cx + w * .56:.1f} {base - h * .97:.1f} '
            f'L{cx + w * .52:.1f} {base - h * .9:.1f} Q{cx:.1f} {base - h * .84:.1f} {cx - w * .52:.1f} {base - h * .9:.1f} Z" fill="{c}"/>'
            f'<path d="M{cx - w * .58:.1f} {base - h * 1.01:.1f} Q{cx:.1f} {base - h * .93:.1f} {cx + w * .58:.1f} {base - h * 1.01:.1f} '
            f'L{cx + w * .56:.1f} {base - h * .97:.1f} Q{cx:.1f} {base - h * .9:.1f} {cx - w * .56:.1f} {base - h * .97:.1f} Z" fill="#1E1A17"/>')


def lantern(cx, cy, s=1.0, glow=False):
    g = f'<circle cx="{cx}" cy="{cy}" r="{22 * s:.1f}" fill="#FFB75A" opacity=".25" class="lglow"/>' if glow else ""
    return (f'{g}<rect x="{cx - 6 * s:.1f}" y="{cy - 15 * s:.1f}" width="{12 * s:.1f}" height="{4 * s:.1f}" fill="#2A2420"/>'
            f'<ellipse cx="{cx}" cy="{cy}" rx="{11 * s:.1f}" ry="{13 * s:.1f}" fill="#E8833A"/>'
            f'<path d="M{cx - 11 * s:.1f} {cy} H{cx + 11 * s:.1f} M{cx - 10 * s:.1f} {cy - 6 * s:.1f} H{cx + 10 * s:.1f} M{cx - 10 * s:.1f} {cy + 6 * s:.1f} H{cx + 10 * s:.1f}" stroke="#B35A22" stroke-width="1"/>'
            f'<rect x="{cx - 6 * s:.1f}" y="{cy + 11 * s:.1f}" width="{12 * s:.1f}" height="{4 * s:.1f}" fill="#2A2420"/>')


def lantern_string(x0, y0, x1, y1, sag, n, s=.8, glow=False):
    cy = max(y0, y1) + sag
    out = [f'<path d="M{x0} {y0} Q{(x0 + x1) / 2} {cy} {x1} {y1}" stroke="#2A2420" stroke-width="1.5" fill="none"/>']
    for i in range(1, n + 1):
        t = i / (n + 1)
        x = (1 - t) ** 2 * x0 + 2 * (1 - t) * t * (x0 + x1) / 2 + t * t * x1
        y = (1 - t) ** 2 * y0 + 2 * (1 - t) * t * cy + t * t * y1
        out.append(f'<path d="M{x:.0f} {y:.0f} v8" stroke="#2A2420"/>{lantern(round(x), round(y + 22 * s), s, glow)}')
    return "".join(out)


def stone_lantern(cx, base, s=1.0, moss=False):
    m = (f'<ellipse cx="{cx}" cy="{base - 66 * s:.1f}" rx="{30 * s:.1f}" ry="{6 * s:.1f}" fill="{MOSS}"/>'
         f'<ellipse cx="{cx - 6 * s:.1f}" cy="{base - 3 * s:.1f}" rx="{26 * s:.1f}" ry="{6 * s:.1f}" fill="{MOSS}"/>') if moss else ""
    return (f'<rect x="{cx - 20 * s:.1f}" y="{base - 10 * s:.1f}" width="{40 * s:.1f}" height="{10 * s:.1f}" fill="#8C877C"/>'
            f'<rect x="{cx - 7 * s:.1f}" y="{base - 40 * s:.1f}" width="{14 * s:.1f}" height="{30 * s:.1f}" fill="#9C978A"/>'
            f'<rect x="{cx - 16 * s:.1f}" y="{base - 62 * s:.1f}" width="{32 * s:.1f}" height="{22 * s:.1f}" fill="#A9A396"/>'
            f'<rect class="lglow" x="{cx - 7 * s:.1f}" y="{base - 57 * s:.1f}" width="{14 * s:.1f}" height="{12 * s:.1f}" fill="#F3C772"/>'
            f'<path d="M{cx - 30 * s:.1f} {base - 60 * s:.1f} L{cx:.1f} {base - 80 * s:.1f} L{cx + 30 * s:.1f} {base - 60 * s:.1f} Z" fill="#8C877C"/>'
            f'<circle cx="{cx}" cy="{base - 84 * s:.1f}" r="{5 * s:.1f}" fill="#8C877C"/>{m}')


def mountains(y, W, cols=("#9DB4BE", "#7F9AA6"), seed=3, amp=70):
    rnd = random.Random(seed)
    out = []
    for k, c in enumerate(cols):
        p = [(0, y + 40)]
        x = 0
        while x < W:
            x += rnd.uniform(60, 140)
            p.append((x, y - rnd.uniform(10, amp) + k * 22))
        p += [(W, y + 80), (0, y + 80)]
        out.append(f'<polygon points="{pts(*p)}" fill="{c}"/>')
    return "".join(out)


def caption(x, y, text, size=46, fill="#FFE14D", stroke=INK, sw=9):
    return (f'<text x="{x}" y="{y}" text-anchor="middle" font-family="{HEAVY}" font-size="{size}" font-weight="900" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round" paint-order="stroke">{esc(text)}</text>')


def wood_plank(x, y, w, h, c=WOOD, seed=0):
    rnd = random.Random(seed)
    grain = "".join(f'<path d="M{x + 6} {y + rnd.uniform(4, h - 4):.0f} q{w * .3:.0f} {rnd.uniform(-3, 3):.0f} {w - 12} {rnd.uniform(-2, 2):.0f}" stroke="#000" stroke-opacity=".14" fill="none"/>' for _ in range(int(h // 7)))
    return (f'<rect x="{x + 5}" y="{y + 6}" width="{w}" height="{h}" rx="5" fill="#000" opacity=".35"/>'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="5" fill="{c}"/>{grain}'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="5" fill="none" stroke="#2E1D10" stroke-width="2"/>'
            f'<circle cx="{x + 12}" cy="{y + 12}" r="3" fill="#2E1D10"/><circle cx="{x + w - 12}" cy="{y + 12}" r="3" fill="#2E1D10"/>')


def hanko(cx, cy, r, text, rot=-8, size=None):
    size = size or r * .75
    return (f'<g transform="rotate({rot} {cx} {cy})" opacity=".92"><rect x="{cx - r}" y="{cy - r}" width="{2 * r}" height="{2 * r}" rx="4" fill="{VERM}"/>'
            f'<rect x="{cx - r + 4}" y="{cy - r + 4}" width="{2 * r - 8}" height="{2 * r - 8}" rx="2" fill="none" stroke="{PAPER}" stroke-width="1.5"/>'
            f'<text x="{cx}" y="{cy + size * .36:.1f}" text-anchor="middle" font-family="{SERIF}" font-size="{size:.0f}" font-weight="700" fill="{PAPER}">{esc(text)}</text></g>')


def story_bars(n, P, prefix, W=1000):
    css, out = [], []
    gap = 8
    bw = (W - 40 - gap * (n - 1)) / n
    for i in range(n):
        x0 = 20 + i * (bw + gap)
        css.append(kf(f"{prefix}{i}", [(0, "transform:scaleX(0)"), (i / n, "transform:scaleX(0)"), ((i + 1) / n, "transform:scaleX(1)"), (1, "transform:scaleX(1)")])
                   + f".{prefix}{i}{{transform-box:fill-box;transform-origin:left;animation:{prefix}{i} {P}s linear infinite}}")
        out.append(f'<rect x="{x0:.0f}" y="12" width="{bw:.0f}" height="4" rx="2" fill="#fff" opacity=".4"/>'
                   f'<rect class="{prefix}{i}" x="{x0:.0f}" y="12" width="{bw:.0f}" height="4" rx="2" fill="#fff"/>')
    return "".join(out), "".join(css)


# =============================================================================
# INTRO — a five-shot village film with word-by-word captions
# =============================================================================
def intro():
    W, H = 1000, 460
    P = 22.0
    n = 5
    css, shots = [], []
    defs = ('<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8EC3DE"/><stop offset="1" stop-color="#E2F0F4"/></linearGradient>'
            '<linearGradient id="dusk" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2F2D4A"/><stop offset=".6" stop-color="#8E5B63"/><stop offset="1" stop-color="#E39A62"/></linearGradient>'
            '<linearGradient id="sunset" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#7FB2D2"/><stop offset=".55" stop-color="#F2C29A"/><stop offset="1" stop-color="#F4A373"/></linearGradient>'
            '<linearGradient id="stone" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#CFC6B4"/><stop offset="1" stop-color="#A89F8C"/></linearGradient>'
            '<linearGradient id="shade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".45"/></linearGradient>')

    # shot 1: plaza with a sakura tree
    vx, vy = 600, 262
    floor = [f'<polygon points="0,{vy} {W},{vy} {W},{H} 0,{H}" fill="url(#stone)"/>']
    floor += [f'<path d="M{vx} {vy} L{vx + k * 120} {H + 200}" stroke="#9D937F" stroke-width="1.2" opacity=".6"/>' for k in range(-14, 15)]
    floor += [f'<path d="M0 {yy} H{W}" stroke="#9D937F" stroke-width="1.2" opacity=".6"/>' for yy in (272, 288, 312, 346, 394, 456)]
    houses = "".join(house(x, vy, w, h, roof=r, seed=i) for i, (x, w, h, r) in enumerate(
        [(330, 110, 70, "#3E4A5C"), (450, 90, 60, "#A9553A"), (860, 140, 78, "#3E4A5C"), (240, 90, 58, "#A9553A")]))
    s1 = f'''<rect width="{W}" height="{vy}" fill="url(#sky)"/>{cloud(300, 60, 1.1)}{cloud(780, 90, .9)}{cloud(560, 40, .7)}
{mountains(230, W, ("#AFC4CC", "#93AEB9"), 4, 60)}
{pagoda(700, vy, .75)}{pagoda(800, vy, .55, 3, body="#A63E2B")}{houses}
{''.join(floor)}{torii(940, vy + 4, 120, 100)}
{stone_lantern(430, 340, .8)}
<ellipse cx="560" cy="398" rx="30" ry="6" fill="#000" opacity=".2"/>
<g transform="translate(560 396) scale(.85)">{ninja("stand")}</g>
{sakura(190, 150, 175, 11, trunk_x=170, ground=470)}'''

    # shot 2: torii gate with lantern strings
    s2 = f'''<rect width="{W}" height="{H}" fill="url(#sky)"/>{cloud(160, 70)}{cloud(860, 50, 1.2)}
{mountains(250, W, ("#AFC4CC", "#93AEB9"), 9, 70)}
<g opacity=".75">{house(40, 300, 150, 90, seed=3)}{house(800, 300, 170, 100, roof="#A9553A", seed=4)}{pagoda(130, 300, .7)}</g>
<polygon points="0,300 {W},300 {W},{H} 0,{H}" fill="url(#stone)"/>
<polygon points="440,300 560,300 760,{H} 240,{H}" fill="#BFB4A0"/>
{''.join(f'<path d="M{440 - k * 17} {300 + k * 13} H{560 + k * 17}" stroke="#A3977F" opacity=".7"/>' for k in range(1, 13))}
{torii(500, 420, 470, 330)}
{lantern_string(0, 60, 335, 150, 60, 4)}{lantern_string(665, 150, 1000, 60, 60, 4)}
<ellipse cx="500" cy="446" rx="46" ry="9" fill="#000" opacity=".2"/>
<g transform="translate(500 446) scale(1.55)">{ninja("stand")}</g>
{sakura(-10, 40, 120, 21)}{sakura(1010, 30, 120, 22)}'''

    # shot 3: rooftops, ninja leaping across
    tiles = "".join(f'<path d="M{-40 + k * 46} {H} L{240 + k * 33} 200" stroke="#2A3346" stroke-width="3" opacity=".7"/>' for k in range(26))
    s3 = f'''<rect width="{W}" height="{H}" fill="url(#sky)"/>{cloud(220, 80, 1.3)}{cloud(700, 60)}{cloud(930, 120, .8)}
{mountains(270, W, ("#B5C8CF", "#9AB2BC"), 12, 80)}
{pagoda(860, 300, .9)}{house(600, 300, 160, 80, seed=7)}
<polygon points="-40,260 520,160 1040,250 1040,{H} -40,{H}" fill="#3A4458"/>
<clipPath id="rf"><polygon points="-40,282 520,180 1040,270 1040,{H} -40,{H}"/></clipPath>
<g clip-path="url(#rf)">{tiles}</g>
<path d="M-40 260 L520 160 L1040 250" stroke="#151A22" stroke-width="12" fill="none"/>
<path d="M500 166 q10 -26 22 -30 q6 14 -4 30 Z" fill="#151A22"/>
<g class="leap"><g transform="scale(1.15)">{ninja("leap", scarf_dir=-1)}</g></g>'''
    css.append(kf("leap", [(0, "transform:translate(120px,250px)"), (2 / n, "transform:translate(120px,250px)"),
                           (2.5 / n, "transform:translate(480px,170px)"), (3 / n, "transform:translate(900px,180px)"),
                           (1, "transform:translate(900px,180px)")]) + f".leap{{animation:leap {P}s linear infinite}}")

    # shot 4: on top of a pagoda at sunset
    ridge = "M120 470 Q300 400 360 300 L640 300 Q700 400 880 470 Z"
    rtiles = "".join(f'<path d="M{380 + k * 26} 302 Q{380 + k * 26 + (k - 10) * 9} 380 {380 + k * 26 + (k - 10) * 22} 470" stroke="#1F2330" stroke-width="3" fill="none" opacity=".6"/>' for k in range(10 + 1)) +         "".join(f'<path d="M{380 - k * 26} 302 Q{380 - k * 26 - k * 9} 380 {380 - k * 26 - k * 22} 470" stroke="#1F2330" stroke-width="3" fill="none" opacity=".6"/>' for k in range(1, 6))
    s4 = f'''<rect width="{W}" height="{H}" fill="url(#sunset)"/>
<circle cx="760" cy="300" r="70" fill="#FFE2B5" opacity=".85"/>{cloud(250, 90, 1.4, "#FFF3E4")}{cloud(820, 130, 1, "#FFE9D6", .8)}
{mountains(330, W, ("#C99A8F", "#A9787A"), 17, 70)}
<g opacity=".8">{pagoda(140, 470, .9, body="#8E3A2A")}{pagoda(900, 470, .7, 3, body="#8E3A2A")}</g>
<path d="{ridge}" fill="#3B3F4C"/><clipPath id="rg"><path d="{ridge}"/></clipPath><g clip-path="url(#rg)">{rtiles}</g>
<path d="M340 304 Q500 290 660 304" stroke="#1C1F27" stroke-width="14" fill="none" stroke-linecap="round"/>
<path d="M330 306 q-20 -6 -34 -28 q22 6 40 18Z M670 306 q20 -6 34 -28 q-22 6 -40 18Z" fill="#1C1F27"/>
<rect x="630" y="196" width="10" height="104" fill="#C9A24A"/>{"".join(f'<ellipse cx="635" cy="{300 - k * 20}" rx="16" ry="4" fill="#C9A24A"/>' for k in range(1, 5))}
<g transform="translate(470 300) scale(1.25)">{ninja("crouch")}</g>
{sakura(980, 400, 140, 31)}'''

    # shot 5: dusk panorama with glowing lanterns
    rnd = random.Random(5)
    vill = []
    x = -20
    while x < W:
        w = rnd.uniform(80, 150)
        vill.append(house(x, 420, w, rnd.uniform(60, 100), roof=rnd.choice(["#2A2F3D", "#3B2F33"]), wall="#4B4352", seed=int(x), lit=True))
        x += w + rnd.uniform(6, 20)
    stars = "".join(f'<circle class="blink" style="animation-delay:-{rnd.uniform(0, 1.4):.1f}s" cx="{rnd.uniform(0, W):.0f}" cy="{rnd.uniform(10, 150):.0f}" r="{rnd.uniform(.8, 1.8):.1f}" fill="#FFF"/>' for _ in range(40))
    s5 = f'''<rect width="{W}" height="{H}" fill="url(#dusk)"/>{stars}
{mountains(290, W, ("#4A3E57", "#3A3247"), 23, 90)}
<g opacity=".9">{pagoda(240, 340, 1.0, roof="#221F2B", body="#5A2E2A")}{pagoda(780, 330, .8, roof="#221F2B", body="#5A2E2A")}</g>
{''.join(vill)}<rect y="420" width="{W}" height="40" fill="#1E1B24"/>
{lantern_string(0, 40, 500, 70, 70, 6, .9, True)}{lantern_string(500, 70, 1000, 40, 70, 6, .9, True)}
<g transform="translate(860 420) scale(1.05)">{ninja("stand", scarf_dir=-1)}</g>'''

    for i, body in enumerate([s1, s2, s3, s4, s5]):
        a, b = i / n, (i + 1) / n
        css.append(window(f"w{i}", a, b) + kenburns(f"k{i}", a, b, 500, 260, 1.0, 1.07, dx=(-12 if i % 2 else 12)))
        css.append(f".w{i}{{animation:w{i} {P}s linear infinite}}.k{i}{{animation:k{i} {P}s linear infinite}}")
        shots.append(f'<g class="w{i}"><g class="k{i}">{body}</g></g>')

    words = [["Hey,", "I'm", "Krish", "Kumar"], ["backend", "&", "ML", "engineer"],
             ["shipping", "on", "Kubernetes", "daily"], ["and", "a", "rustc", "contributor"],
             ["open", "to", "internships", "→"]]
    caps = []
    k = 0
    T = "translate(500px,410px) scale({}) translate(-500px,-410px)"
    for i, ws in enumerate(words):
        for j, wd in enumerate(ws):
            a = (i + j / 4) / n
            b = (i + (j + 1) / 4) / n
            cls = f"c{k}"
            fr = [(0, f"opacity:0;transform:{T.format(.6)}")]
            if a > 0:
                fr.append((a - .001, f"opacity:0;transform:{T.format(.6)}"))
            fr += [(a, f"opacity:1;transform:{T.format(.7)}"), (a + .008, f"opacity:1;transform:{T.format(1.12)}"),
                   (a + .016, f"opacity:1;transform:{T.format(1)}"), (b - .002, f"opacity:1;transform:{T.format(1)}"),
                   (b, f"opacity:0;transform:{T.format(1)}"), (1, f"opacity:0;transform:{T.format(1)}")]
            css.append(kf(cls, fr) + f".{cls}{{animation:{cls} {P}s linear infinite;opacity:0}}")
            caps.append(f'<g class="{cls}">{caption(500, 420, wd, 50)}</g>')
            k += 1
    bars, bcss = story_bars(n, P, "pb")
    pet, pcss = petals(26, W, H, 2)
    css += [bcss, pcss]
    body = f'''<defs>{defs}<clipPath id="c"><rect width="{W}" height="{H}" rx="16"/></clipPath></defs>
<g clip-path="url(#c)"><rect width="{W}" height="{H}" fill="#8EC3DE"/>{''.join(shots)}{pet}
<rect y="{H - 130}" width="{W}" height="130" fill="url(#shade)"/>
{''.join(caps)}{bars}
<g transform="translate(20 28)"><rect width="250" height="42" rx="6" fill="#000" opacity=".45"/>
{hanko(22, 21, 13, "KK", 0, 11)}<text x="44" y="19" font-family="{SANS}" font-size="15" font-weight="800" fill="#fff">KRISH KUMAR</text>
<text x="44" y="34" font-family="{MONO}" font-size="10" fill="#E8E2D2">ML · Backend · Cloud-Native</text></g></g>{frame(W, H)}'''
    return svg(W, H, body, "".join(css), "Hey, I'm Krish Kumar — backend & ML engineer, shipping on Kubernetes, rustc contributor, open to internships")


# =============================================================================
# TECH STACK — ninja dives from the sky, lands, fire erupts, the stack rises
# =============================================================================
LANES = [
    ("LANGUAGES & DATA", GOLD, INK, ["Python", "Rust", "C++", "JavaScript", "TypeScript", "PostgreSQL", "MySQL", "SQLAlchemy"]),
    ("BACKEND & INFRA", BLUE, BONE, ["FastAPI", "Flask", "Redis", "WebSockets", "Kubernetes", "Docker", "Helm", "ArgoCD", "GH Actions", "AWS"]),
    ("ML & OBSERVABILITY", VERM, BONE, ["TensorFlow", "scikit-learn", "XGBoost", "SHAP", "Gradio", "Prometheus", "Grafana", "Linux", "Git"]),
]
ABBR = {"Python": "Py", "Rust": "Rs", "C++": "C++", "JavaScript": "JS", "TypeScript": "TS", "PostgreSQL": "PG",
        "MySQL": "My", "SQLAlchemy": "SA", "FastAPI": "FA", "Flask": "Fl", "Redis": "Rd", "WebSockets": "WS",
        "Kubernetes": "K8s", "Docker": "Dk", "Helm": "Hm", "ArgoCD": "Ar", "GH Actions": "GA", "AWS": "AWS",
        "TensorFlow": "TF", "scikit-learn": "SK", "XGBoost": "XG", "SHAP": "SH", "Gradio": "Gr",
        "Prometheus": "Pr", "Grafana": "Gf", "Linux": "Lx", "Git": "Git"}


def stack_scene():
    W, H = 1000, 560
    P = 16.0
    LAND = .2
    css = []
    rnd = random.Random(8)
    # shot A: falling through the sky
    clouds = "".join(f'<g class="cu" style="animation-duration:{rnd.uniform(1.1, 2.0):.2f}s;animation-delay:-{rnd.uniform(0, 2):.2f}s">'
                     f'{cloud(rnd.uniform(0, W), H + 80, rnd.uniform(.8, 2.0), "#FFFFFF", rnd.uniform(.6, .95))}</g>' for _ in range(14))
    css.append(f".cu{{animation-name:cu;animation-timing-function:linear;animation-iteration-count:infinite}}@keyframes cu{{to{{transform:translateY(-{H + 260}px)}}}}")
    css.append(kf("dive", [(0, "transform:translate(170px,110px) scale(.7) rotate(18deg)"), (LAND, "transform:translate(520px,420px) scale(1.6) rotate(38deg)"),
                           (1, "transform:translate(520px,420px) scale(1.6) rotate(38deg)")]) + f".dive{{animation:dive {P}s cubic-bezier(.4,0,.9,.6) infinite}}")
    css.append(kf("land", [(0, "transform:scale(.6)"), (LAND, "transform:scale(1.4)"), (1, "transform:scale(1.4)")]) + f".land{{transform-origin:500px 560px;animation:land {P}s ease-in infinite}}")
    shotA = f'''<g class="wa"><rect width="{W}" height="{H}" fill="url(#skyA)"/>
<g class="land"><ellipse cx="500" cy="600" rx="520" ry="120" fill="#5C8F6A"/><ellipse cx="420" cy="560" rx="160" ry="40" fill="#4C7E8C"/>
<ellipse cx="640" cy="575" rx="120" ry="30" fill="#6FA073"/><path d="M380 560 q30 -40 70 -10 q20 -30 50 0" fill="#3F6B4B"/>{pagoda(560, 560, .4)}</g>
{clouds}<g class="dive">{ninja("dive")}</g></g>'''
    css.append(window("wa", 0, LAND, .004) + f".wa{{animation:wa {P}s linear infinite}}")

    # shot B: arena
    vy = 330
    floor = [f'<polygon points="0,{vy} {W},{vy} {W},{H} 0,{H}" fill="#9C9384"/>']
    floor += [f'<path d="M500 250 L{500 + k * 140} {H + 300}" stroke="#7E7668" stroke-width="1.5" opacity=".7"/>' for k in range(-12, 13)]
    floor += [f'<path d="M0 {yy} H{W}" stroke="#7E7668" stroke-width="1.5" opacity=".7"/>' for yy in (342, 362, 392, 432, 486, 552)]
    for _ in range(18):
        gx, gy = rnd.uniform(0, W), rnd.uniform(vy + 10, H)
        floor.append(f'<path d="M{gx:.0f} {gy:.0f} l3 -9 l3 9 l3 -7 l2 7" stroke="{MOSS}" stroke-width="2" fill="none"/>')
    arches = "".join(f'<rect x="{x}" y="232" width="74" height="100" fill="#B7AC98"/><path d="M{x + 10} 332 V270 a27 27 0 0 1 54 0 V332 Z" fill="#7C8C93"/>' for x in range(150, 850, 74))
    banners = "".join(f'<g class="sway2" style="animation-delay:-{i * .7:.1f}s"><rect x="{x}" y="240" width="30" height="74" fill="#2F4E7E"/><path d="M{x} 314 l15 12 l15 -12" fill="#2F4E7E"/>'
                      f'<circle cx="{x + 15}" cy="268" r="9" fill="none" stroke="{GOLD}" stroke-width="2.5"/></g>' for i, x in enumerate((180, 400, 570, 790)))
    css.append(".sway2{transform-box:fill-box;transform-origin:50% 0;animation:sway2 2.6s ease-in-out infinite alternate}@keyframes sway2{to{transform:skewX(4deg)}}")
    cracks = []
    for k in range(9):
        a = math.radians(-180 + k * 22.5 + rnd.uniform(-6, 6))
        L = rnd.uniform(150, 320)
        d = f"M500 474 l{L * .4 * math.cos(a):.0f} {L * .12 * math.sin(a) + 6:.0f} l{L * .6 * math.cos(a + .2):.0f} {L * .16 * math.sin(a + .2):.0f}"
        cracks.append(f'<path class="crk" d="{d}" stroke="#3B342C" stroke-width="3" fill="none" stroke-linecap="round"/>')
    css.append(kf("crk", [(0, "stroke-dashoffset:400;opacity:0"), (LAND, "stroke-dashoffset:400;opacity:1"), (LAND + .04, "stroke-dashoffset:0;opacity:1"), (.97, "stroke-dashoffset:0;opacity:1"), (1, "opacity:0")])
               + f".crk{{stroke-dasharray:400;animation:crk {P}s ease-out infinite}}")
    burst = "".join(f'<path d="M500 450 L{500 + 420 * math.cos(math.radians(a)):.0f} {450 + 260 * math.sin(math.radians(a)):.0f}" stroke="#FFE27A" stroke-width="{rnd.uniform(3, 9):.0f}" stroke-linecap="round"/>' for a in range(-170, 10, 14))
    S = "transform:translate(500px,450px) scale({}) translate(-500px,-450px)"
    css.append(kf("burst", [(0, f"opacity:0;{S.format(.1)}"), (LAND, f"opacity:0;{S.format(.1)}"), (LAND + .01, f"opacity:1;{S.format(.6)}"),
                            (LAND + .07, f"opacity:0;{S.format(1.3)}"), (1, f"opacity:0;{S.format(1.3)}")]) + f".burst{{animation:burst {P}s ease-out infinite}}")
    css.append(kf("pillar", [(0, "opacity:0"), (LAND - .01, "opacity:0"), (LAND, "opacity:1"), (LAND + .05, "opacity:0"), (1, "opacity:0")]) + f".pillar{{animation:pillar {P}s linear infinite}}")
    css.append(kf("flash", [(0, "opacity:0"), (LAND, "opacity:.95"), (LAND + .03, "opacity:0"), (1, "opacity:0")]) + f".flash{{animation:flash {P}s ease-out infinite}}")
    flames = []
    for k in range(16):
        a = 2 * math.pi * k / 16
        fx, fy = 500 + 250 * math.cos(a), 474 + 52 * math.sin(a)
        s = .8 + .5 * (1 + math.sin(a)) / 2
        flames.append((math.sin(a), f'<g transform="translate({fx:.0f} {fy:.0f}) scale({s:.2f})"><g class="fl" style="animation-delay:-{rnd.uniform(0, .5):.2f}s">'
                                    f'<path d="M0 0 C-22 -10 -14 -48 0 -82 C8 -56 26 -40 18 -10 C14 0 6 2 0 0Z" fill="#E8572B"/>'
                                    f'<path d="M0 -2 C-12 -10 -8 -34 0 -56 C6 -38 14 -28 10 -8 C8 -2 4 0 0 -2Z" fill="#F6A33B"/>'
                                    f'<path d="M0 -3 C-5 -8 -3 -20 0 -30 C3 -20 6 -14 4 -6Z" fill="#FFE08A"/></g></g>'))
    css.append(".fl{transform-box:fill-box;transform-origin:50% 100%;animation:fl .35s ease-in-out infinite alternate}@keyframes fl{to{transform:scaleY(.8) skewX(5deg)}}")
    F = "transform:translate(500px,474px) scaleY({}) translate(-500px,-474px)"
    css.append(kf("fire", [(0, f"opacity:0;{F.format(0)}"), (LAND + .02, f"opacity:0;{F.format(0)}"), (LAND + .06, f"opacity:1;{F.format(1.15)}"),
                           (LAND + .3, f"opacity:1;{F.format(1)}"), (LAND + .42, f"opacity:0;{F.format(.3)}"), (1, f"opacity:0;{F.format(.3)}")]) + f".fire{{animation:fire {P}s ease-out infinite}}")
    embers = "".join(f'<circle class="em" style="animation-delay:-{rnd.uniform(0, 1.6):.2f}s" cx="{rnd.uniform(260, 740):.0f}" cy="{rnd.uniform(440, 500):.0f}" r="{rnd.uniform(1.5, 3.5):.1f}" fill="#FFB347"/>' for _ in range(30))
    css.append(".em{animation:em 1.6s linear infinite}@keyframes em{from{transform:translateY(0);opacity:1}to{transform:translateY(-200px);opacity:0}}")
    css.append(kf("emw", [(0, "opacity:0"), (LAND + .03, "opacity:0"), (LAND + .05, "opacity:1"), (.8, "opacity:1"), (.86, "opacity:0"), (1, "opacity:0")]) + f".emw{{animation:emw {P}s linear infinite}}")
    STAND = .36
    css.append(window("nc", LAND, STAND, .002) + window("ns", STAND, .985, .004) + f".nc{{animation:nc {P}s linear infinite}}.ns{{animation:ns {P}s linear infinite}}")
    ninja_g = (f'<ellipse cx="500" cy="476" rx="70" ry="12" fill="#000" opacity=".3"/>'
               f'<g class="nc"><g transform="translate(500 476) scale(1.4)">{ninja("crouch")}</g></g>'
               f'<g class="ns"><g transform="translate(500 476) scale(1.4)">{ninja("stand")}</g></g>')
    # tiles: lying on the ground, then rising to float
    rows_y = {2: 122, 1: 210, 0: 300}
    gslots = []
    for gy, cnt, sc in ((396, 9, .5), (440, 9, .6), (512, 9, .74)):
        for c in range(cnt):
            gslots.append((90 + c * (820 / (cnt - 1)), gy, sc))
    rnd.shuffle(gslots)
    tiles = []
    order = 0
    for li, (title, col, fg, items) in enumerate(LANES):
        ay = rows_y[li]
        nI = len(items)
        xs = [80, 170, 260, 350, 650, 740, 830, 920] if li == 0 else [70 + j * (860 / (nI - 1)) for j in range(nI)]
        for j, name in enumerate(items):
            ax = xs[j]
            gx, gy, gs = gslots[order]
            rs = .30 + order * .0045
            order += 1
            ab = ABBR.get(name, name[:2])
            fs = 21 if len(ab) <= 2 else 16
            lw = len(name) * 6.9 + 14
            cls = f"t{li}_{j}"
            ground = f"transform:translate({gx:.0f}px,{gy:.0f}px) scale({gs},{gs * .3:.2f}) rotate(0deg)"
            air = f"transform:translate({ax:.0f}px,{ay:.0f}px) scale(1,1) rotate(-360deg)"
            css.append(kf(cls, [(0, ground + ";opacity:0"), (LAND - .001, ground + ";opacity:0"), (LAND, ground + ";opacity:.85"), (rs, ground + ";opacity:.85"),
                                (rs + .05, f"transform:translate({(gx + ax) / 2:.0f}px,{(gy + ay) / 2 - 40:.0f}px) scale(.9,.8) rotate(-180deg);opacity:1"),
                                (rs + .1, air + ";opacity:1"), (.965, air + ";opacity:1"),
                                (.99, f"transform:translate({ax:.0f}px,{ay - 30:.0f}px) scale(1,1) rotate(-360deg);opacity:0"), (1, ground + ";opacity:0")])
                       + f".{cls}{{animation:{cls} {P}s cubic-bezier(.3,.6,.4,1) infinite}}")
            tiles.append(f'''<g class="{cls}"><g class="bob" style="animation-delay:-{rnd.uniform(0, 2.4):.2f}s">
<rect x="-27" y="-25" width="60" height="60" rx="13" fill="#000" opacity=".4"/>
<rect x="-30" y="-30" width="60" height="60" rx="13" fill="{col}"/>
<rect x="-30" y="-30" width="60" height="60" rx="13" fill="none" stroke="#fff" stroke-opacity=".4"/>
<path d="M-22 -26 H18 Q26 -26 26 -18" fill="none" stroke="#fff" stroke-opacity=".5" stroke-width="3" stroke-linecap="round"/>
<text x="0" y="{fs * .36:.1f}" text-anchor="middle" font-family="{SANS}" font-size="{fs}" font-weight="800" fill="{fg}">{esc(ab)}</text>
<rect x="{-lw / 2:.1f}" y="35" width="{lw:.1f}" height="19" rx="9.5" fill="#0B0D0F" opacity=".85"/>
<text x="0" y="48.5" text-anchor="middle" font-family="{MONO}" font-size="11.5" font-weight="700" fill="{BONE}">{esc(name)}</text></g></g>''')
    css.append(".bob{animation:bob 2.4s ease-in-out infinite alternate}@keyframes bob{to{transform:translateY(-7px)}}")
    hud_t = .5
    U = "transform:translate(500px,60px) scale({}) translate(-500px,-60px)"
    css.append(kf("hud", [(0, f"opacity:0;{U.format(.4)}"), (hud_t, f"opacity:0;{U.format(.4)}"), (hud_t + .02, f"opacity:1;{U.format(1.12)}"),
                          (hud_t + .035, f"opacity:1;{U.format(1)}"), (.97, f"opacity:1;{U.format(1)}"), (.99, f"opacity:0;{U.format(1)}"), (1, f"opacity:0;{U.format(1)}")]) + f".hud{{animation:hud {P}s linear infinite}}")
    stars = "".join(f'<path transform="translate({x} 66) scale(.9)" d="M0 -10 L3 -3 L10 -3 L4 2 L6 9 L0 5 L-6 9 L-4 2 L-10 -3 L-3 -3Z" fill="{GOLD}"/>' for x in range(456, 556, 22))
    hud = f'''<g class="hud"><text x="500" y="46" text-anchor="middle" font-family="{HEAVY}" font-size="34" font-weight="900" fill="{GOLD}" stroke="{INK}" stroke-width="7" paint-order="stroke" stroke-linejoin="round" letter-spacing="2">STACK UNLOCKED</text>
{stars}<text x="500" y="92" text-anchor="middle" font-family="{MONO}" font-size="12.5" font-weight="700" fill="#fff" stroke="{INK}" stroke-width="4" paint-order="stroke">27 JUTSU MASTERED · COMBO: MAX</text></g>'''
    legend, x = [], 196
    for title, col, _, _ in LANES:
        w = len(title) * 7.4 + 34
        legend.append(f'<rect x="{x}" y="526" width="{w:.0f}" height="24" rx="12" fill="#0B0D0F" opacity=".85" stroke="{col}"/>'
                      f'<circle cx="{x + 14}" cy="538" r="5" fill="{col}"/>'
                      f'<text x="{x + 25}" y="542.5" font-family="{MONO}" font-size="11.5" font-weight="700" fill="{BONE}">{esc(title)}</text>')
        x += w + 12
    shotB = f'''<g class="wb"><rect width="{W}" height="{vy}" fill="url(#skyB)"/>{cloud(200, 70, 1.2)}{cloud(760, 50, 1.4)}
{mountains(250, W, ("#9FB6A6", "#7E9A88"), 31, 120)}
<path d="M300 170 v80 M318 160 v90 M680 150 v100" stroke="#DDEEF2" stroke-width="4" opacity=".8"/>
{pagoda(110, 240, .8)}{pagoda(900, 236, .7, 3)}
{arches}<rect x="150" y="222" width="700" height="12" fill="#A1957F"/>{banners}
{''.join(floor)}{''.join(cracks)}
<g class="pillar"><rect x="470" y="0" width="60" height="474" fill="#FFF6C8" opacity=".85"/><rect x="430" y="0" width="140" height="474" fill="#FFF6C8" opacity=".3"/></g>
<g class="burst">{burst}</g><g class="emw">{embers}</g>
<g class="fire">{''.join(f for s_, f in flames if s_ < 0)}</g>
{ninja_g}
<g class="fire">{''.join(f for s_, f in flames if s_ >= 0)}</g>
{''.join(tiles)}{hud}{''.join(legend)}
<rect class="flash" width="{W}" height="{H}" fill="#FFFBE8"/></g>'''
    css.append(window("wb", LAND, 1, .004) + f".wb{{animation:wb {P}s linear infinite}}")
    body = f'''<defs><clipPath id="c"><rect width="{W}" height="{H}" rx="16"/></clipPath>
<linearGradient id="skyA" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#5FA2D6"/><stop offset="1" stop-color="#CDE6F3"/></linearGradient>
<linearGradient id="skyB" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#7DB4D8"/><stop offset="1" stop-color="#E6EEE6"/></linearGradient></defs>
<g clip-path="url(#c)"><rect width="{W}" height="{H}" fill="#7DB4D8"/>{shotA}{shotB}</g>{frame(W, H)}'''
    return svg(W, H, body, "".join(css), "Tech stack: " + "; ".join(f"{t}: {', '.join(i)}" for t, _, _, i in LANES))


# =============================================================================
# SCROLLS — old, torn, stained paper between wooden rollers (unrolls on load)
# =============================================================================
def torn_edge(x0, x1, y, amp, seed, down=True):
    rnd = random.Random(seed)
    p = []
    x = x0
    while x < x1:
        p.append((x, y + (rnd.uniform(0, amp) if down else -rnd.uniform(0, amp))))
        x += rnd.uniform(5, 14)
    p.append((x1, y))
    return p


JP = "'Yu Gothic', 'Hiragino Sans', 'Noto Sans JP', 'MS Gothic', sans-serif"
SNAVY = "#2D3A86"


def scroll_frame(W, H, seed, inner, navy=False):
    """Opened ninja scroll: old, torn, stained paper wound onto ONE roll on the left (the other end
    hangs free with a ragged edge). The roll alternates: cream with navy bands + 天, or navy with a
    cream label + 地. Roll ends show the wound paper (olive) around a dark core. Unrolls on load."""
    rnd = random.Random(seed)
    cx, R = 56, 23                       # the roll
    x0, x1, y0, y1 = cx, W - 46, 15, H - 15
    top = torn_edge(x0 + 20, x1 - 10, y0, 6, seed, down=True)
    bot = torn_edge(x0 + 20, x1 - 10, y1, 6, seed + 1, down=False)
    right = []                            # ragged free end
    y = y0
    while y < y1:
        right.append((x1 + rnd.uniform(-14, 6), y)); y += rnd.uniform(6, 16)
    right.append((x1 - 6, y1))
    tx = rnd.uniform(x0 + 260, x1 - 300)  # a bite torn out of the bottom edge
    bot = [p for p in bot if not (tx <= p[0] <= tx + 70)]
    bite = [(tx, y1), (tx + 9, y1 - 7), (tx + 20, y1 - 12), (tx + 29, y1 - 6), (tx + 42, y1 - 14), (tx + 57, y1 - 5), (tx + 70, y1)]
    bl = [p for p in bot if p[0] < tx]; br = [p for p in bot if p[0] > tx + 70]
    outline = [(x0, y0)] + top + right + list(reversed(br)) + list(reversed(bite)) + list(reversed(bl)) + [(x0, y1)]
    paper = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in outline) + " Z"
    stains = "".join(f'<ellipse cx="{rnd.uniform(x0 + 60, x1 - 40):.0f}" cy="{rnd.uniform(y0 + 10, y1 - 10):.0f}" rx="{rnd.uniform(20, 70):.0f}" ry="{rnd.uniform(14, 45):.0f}" fill="url(#stain)"/>' for _ in range(8))
    rings = "".join(f'<circle cx="{rnd.uniform(x0 + 120, x1 - 80):.0f}" cy="{rnd.uniform(y0 + 25, y1 - 25):.0f}" r="{rnd.uniform(14, 26):.0f}" fill="none" stroke="#7A5A2A" stroke-opacity=".16" stroke-width="{rnd.uniform(1.5, 3):.1f}" stroke-dasharray="{rnd.randint(20, 60)} {rnd.randint(4, 12)}"/>' for _ in range(2))
    fox = "".join(f'<circle cx="{rnd.uniform(x0 + 30, x1 - 10):.0f}" cy="{rnd.uniform(y0 + 6, y1 - 6):.0f}" r="{rnd.uniform(.8, 2.6):.1f}" fill="#7A5226" opacity="{rnd.uniform(.12, .35):.2f}"/>' for _ in range(36))
    fibers = "".join(f'<path d="M{rnd.uniform(x0, x1):.0f} {rnd.uniform(y0, y1):.0f} q{rnd.uniform(-20, 20):.0f} {rnd.uniform(-3, 3):.0f} {rnd.uniform(-40, 40):.0f} {rnd.uniform(-4, 4):.0f}" stroke="#8A6E40" stroke-opacity=".18" fill="none"/>' for _ in range(40))
    creases = "".join(f'<path d="M{x:.0f} {y0} q{rnd.uniform(-6, 6):.0f} {(y1 - y0) / 2:.0f} {rnd.uniform(-4, 4):.0f} {y1 - y0}" stroke="#7A5A2A" stroke-opacity=".16" stroke-width="2" fill="none"/>' for x in (x0 + (x1 - x0) * f for f in (.27, .52, .77)))
    holes = "".join(f'<ellipse cx="{hx:.0f}" cy="{hy:.0f}" rx="{r_:.1f}" ry="{r_ * .7:.1f}" fill="#0d1117" stroke="#4A2C12" stroke-opacity=".7" stroke-width="2.5"/>'
                    for hx, hy, r_ in [(rnd.uniform(x1 - 140, x1 - 60), rnd.uniform(y0 + 12, y0 + 30), rnd.uniform(3, 5))])
    bands = (f'<path d="M{x0} {y0 + 9} H{x1}" stroke="{SNAVY}" stroke-width="4" stroke-opacity=".55"/><path d="M{x0} {y0 + 16} H{x1}" stroke="{SNAVY}" stroke-width="1.2" stroke-opacity=".5"/>'
             f'<path d="M{x0} {y1 - 9} H{x1}" stroke="{SNAVY}" stroke-width="4" stroke-opacity=".55"/><path d="M{x0} {y1 - 16} H{x1}" stroke="{SNAVY}" stroke-width="1.2" stroke-opacity=".5"/>')
    lab = min(78, H * .5)
    ks = min(42, lab * .6)
    t, b = 8, H - 8

    def cap(cy):
        swirl = "".join(f'<path d="M{cx - r * 1.0:.1f} {cy + .5:.1f} a{r} {r * .3:.1f} 0 0 1 {r * 1.7:.1f} -{r * .12:.1f}" fill="none" stroke="#5E6440" stroke-width=".9" opacity=".8"/>' for r in (17, 12.5))
        return (f'<ellipse cx="{cx}" cy="{cy}" rx="{R}" ry="7" fill="url(#cap)" stroke="#2A2A1C" stroke-width="1.4"/>{swirl}'
                f'<ellipse cx="{cx}" cy="{cy + .5}" rx="8.5" ry="3" fill="#2E2A26"/><ellipse cx="{cx - 1.5}" cy="{cy - .4}" rx="5" ry="1.5" fill="#4E4842"/>')
    if navy:
        body = (f'<rect x="{cx - R}" y="{t}" width="{2 * R}" height="{b - t}" fill="url(#rb)" stroke="#1E1A17" stroke-width="1.6"/>'
                f'<rect x="{cx - R}" y="{H / 2 - lab / 2:.1f}" width="{2 * R}" height="{lab:.1f}" fill="url(#rw)" stroke="#1E1A17" stroke-width="1.2"/>'
                f'<path d="M{cx - R + 6} {t + 10} V{b - 10}" stroke="#9FB0FF" stroke-opacity=".35" stroke-width="3"/>')
        kanji = "地"
    else:
        bh = max(5, H * .05)
        body = (f'<rect x="{cx - R}" y="{t}" width="{2 * R}" height="{b - t}" fill="url(#rw)" stroke="#1E1A17" stroke-width="1.6"/>'
                + "".join(f'<rect x="{cx - R + .8}" y="{yb:.1f}" width="{2 * R - 1.6}" height="{bh:.1f}" fill="url(#rb)"/>' for yb in (H / 2 - lab / 2 - bh - 3, H / 2 + lab / 2 + 3))
                + "".join(f'<circle cx="{cx + rnd.uniform(-14, 14):.0f}" cy="{rnd.uniform(t + 8, b - 8):.0f}" r=".9" fill="#8A7E60" opacity=".6"/>' for _ in range(5)))
        kanji = "天"
    roll = (f'<g><rect x="{cx - R + 4}" y="{t + 6}" width="{2 * R}" height="{b - t}" fill="#000" opacity=".3"/>{body}'
            f'<text x="{cx}" y="{H / 2 + ks * .36:.1f}" text-anchor="middle" font-family="{JP}" font-size="{ks:.0f}" font-weight="900" fill="#141414">{kanji}</text>'
            f'{cap(t)}{cap(b)}</g>')
    css = (f".pp{{transform-origin:{x0}px 0;animation:pp 1.3s cubic-bezier(.25,.8,.3,1) both}}@keyframes pp{{from{{transform:scaleX(.02)}}}}")
    body = f'''<defs>
<linearGradient id="rw" x1="0" x2="1"><stop offset="0" stop-color="#9C937A"/><stop offset=".3" stop-color="#F2ECD8"/><stop offset=".48" stop-color="#FFFCF2"/><stop offset=".8" stop-color="#D9D0B4"/><stop offset="1" stop-color="#8E856C"/></linearGradient>
<linearGradient id="rb" x1="0" x2="1"><stop offset="0" stop-color="#141B3F"/><stop offset=".35" stop-color="#3A4A9E"/><stop offset=".5" stop-color="#5566BC"/><stop offset=".8" stop-color="#2A377C"/><stop offset="1" stop-color="#121838"/></linearGradient>
<radialGradient id="cap" cx=".45" cy=".4"><stop offset="0" stop-color="#B9B98E"/><stop offset=".7" stop-color="#A2A276"/><stop offset="1" stop-color="#7E7F55"/></radialGradient>
<radialGradient id="stain"><stop offset="0" stop-color="#9C7A45" stop-opacity=".28"/><stop offset=".7" stop-color="#9C7A45" stop-opacity=".1"/><stop offset="1" stop-color="#9C7A45" stop-opacity="0"/></radialGradient>
<linearGradient id="paper" x1="0" x2="1"><stop offset="0" stop-color="#CDB98A"/><stop offset=".06" stop-color="{PAPER}"/><stop offset=".85" stop-color="#E6D3A8"/><stop offset="1" stop-color="#CDB283"/></linearGradient>
<filter id="burnf" x="-5%" y="-20%" width="110%" height="140%"><feGaussianBlur stdDeviation="5"/></filter>
<clipPath id="pc"><path d="{paper}"/></clipPath></defs>
<g class="pp"><path d="{paper}" fill="#000" opacity=".35" transform="translate(4 6)"/>
<path d="{paper}" fill="url(#paper)"/><g clip-path="url(#pc)">{stains}{rings}{fibers}{creases}{fox}{bands}
<path d="{paper}" fill="none" stroke="#5A3412" stroke-opacity=".55" stroke-width="16" filter="url(#burnf)"/>{inner}</g>
<path d="{paper}" fill="none" stroke="#6A4A22" stroke-opacity=".8" stroke-width="1.2"/>{holes}</g>
{roll}'''
    return body, css


def _wrap_px(text, size, width):
    """Wrap by measured width (Segoe UI metrics, what most viewers render)."""
    from PIL import ImageFont
    f = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", size)
    lines, cur = [], ""
    for w in text.split():
        c = (cur + " " + w).strip()
        if f.getlength(c) <= width:
            cur = c
        else:
            lines.append(cur); cur = w
    return lines + [cur]


def project_scroll(name, tag, metric, link, tech, seal, idx, desc, featured=False):
    lines = _wrap_px(desc, 15, 520)
    y_desc = 148 if featured else 140
    H = y_desc + 21 * (len(lines) - 1) + 88
    W = 1000
    rnd = random.Random(idx * 7 + 3)
    chips = []
    x = 210
    for t in tech:
        w = len(t) * 7.6 + 20
        chips.append(f'<g transform="rotate({rnd.uniform(-1.5, 1.5):.1f} {x + w / 2:.0f} {H - 54})"><rect x="{x:.0f}" y="{H - 66}" width="{w:.0f}" height="24" rx="2" fill="none" stroke="{INK}" stroke-opacity=".55" stroke-dasharray="3 2"/>'
                     f'<text x="{x + w / 2:.0f}" y="{H - 49}" text-anchor="middle" font-family="{MONO}" font-size="12" font-weight="700" fill="{INK}">{esc(t)}</text></g>')
        x += w + 8
    label = "★ FEATURED MISSION · S-RANK · IN ACTIVE DEVELOPMENT" if featured else f"MISSION {idx:02d} · {tag}"
    my = H / 2 - 16
    body_txt = "".join(f'<text x="210" y="{y_desc + i * 21}" font-family="{SANS}" font-size="15" fill="#2E2418">{esc(ln)}</text>' for i, ln in enumerate(lines))
    inner = f'''{hanko(138, H / 2 - 4, 38 if featured else 34, seal, -7, 26)}
<text x="210" y="50" font-family="{MONO}" font-size="12" font-weight="700" letter-spacing="2" fill="{VERM}">{esc(label)}</text>
<text x="208" y="{94 if featured else 90}" font-family="{SERIF}" font-size="{40 if featured else 34}" font-weight="700" fill="{INK}">{esc(name)}</text>
<text x="210" y="{120 if featured else 114}" font-family="{MONO}" font-size="13" fill="#5A4426" text-decoration="underline">⛩ {esc(link)}</text>
{body_txt}
{''.join(chips)}
<g transform="rotate(-10 822 {my:.0f})" opacity=".85"><circle cx="822" cy="{my:.0f}" r="40" fill="none" stroke="{VERM}" stroke-width="3"/>
<circle cx="822" cy="{my:.0f}" r="33" fill="none" stroke="{VERM}" stroke-width="1" stroke-dasharray="3 3"/>
<text x="822" y="{my + 5:.0f}" text-anchor="middle" font-family="{MONO}" font-size="{13 if len(metric) < 8 else 11}" font-weight="700" fill="{VERM}">{esc(metric)}</text></g>
<text x="906" y="{H - 34}" text-anchor="end" font-family="{HAND}" font-size="14" fill="#6B4E2A">open the repo ▸</text>'''
    body, css = scroll_frame(W, H, idx * 13 + 5, inner, navy=idx % 2 == 1)
    return svg(W, H, body, css, f"{name}: {tag.title()}. {desc}")


def more_scroll():
    W, H = 1000, 128
    inner = (f'<text x="500" y="66" text-anchor="middle" font-family="{SERIF}" font-size="26" font-weight="700" fill="{INK}">More missions on GitHub ▸</text>'
             f'<text x="500" y="90" text-anchor="middle" font-family="{HAND}" font-size="13" fill="#6B4E2A" textLength="260" lengthAdjust="spacingAndGlyphs">experiments · coursework · open source</text>')
    body, css = scroll_frame(W, H, 99, inner)
    return svg(W, H, body, css, "More projects on GitHub")


def jutsu_scroll():
    W, H = 1000, 300
    cols = []
    for i, (title, col, _, items) in enumerate(LANES):
        x = 128 + i * 262
        cols.append(f'<circle cx="{x - 14}" cy="56" r="8" fill="{col}"/>'
                    f'<text x="{x}" y="61" font-family="{MONO}" font-size="12.5" font-weight="700" letter-spacing="1.5" fill="{VERM}">{esc(title)}</text>'
                    f'<path d="M{x - 22} 72 H{x + 228}" stroke="{INK}" stroke-opacity=".35"/>')
        for j, it in enumerate(items):
            r, c = divmod(j, 2)
            cols.append(f'<text x="{x + c * 120}" y="{100 + r * 34}" font-family="{SERIF}" font-size="16" font-weight="700" fill="{INK}"{' textLength="108" lengthAdjust="spacingAndGlyphs"' if len(it) > 11 else ''}>{esc(it)}</text>')
    inner = "".join(cols) + hanko(872, 236, 24, "技", -8, 24)
    body, css = scroll_frame(W, H, 42, inner, navy=True)
    return svg(W, H, body, css, "Jutsu scroll — " + "; ".join(f"{t}: {', '.join(i)}" for t, _, _, i in LANES))


# =============================================================================
# VILLAGE TOUR — six landmarks, one project each, big captions
# =============================================================================
TOUR = [
    ("CAPSTONECONNECT", "REAL-TIME PLATFORM · 500+ WEBSOCKETS"),
    ("NIMBUS", "K8S SELF-SERVICE PAAS · 3 CRDs"),
    ("SECURE SHARE", "ENCRYPTED FILE SHARING · RUST CORE"),
    ("HOSPITAL MGMT", "HEALTHCARE PORTAL · BCNF SCHEMA"),
    ("TURBOFAN RUL", "PREDICTIVE MAINTENANCE · BiLSTM"),
    ("SUPPLY CHAIN RISK", "ML CLASSIFICATION · 4 MODELS"),
]


def village_tour():
    W, H = 1000, 460
    n = len(TOUR)
    P = 3.4 * n
    css = []
    rnd = random.Random(77)

    def ground(y):
        return (f'<polygon points="0,{y} {W},{y} {W},{H} 0,{H}" fill="url(#dirt)"/>'
                + "".join(f'<ellipse cx="{rnd.uniform(0, W):.0f}" cy="{rnd.uniform(y + 10, H):.0f}" rx="{rnd.uniform(6, 22):.0f}" ry="2.5" fill="#8A6A48" opacity=".5"/>' for _ in range(24)))

    s1 = f'''<rect width="{W}" height="{H}" fill="url(#vs)"/>{cloud(200, 60)}{cloud(800, 90, .8)}{mountains(260, W, ("#9FB4AE", "#86A096"), 41, 60)}
{ground(300)}<polygon points="420,300 580,300 820,{H} 180,{H}" fill="#B8956C"/>
<g opacity=".85">{house(430, 300, 140, 70, seed=2)}{pagoda(520, 300, .5)}</g>
<rect x="150" y="60" width="70" height="300" fill="#6E5236"/><rect x="780" y="60" width="70" height="300" fill="#6E5236"/>
<rect x="110" y="30" width="780" height="40" fill="#4E3A26"/><rect x="130" y="70" width="740" height="12" fill="#3E2E1E"/>
<polygon points="220,90 400,110 400,330 220,350" fill="#5F6E5A"/><polygon points="780,90 600,110 600,330 780,350" fill="#5F6E5A"/>
<circle cx="310" cy="220" r="46" fill="none" stroke="{VERM}" stroke-width="12"/><circle cx="690" cy="220" r="46" fill="none" stroke="{VERM}" stroke-width="12"/>
<rect x="380" y="36" width="240" height="30" fill="{PAPER}"/><text x="500" y="58" text-anchor="middle" font-family="{SERIF}" font-size="18" font-weight="700" fill="{INK}">WELCOME</text>
{sakura(40, 120, 110, 3)}{sakura(980, 140, 100, 4)}'''
    noren = "".join(f'<rect x="{300 + i * 82}" y="180" width="76" height="86" fill="{PAPER}"/>'
                    f'<text x="{338 + i * 82}" y="236" text-anchor="middle" font-family="{SERIF}" font-size="34" font-weight="700" fill="{VERM}">{ch}</text>' for i, ch in enumerate("NIMBUS"))
    s2 = f'''<rect width="{W}" height="{H}" fill="url(#vs)"/>{cloud(140, 60, .9)}{house(-30, 330, 220, 150, seed=8)}{house(830, 330, 200, 140, roof="#A9553A", seed=9)}
{ground(330)}
<rect x="260" y="120" width="580" height="230" fill="#6E5236"/><rect x="280" y="150" width="540" height="200" fill="#3B2A1C"/>
<path d="M230 150 L270 96 H830 L870 150 Z" fill="#3E5C86"/><rect x="230" y="146" width="640" height="10" fill="#2B4266"/>
<rect x="270" y="266" width="560" height="26" fill="#9A7448"/><rect x="270" y="290" width="560" height="60" fill="#7A5A38"/>
{noren}{''.join(f'<rect x="{320 + i * 110}" y="330" width="40" height="10" rx="4" fill="#C9302C"/><rect x="{336 + i * 110}" y="338" width="8" height="40" fill="#555"/>' for i in range(5))}
{lantern(250, 190, 1.4, True)}{lantern(850, 190, 1.4, True)}'''
    posts = []
    for x, y, s in [(200, 360, 1.1), (330, 340, .9), (450, 326, .75), (560, 318, .65), (660, 326, .75), (780, 340, .9), (900, 362, 1.1)]:
        posts.append(f'<rect x="{x - 14 * s:.0f}" y="{y - 110 * s:.0f}" width="{28 * s:.0f}" height="{110 * s:.0f}" fill="#8A6A48"/>'
                     f'<ellipse cx="{x}" cy="{y - 110 * s:.0f}" rx="{14 * s:.0f}" ry="{5 * s:.0f}" fill="#A9855E"/>'
                     f'<circle cx="{x}" cy="{y - 80 * s:.0f}" r="{6 * s:.0f}" fill="none" stroke="#4A3626" stroke-width="2"/>'
                     f'<rect x="{x - 14 * s:.0f}" y="{y - 60 * s:.0f}" width="{28 * s:.0f}" height="{8 * s:.0f}" fill="#C9A86A"/>')
    trees = "".join(f'<circle cx="{x}" cy="{rnd.uniform(150, 200):.0f}" r="{rnd.uniform(60, 90):.0f}" fill="{rnd.choice(["#4F7A45", "#5E8A50", "#3F6B3B"])}"/>' for x in range(0, 1100, 80))
    s3 = f'''<rect width="{W}" height="{H}" fill="url(#vs)"/>{trees}
<rect y="210" width="{W}" height="70" fill="#7A5A38"/>{''.join(f'<rect x="{x}" y="200" width="8" height="84" fill="#5A4026"/>' for x in range(0, W, 46))}
{ground(280)}{''.join(posts)}
<g transform="translate(560 318) scale(.55)">{ninja("stand")}</g>'''
    stacks = "".join(f'<rect x="{x}" y="{280 - h}" width="54" height="{h}" fill="#F3EFE6"/>' + "".join(f'<rect x="{x}" y="{280 - k}" width="54" height="1" fill="#D8D1C2"/>' for k in range(4, h, 5))
                     for x, h in ((140, 160), (210, 120), (790, 190), (860, 140)))
    s4 = f'''<rect width="{W}" height="{H}" fill="#D9C7AE"/>
<rect x="120" y="70" width="760" height="190" fill="#AFC6D4"/>{mountains(240, W, ("#8FA6B0", "#7D95A0"), 55, 50)}
<rect x="0" y="0" width="120" height="280" fill="#D9C7AE"/><rect x="880" y="0" width="120" height="280" fill="#D9C7AE"/><rect x="0" y="0" width="{W}" height="70" fill="#D9C7AE"/>
{''.join(f'<rect x="{x}" y="70" width="14" height="190" fill="#7A6450"/>' for x in (120, 310, 500, 690, 866))}
<rect x="120" y="60" width="760" height="14" fill="#7A6450"/><ellipse cx="500" cy="34" rx="70" ry="12" fill="#FFF3C9"/>
<polygon points="0,280 {W},280 {W},{H} 0,{H}" fill="#B9855A"/>{''.join(f'<path d="M500 230 L{500 + k * 160} {H + 100}" stroke="#9A6C45" opacity=".6"/>' for k in range(-6, 7))}
{''.join(f'<path d="M0 {y} H{W}" stroke="#9A6C45" opacity=".6"/>' for y in (300, 330, 372, 430))}
<rect x="340" y="250" width="320" height="22" fill="#5A3B24"/><rect x="350" y="272" width="300" height="90" fill="#6E4A2E"/>
<rect x="455" y="200" width="90" height="56" rx="4" fill="#222"/><rect x="462" y="206" width="76" height="44" fill="#2F6F8F"/>
{stacks}'''
    carve = "".join(f'<text x="{x + 5}" y="245" text-anchor="middle" font-family="{SERIF}" font-size="130" font-weight="700" fill="#7A5A3A">{esc(t)}</text>'
                    f'<text x="{x}" y="240" text-anchor="middle" font-family="{SERIF}" font-size="130" font-weight="700" fill="#CDAE84">{esc(t)}</text>' for x, t in ((200, "{ }"), (500, "</>"), (800, "λ")))
    bush = "".join(f'<circle cx="{x}" cy="{rnd.uniform(320, 340):.0f}" r="{rnd.uniform(30, 46):.0f}" fill="{rnd.choice(["#4F7A45", "#5E8A50"])}"/>' for x in range(0, 1050, 60))
    s5 = f'''<rect width="{W}" height="{H}" fill="url(#vs)"/>{cloud(120, 50)}{cloud(880, 40, .9)}
<path d="M0 90 Q200 40 500 60 Q800 40 1000 90 V330 H0 Z" fill="#B48E64"/>
<path d="M0 90 Q200 40 500 60 Q800 40 1000 90 V110 Q800 70 500 82 Q200 64 0 110 Z" fill="#5E8A50"/>
{carve}{bush}
{house(40, 460, 200, 100, seed=15)}{house(300, 460, 160, 90, roof="#A9553A", seed=16)}{house(560, 460, 180, 110, seed=17)}{house(800, 460, 190, 95, roof="#A9553A", seed=18)}'''
    s6 = f'''<rect width="{W}" height="{H}" fill="url(#vs)"/>{cloud(300, 70, 1.2)}
{mountains(230, W, ("#A4B8B4", "#8AA39C"), 61, 80)}
<rect x="610" y="150" width="90" height="160" fill="#D9D2C2"/><ellipse cx="655" cy="150" rx="45" ry="12" fill="#C9C0AC"/><rect x="620" y="110" width="70" height="40" fill="#BDB5A3"/>
<text x="655" y="140" text-anchor="middle" font-family="{SERIF}" font-size="20" font-weight="700" fill="{VERM}">◎</text>
{''.join(house(x, 330 + (x % 3) * 30, w, h, roof=r, seed=x) for x, w, h, r in ((0, 160, 90, "#3E4A5C"), (170, 140, 110, "#A9553A"), (320, 180, 80, "#3E4A5C"), (520, 120, 100, "#A9553A"), (720, 170, 120, "#3E4A5C"), (880, 140, 90, "#A9553A")))}
{pagoda(440, 330, .9)}{ground(420)}'''

    shots, caps = [], []
    for i, (body, (title, sub)) in enumerate(zip([s1, s2, s3, s4, s5, s6], TOUR)):
        a, b = i / n, (i + 1) / n
        css.append(window(f"v{i}", a, b) + kenburns(f"q{i}", a, b, 500, 240, 1.0, 1.1, dx=(10 if i % 2 else -10)))
        css.append(f".v{i}{{animation:v{i} {P}s linear infinite}}.q{i}{{animation:q{i} {P}s linear infinite}}")
        shots.append(f'<g class="v{i}"><g class="q{i}">{body}</g></g>')
        ca = a + .25 / n
        css.append(kf(f"cp{i}", [(0, "opacity:0;transform:translateY(16px)"), (ca, "opacity:0;transform:translateY(16px)"), (ca + .02, "opacity:1;transform:translateY(0)"),
                                 (b - .01, "opacity:1;transform:translateY(0)"), (b, "opacity:0;transform:translateY(0)"), (1, "opacity:0;transform:translateY(0)")])
                   + f".cp{i}{{animation:cp{i} {P}s ease-out infinite;opacity:0}}")
        caps.append(f'<g class="cp{i}">{caption(500, 396, title, 50 if len(title) < 14 else 42, fill="#F7A8CF")}'
                    f'{caption(500, 428, f"STOP {i + 1} / {n} · {sub}", 15, fill="#FFFFFF", sw=5)}</g>')
    bars, bcss = story_bars(n, P, "vb")
    pet, pcss = petals(16, W, H, 9)
    css += [bcss, pcss]
    body = f'''<defs><clipPath id="c"><rect width="{W}" height="{H}" rx="16"/></clipPath>
<linearGradient id="vs" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#A9C3D6"/><stop offset="1" stop-color="#EADFCB"/></linearGradient>
<linearGradient id="dirt" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#C3A27C"/><stop offset="1" stop-color="#9E7C58"/></linearGradient>
<linearGradient id="vg" x1="0" y1="0" x2="0" y2="1"><stop offset=".6" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".55"/></linearGradient></defs>
<g clip-path="url(#c)">{''.join(shots)}{pet}<rect width="{W}" height="{H}" fill="url(#vg)"/>{''.join(caps)}{bars}
<g transform="translate(20 28)"><rect width="200" height="30" rx="6" fill="#000" opacity=".5"/>
<text x="12" y="20" font-family="{MONO}" font-size="12" font-weight="700" fill="#fff">⛩ VILLAGE TOUR · 6 STOPS</text></g></g>{frame(W, H)}'''
    return svg(W, H, body, "".join(css), "Village tour of projects: " + ", ".join(t for t, _ in TOUR))


# =============================================================================
# WHY HIRE ME — a 3D village street with parallax and a hanging signboard
# =============================================================================
def why_street():
    W, H = 1000, 470
    vx, vy = 560, 300
    rnd = random.Random(12)
    css = [".far{animation:par 9s ease-in-out infinite alternate}.mid{animation:par2 9s ease-in-out infinite alternate}.near{animation:par3 9s ease-in-out infinite alternate}"
           "@keyframes par{to{transform:translateX(-5px)}}@keyframes par2{to{transform:translateX(-12px)}}@keyframes par3{to{transform:translateX(-22px)}}"
           ".bn{transform-box:fill-box;transform-origin:50% 0;animation:bn 3s ease-in-out infinite alternate}@keyframes bn{to{transform:skewX(-3deg)}}"
           ".sign{transform-origin:500px 0;animation:sg 4s ease-in-out infinite alternate}@keyframes sg{from{transform:rotate(-.6deg)}to{transform:rotate(.6deg)}}"]
    road = (f'<polygon points="0,{H} {vx - 60},{vy} {vx + 60},{vy} {W},{H}" fill="url(#road)"/>'
            + "".join(f'<path d="M{rnd.uniform(380, 720):.0f} {rnd.uniform(330, 460):.0f} q{rnd.uniform(-30, 30):.0f} 10 {rnd.uniform(-50, 50):.0f} 30" stroke="#8B6A4A" stroke-width="2" fill="none"/>' for _ in range(6)))
    shop = f'''<polygon points="0,40 300,150 300,{vy + 70} 0,{H}" fill="#E6DCC6"/>
<polygon points="0,{H - 150} 300,{vy - 10} 300,{vy + 70} 0,{H}" fill="#D9D0BC"/>
<polygon points="0,{H - 140} 140,{vy + 10} 140,{vy + 120} 0,{H - 10}" fill="#7D9AA6" opacity=".8"/>
<polygon points="160,{vy + 6} 280,{vy - 26} 280,{vy + 64} 160,{vy + 104}" fill="#7D9AA6" opacity=".8"/>
<polygon points="0,{H - 170} 310,{vy - 34} 320,{vy - 16} 0,{H - 126}" fill="{VERM}"/>
<polygon points="0,120 300,200 300,214 0,140" fill="{VERM}"/>
<polygon points="30,{H - 250} 250,{vy - 90} 250,{vy - 46} 30,{H - 196}" fill="#E7D9A8" stroke="#4A3626" stroke-width="4"/>
<text transform="matrix(1 -.3 0 1 140 {vy - 22})" text-anchor="middle" font-family="{SERIF}" font-size="30" font-weight="700" fill="{INK}">TEA HOUSE</text>
<polygon points="0,{H - 10} 300,{vy + 70} 330,{vy + 76} 0,{H}" fill="#B9705A"/>'''
    mid = f'''{house(330, vy + 10, 120, 110, roof="#B8533A", seed=4)}
<rect x="370" y="130" width="80" height="120" fill="#E4E2DC"/><ellipse cx="410" cy="130" rx="40" ry="10" fill="#CFCAC0"/>
<rect x="472" y="210" width="60" height="100" fill="#D2C2A4"/><rect x="478" y="216" width="48" height="24" fill="#D87A48"/>
<rect x="520" y="226" width="80" height="84" fill="#9FB8C0"/><path d="M516 228 Q560 200 604 228 Z" fill="#B8533A"/>
<rect x="612" y="150" width="40" height="160" fill="#9AA7AE"/><path d="M604 156 Q632 110 660 156 Z" fill="#7E8C94"/>
<circle cx="680" cy="250" r="40" fill="#6E9A58"/>'''
    fence = (f'<polygon points="660,{vy} 1000,160 1000,{H - 20} 660,{vy + 30}" fill="#6E5A44"/>'
             + "".join(f'<path d="M{660 + k * 20} {vy - k * 8.5:.0f} V{vy + 30 + k * 8:.0f}" stroke="#4A3A2A" stroke-width="2"/>' for k in range(17)))
    banner = (f'<rect x="880" y="140" width="6" height="320" fill="#6E5236"/><rect x="820" y="140" width="66" height="6" fill="#6E5236"/>'
              f'<g class="bn"><rect x="818" y="148" width="62" height="250" fill="#7A6AA8"/>'
              f'<circle cx="849" cy="190" r="22" fill="none" stroke="#F2EEF6" stroke-width="5"/><text x="849" y="198" text-anchor="middle" font-family="{SERIF}" font-size="22" font-weight="700" fill="#F2EEF6">K</text>'
              + "".join(f'<text x="849" y="{248 + i * 30}" text-anchor="middle" font-family="{SERIF}" font-size="24" font-weight="700" fill="#F2EEF6">{c}</text>' for i, c in enumerate("HIRE"))
              + '</g>')
    rows = [("Defensive & idempotent design", "every state-changing endpoint tolerates partial failure and concurrency"),
            ("Declarative infra & GitOps", "manifests, Helm charts and ArgoCD pipelines for repeatable deploys"),
            ("Database efficiency first", "normalized schemas, stored procedures for atomic ops, Redis caching"),
            ("Observability built in", "Prometheus + Grafana before incidents reach users")]
    lines = []
    for i, (a, b) in enumerate(rows):
        y = 266 + i * 42
        lines.append(f'{hanko(196, y - 6, 12, str(i + 1), -6, 13)}'
                     f'<text x="220" y="{y - 1}" font-family="{SANS}" font-size="15.5" font-weight="800" fill="{BONE}">{esc(a)}</text>'
                     f'<text x="220" y="{y + 16}" font-family="{SANS}" font-size="12.5" fill="#E2D5B8">{esc(b)}</text>')
    sign = (f'<g class="sign"><path d="M300 0 L330 214 M700 0 L670 214" stroke="#3A2A1A" stroke-width="3"/>'
            f'{wood_plank(160, 210, 680, 200, "#6A4628", 5)}'
            f'<text x="500" y="242" text-anchor="middle" font-family="{SERIF}" font-size="16" font-weight="700" letter-spacing="3" fill="{GOLD}">WHY HIRE THIS SHINOBI</text>'
            f'{"".join(lines)}</g>')
    pet, pcss = petals(22, W, H, 4)
    css.append(pcss)
    body = f'''<defs><clipPath id="c"><rect width="{W}" height="{H}" rx="16"/></clipPath>
<linearGradient id="sk" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#7FB6D6"/><stop offset="1" stop-color="#D7ECF2"/></linearGradient>
<linearGradient id="road" x1="0" y1="{vy}" x2="0" y2="{H}" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#D9B894"/><stop offset="1" stop-color="#B98E66"/></linearGradient></defs>
<g clip-path="url(#c)"><rect width="{W}" height="{H}" fill="url(#sk)"/>{cloud(560, 70, 1.1)}{cloud(820, 110, .8)}{cloud(330, 40, .7)}
<g class="far">{mid}</g><g class="mid">{road}{fence}</g><g class="near">{shop}{banner}{sakura(80, 60, 140, 7)}{sakura(780, 70, 120, 8)}</g>
{sign}{pet}</g>{frame(W, H)}'''
    return svg(W, H, body, "".join(css), "Why hire me: " + "; ".join(f"{a} – {b}" for a, b in rows))


# =============================================================================
# FOREST — torii shrine gate (stats) and a lotus pond (footer)
# =============================================================================
FF_CSS = ".ff{animation:ff 4s ease-in-out infinite alternate}@keyframes ff{0%{transform:translate(0,0);opacity:.2}50%{opacity:1}100%{transform:translate(18px,-22px);opacity:.3}}"


def forest_gate():
    W, H = 1000, 330
    rnd = random.Random(21)
    css = [".ray{animation:ray 5s ease-in-out infinite alternate}@keyframes ray{from{opacity:.05}to{opacity:.22}}", FF_CSS]
    trunks = "".join(f'<rect x="{x}" y="0" width="{w}" height="{H}" fill="{c}"/>' for x, w, c in
                     [(40, 34, "#2B3A26"), (150, 22, "#33442C"), (230, 16, "#3A4C31"), (760, 18, "#3A4C31"), (840, 26, "#33442C"), (930, 40, "#2B3A26")])
    canopy = "".join(f'<circle cx="{rnd.uniform(-40, W + 40):.0f}" cy="{rnd.uniform(-30, 90):.0f}" r="{rnd.uniform(40, 90):.0f}" fill="{rnd.choice(["#4E8A3A", "#5E9E44", "#3F7A33", "#6DAE4E"])}" opacity=".95"/>' for _ in range(40))
    path = (f'<polygon points="470,200 530,200 700,{H} 300,{H}" fill="#6F7B66"/>'
            + "".join(f'<path d="M{470 - k * 15} {200 + k * 11} H{530 + k * 15}" stroke="#59644F" stroke-width="2"/>' for k in range(1, 12)))
    rays = "".join(f'<polygon class="ray" style="animation-delay:-{i * 1.3:.1f}s" points="{x},0 {x + 60},0 {x + 260},{H} {x + 160},{H}" fill="#F5F9D8"/>' for i, x in enumerate((180, 380, 560)))
    flies = "".join(f'<circle class="ff" style="animation-delay:-{rnd.uniform(0, 4):.1f}s" cx="{rnd.uniform(60, 940):.0f}" cy="{rnd.uniform(120, 300):.0f}" r="2.2" fill="#E9F59A"/>' for _ in range(22))
    plaque = (f'<rect x="440" y="82" width="120" height="40" fill="#1E1A17"/><rect x="446" y="88" width="108" height="28" fill="{PAPER}"/>'
              f'<text x="500" y="107" text-anchor="middle" font-family="{SERIF}" font-size="13" font-weight="700" fill="{INK}">GITHUB STATS</text>')
    body = f'''<defs><clipPath id="c"><rect width="{W}" height="{H}" rx="16"/></clipPath>
<linearGradient id="fg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#9CC48A"/><stop offset="1" stop-color="#3E6332"/></linearGradient></defs>
<g clip-path="url(#c)"><rect width="{W}" height="{H}" fill="url(#fg)"/>
<g opacity=".55">{''.join(f'<rect x="{x}" y="0" width="10" height="{H}" fill="#5C7A4C"/>' for x in range(300, 720, 60))}</g>
{path}{trunks}{canopy}{torii(500, 240, 230, 200)}{plaque}
<polygon points="0,{H} 0,230 300,{H}" fill="#3E6B30"/><polygon points="{W},{H} {W},220 700,{H}" fill="#3E6B30"/>
{stone_lantern(330, 300, 1.0, True)}{stone_lantern(670, 300, 1.0, True)}{rays}{flies}
<g transform="translate(860 300) scale(.9)">{ninja("stand", scarf_dir=-1)}</g>
<rect x="0" y="{H - 34}" width="{W}" height="34" fill="#0F1A12" opacity=".75"/>
{hanko(32, H - 17, 11, "05", -6, 10)}<text x="52" y="{H - 12}" font-family="{SANS}" font-size="15" font-weight="800" letter-spacing="2" fill="{BONE}">GITHUB STATS</text>
<text x="980" y="{H - 12}" text-anchor="end" font-family="{MONO}" font-size="11" fill="#CFE0B8">the forest of contributions</text></g>{frame(W, H)}'''
    return svg(W, H, body, "".join(css), "GitHub stats — the forest shrine")


def pond_footer():
    W, H = 1000, 260
    rnd = random.Random(31)
    css = [".rp{transform-box:fill-box;transform-origin:center;animation:rp 4s ease-out infinite}@keyframes rp{from{transform:scale(.2);opacity:.8}to{transform:scale(1.6);opacity:0}}", FF_CSS]
    leaves = "".join(f'<circle cx="{rnd.uniform(-40, W + 40):.0f}" cy="{rnd.uniform(-40, 40):.0f}" r="{rnd.uniform(30, 70):.0f}" fill="{rnd.choice(["#5E9E44", "#6DAE4E", "#4E8A3A", "#7CBF55"])}"/>' for _ in range(30))
    pads = "".join(f'<ellipse cx="{x}" cy="{y}" rx="{r}" ry="{r * .32:.0f}" fill="{rnd.choice(["#3F7A33", "#4E8A3A"])}"/><path d="M{x} {y} L{x + r * .8:.0f} {y - 2}" stroke="#2E5A26" stroke-width="2"/>' for x, y, r in ((180, 178, 30), (290, 196, 22), (640, 186, 34), (820, 174, 26), (900, 198, 20)))
    lotus = "".join(f'<path transform="rotate({a} 640 176)" d="M640 176 q-10 -16 0 -30 q10 14 0 30Z" fill="{SAKURA2 if a % 40 else "#F7C3D3"}"/>' for a in range(-60, 61, 20))
    ripples = "".join(f'<ellipse class="rp" style="animation-delay:-{i * 1.3:.1f}s" cx="{x}" cy="{y}" rx="40" ry="7" fill="none" stroke="#D8F0E0" stroke-opacity=".6"/>' for i, (x, y) in enumerate(((420, 186), (740, 196), (330, 200))))
    flies = "".join(f'<circle class="ff" style="animation-delay:-{rnd.uniform(0, 4):.1f}s" cx="{rnd.uniform(40, 960):.0f}" cy="{rnd.uniform(60, 150):.0f}" r="2" fill="#E9F59A"/>' for _ in range(16))
    body = f'''<defs><clipPath id="c"><rect width="{W}" height="{H}" rx="16"/></clipPath>
<linearGradient id="wt" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#5E7A4E"/><stop offset="1" stop-color="#2E4A32"/></linearGradient></defs>
<g clip-path="url(#c)"><rect width="{W}" height="{H}" fill="#9CC48A"/>
<rect y="150" width="{W}" height="110" fill="url(#wt)"/>
<path d="M0 150 Q250 140 500 152 T1000 148 V160 H0 Z" fill="#3E6B30"/>
{ripples}{pads}
<ellipse cx="230" cy="168" rx="70" ry="22" fill="#4E5C44"/><ellipse cx="220" cy="160" rx="60" ry="14" fill="{MOSS}"/>
{stone_lantern(230, 166, 1.0, True)}{lotus}<circle cx="640" cy="160" r="5" fill="#F2D06B"/>
{leaves}{flies}
<rect x="0" y="206" width="{W}" height="54" fill="#0F1A12" opacity=".8"/>
<text x="500" y="230" text-anchor="middle" font-family="{SERIF}" font-size="15" font-style="italic" fill="{BONE}">“Complexity is the enemy of reliability. Build simple, robust, and scalable systems.”</text>
<text x="500" y="249" text-anchor="middle" font-family="{MONO}" font-size="10.5" letter-spacing="2" fill="{GOLD}">MISSION COMPLETE · THANKS FOR VISITING THE VILLAGE</text></g>{frame(W, H)}'''
    return svg(W, H, body, "".join(css), "Complexity is the enemy of reliability. Build simple, robust, and scalable systems.")


# =============================================================================
# SMALL PIECES — wooden headers, ema plaques, route-map scroll
# =============================================================================
def header(num, title, sub):
    W, H = 1000, 96
    pet, pcss = petals(6, W, H, int(num))
    body = f'''<path d="M0 10 Q500 26 1000 10" stroke="#5A4026" stroke-width="6" fill="none"/>
<g class="sw"><path d="M330 18 L345 32 M670 18 L655 32" stroke="#8A6A3A" stroke-width="3"/>{wood_plank(250, 30, 500, 52, WOOD, int(num))}
{hanko(290, 56, 16, num, -8, 13)}
<text x="320" y="65" font-family="{SERIF}" font-size="25" font-weight="700" letter-spacing="3" fill="{BONE}">{esc(title)}</text>
<text x="734" y="63" text-anchor="end" font-family="{MONO}" font-size="11" fill="#E8D4AE">{esc(sub)}</text></g>{pet}'''
    css = pcss + ".sw{transform-origin:500px 10px;animation:swh 4s ease-in-out infinite alternate}@keyframes swh{from{transform:rotate(-.5deg)}to{transform:rotate(.5deg)}}"
    return svg(W, H, body, css, f"{num} {title}")


def ema_row():
    W, H = 1000, 236
    items = [("500+", "CONCURRENT", "WEBSOCKETS"), ("6", "MICROSERVICES", "ON KUBERNETES"), ("rustc", "CONTRIBUTOR", "RUST-LANG/RUST"), ("3 CRDs", "KOPF OPERATOR", "ROOTLESS BUILDS")]
    out = [f'<path d="M0 18 Q500 66 1000 18" stroke="{VERM}" stroke-width="4" fill="none"/>']
    css = []
    for i, (big, a, b) in enumerate(items):
        cx = 130 + i * 247
        t = cx / 1000
        top = (1 - t) ** 2 * 18 + 2 * (1 - t) * t * 66 + t * t * 18
        css.append(f".e{i}{{transform-origin:{cx}px {top:.0f}px;animation:em{i} {3 + i * .4:.1f}s ease-in-out infinite alternate}}@keyframes em{i}{{from{{transform:rotate(-2.5deg)}}to{{transform:rotate(2.5deg)}}}}")
        y0 = top + 16
        shape = pts((cx - 100, y0 + 30), (cx, y0), (cx + 100, y0 + 30), (cx + 100, y0 + 175), (cx - 100, y0 + 175))
        out.append(f'''<g class="e{i}"><path d="M{cx} {top:.0f} V{y0 + 14:.0f}" stroke="{VERM}" stroke-width="3"/>
<polygon points="{shape}" fill="#000" opacity=".35" transform="translate(5 6)"/><polygon points="{shape}" fill="#C79A63"/>
<polygon points="{shape}" fill="none" stroke="#6E4A28" stroke-width="3"/>
<path d="M{cx - 88} {y0 + 40:.0f} H{cx + 88}" stroke="#6E4A28" stroke-opacity=".4"/>
<circle cx="{cx}" cy="{y0 + 22:.0f}" r="5" fill="#6E4A28"/>
<text x="{cx}" y="{y0 + 92:.0f}" text-anchor="middle" font-family="{SERIF}" font-size="40" font-weight="700" fill="{VERM}">{esc(big)}</text>
<text x="{cx}" y="{y0 + 124:.0f}" text-anchor="middle" font-family="{SANS}" font-size="13" font-weight="800" letter-spacing="1.3" fill="{INK}">{esc(a)}</text>
<text x="{cx}" y="{y0 + 144:.0f}" text-anchor="middle" font-family="{SANS}" font-size="12" font-weight="700" letter-spacing="1" fill="#5A4026">{esc(b)}</text></g>''')
    return svg(W, H, "".join(out), "".join(css), "500+ concurrent WebSockets · 6 microservices on Kubernetes · rustc contributor · Kopf operator with 3 CRDs")


def about_scroll():
    W, H = 1000, 330
    y = 182
    st = [(150, None), (256, "up"), (366, "dn"), (476, "up"), (586, "dn"), (696, "up")]
    names = [("THAPAR · CSE", "start of the path"), ("Distributed Microservices", "& Async I/O"), ("Kubernetes Operators,", "Helm & GitOps"),
             ("High-Concurrency", "WebSockets & Pub/Sub"), ("BCNF Normalization &", "Atomic Transactions"), ("Deep Learning &", "Explainable ML")]
    jx, ux, uy, dy = 750, 790, 120, 246
    main = f"M{st[0][0]} {y} H{jx}"
    up = f"M{jx} {y} L{ux} {uy} H850"
    dn = f"M{jx} {y} L{ux} {dy} H850"

    def line(d, c, dash=""):
        return f'<path d="{d}" fill="none" stroke="{c}" stroke-width="7" stroke-linejoin="round" stroke-linecap="round" {dash} opacity=".9"/>'
    marks, labels = [], []
    for i, ((x, pos), (a, b)) in enumerate(zip(st, names)):
        marks.append(f'<circle cx="{x}" cy="{y}" r="{11 if i == 0 else 8}" fill="{PAPER}" stroke="{INK}" stroke-width="3.5"/>')
        if i == 0:
            labels.append(f'<text x="{x - 30}" y="{y + 38}" font-family="{SERIF}" font-size="16" font-weight="700" fill="{INK}">{a}</text>'
                          f'<text x="{x - 30}" y="{y + 56}" font-family="{HAND}" font-size="11" fill="#5A4026">{b}</text>'
                          f'<text x="{x - 30}" y="{y - 24}" font-family="{MONO}" font-size="10.5" font-weight="700" fill="{VERM}">◉ YOU ARE HERE</text>')
            continue
        ty = (y - 40, y - 23) if pos == "up" else (y + 34, y + 51)
        labels.append(f'<text x="{x}" y="{ty[0]}" text-anchor="middle" font-family="{SERIF}" font-size="13" font-weight="700" fill="{INK}">{esc(a)}</text>'
                      f'<text x="{x}" y="{ty[1]}" text-anchor="middle" font-family="{SERIF}" font-size="13" font-weight="700" fill="{INK}">{esc(b)}</text>')
    labels.append(f'<text x="862" y="{uy - 34}" text-anchor="end" font-family="{MONO}" font-size="10.5" font-weight="700" fill="{VERM}">NOW BUILDING</text>'
                  f'<text x="862" y="{uy - 16}" text-anchor="end" font-family="{SERIF}" font-size="15" font-weight="700" fill="{INK}">CapstoneConnect</text>'
                  f'<text x="862" y="{dy + 30}" text-anchor="end" font-family="{MONO}" font-size="10.5" font-weight="700" fill="{MOSS}">NOW LEARNING</text>'
                  f'<text x="862" y="{dy + 47}" text-anchor="end" font-family="{SERIF}" font-size="15" font-weight="700" fill="{INK}">Istio · eBPF</text>')
    marks.append(f'<path d="M850 {uy - 9} l8 9 l-8 9 l-8 -9Z" fill="{VERM}"/><path d="M850 {dy - 9} l8 9 l-8 9 l-8 -9Z" fill="{MOSS}"/>')

    def mover(path, delay):
        return (f'<g><g transform="scale(.3)">{ninja("leap", scarf_dir=-1)}</g>'
                f'<animateMotion dur="9s" begin="{delay}s" repeatCount="indefinite" path="{path}" keyPoints="0;1;1" keyTimes="0;.85;1" calcMode="linear"/></g>')
    inner = f'''<text x="150" y="54" font-family="{SERIF}" font-size="18" font-weight="700" letter-spacing="3" fill="{INK}">THE SHINOBI PATH</text>
<text x="858" y="54" text-anchor="end" font-family="{MONO}" font-size="11" fill="#5A4026">role: ML, Backend &amp; Cloud-Native Engineer</text>
<path d="M150 66 H850" stroke="{INK}" stroke-opacity=".3"/>
{line(up, VERM)}{line(dn, MOSS)}{line(main, INK, 'stroke-dasharray="14 7"')}
{''.join(marks)}{''.join(labels)}
{mover(main + f" L{ux} {uy} H850", 0)}{mover(main + f" L{ux} {dy} H850", -4.5)}
<text x="150" y="{H - 42}" font-family="{HAND}" font-size="11.5" fill="#5A4026" textLength="660" lengthAdjust="spacingAndGlyphs">fun_fact: "Resolved race conditions across 100+ simulated concurrent requests – and lived to tell the tale"</text>
{hanko(888, 52, 17, "道", -8, 17)}'''
    body, css = scroll_frame(W, H, 5, inner)
    return svg(W, H, body, css, "The shinobi path: Thapar CSE → microservices → Kubernetes operators → WebSockets → BCNF → explainable ML; now building CapstoneConnect, learning Istio and eBPF")


PROJECTS = [
    ("capstoneconnect", "CapstoneConnect", "REAL-TIME PLATFORM", "500+ WS", "github.com/krishkumarwork3-beep/capstone-connect", ["FastAPI", "Kubernetes", "Redis", "PostgreSQL", "WebSockets"], "CC", "A real-time platform that helps students find capstone teammates. A 6-service FastAPI backend on Kubernetes with bi-directional chat over WebSockets and Redis Pub/Sub, engineered to stay stable past 500 concurrent connections."),
    ("nimbus", "Nimbus", "K8S SELF-SERVICE PAAS", "3 CRDs", "github.com/krishkumarwork3-beep/nimbus", ["Python", "Kubernetes", "Kopf", "Kaniko"], "NB", "Ship apps to Kubernetes without writing raw YAML. A Python Kopf operator reconciles 3 CRDs, and Kaniko runs rootless in-cluster image builds."),
    ("secure-share", "Secure Share", "ENCRYPTED FILE SHARING", "RUST CORE", "github.com/krishkumarwork3-beep/secure-share", ["Rust", "TypeScript", "Async I/O", "Security"], "SS", "Async, low-latency binary file sharing with a Rust backend and a TypeScript client, using chunked transfer encoding and strict payload checks."),
    ("hospital", "Hospital Management", "HEALTHCARE PORTAL", "BCNF", "github.com/krishkumarwork3-beep/hospital-management-system", ["Flask", "MySQL", "SQLAlchemy"], "HM", "An 8-table BCNF MySQL schema where 7 stored procedures, 3 functions and 6 triggers keep appointment booking atomic. Built with Flask and SQLAlchemy."),
    ("turbofan-rul", "Turbofan RUL Prediction", "PREDICTIVE MAINTENANCE", "BiLSTM", "github.com/krishkumarwork3-beep/turbofan-rul-prediction", ["TensorFlow", "LSTM", "Gradio"], "RL", "Remaining-useful-life forecasts on NASA C-MAPSS using a BiLSTM with self-attention and Monte Carlo Dropout uncertainty, served on Gradio."),
    ("supply-chain", "Supply Chain Risk Intel", "ML CLASSIFICATION", "4 MODELS", "github.com/krishkumarwork3-beep/supply-chain-risk-intelligence", ["XGBoost", "scikit-learn", "SHAP", "Gradio"], "SC", "Predicts late, on-time, early and canceled deliveries on SMOTE-balanced data. XGBoost compared with Random Forest, KNN and Logistic Regression, explained with SHAP."),
]


if __name__ == "__main__":
    for f in os.listdir(OUT):
        if f.endswith(".svg"):
            os.remove(os.path.join(OUT, f))
    save("intro.svg", intro())
    save("ema.svg", ema_row())
    save("h-about.svg", header("01", "ABOUT ME", "the shinobi path"))
    save("h-stack.svg", header("02", "TECH STACK", "jutsu unlocked"))
    save("h-projects.svg", header("03", "PROJECTS", "village tour · missions"))
    save("h-why.svg", header("04", "WHY HIRE ME", "the tea-house board"))
    save("h-stats.svg", header("05", "GITHUB STATS", "the mission board"))
    save("about.svg", about_scroll())
    save("stack.svg", stack_scene())
    save("stack-scroll.svg", jutsu_scroll())
    save("village-tour.svg", village_tour())
    for i, (slug, name, tag, metric, link, tech, seal, desc) in enumerate(PROJECTS):
        save(f"scroll-{slug}.svg", project_scroll(name, tag, metric, link, tech, seal, i, desc, featured=(i == 0)))
    save("scroll-more.svg", more_scroll())
    save("why.svg", why_street())
    save("forest.svg", forest_gate())
    save("footer.svg", pond_footer())
    for f in sorted(os.listdir(OUT)):
        if f.endswith(".svg"):
            print(f"{os.path.getsize(os.path.join(OUT, f)) / 1024:6.1f} KB  {f}")
