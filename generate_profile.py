"""Generates every animated 3D SVG used by README.md into ./assets.

Theme: an original subway-runner world (tunnels, three running lanes, a station
platform, transit signage). All motion is pure CSS / SMIL inside the SVG, so the
files are small, load instantly through GitHub's image proxy and need no
external fonts or images.

    python generate_profile.py
"""
import os

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
os.makedirs(OUT, exist_ok=True)

# ---- palette: transit signage / tunnel concrete, no neon gradients ----------
NIGHT = "#111417"   # tunnel dark
SOOT = "#181C20"    # panels
PANEL = "#1F2429"
EDGE = "#2E353B"
LINE = "#3A4249"
STEEL = "#8A939A"
BONE = "#ECE4D2"    # signage cream
MUTED = "#A3A49C"
AMBER = "#E3A33B"   # signal amber
BRICK = "#C9553D"   # brick red
TEAL = "#3E8E84"    # old subway teal
SLATE = "#6E8FB5"   # slate blue
OLIVE = "#9AA351"

SANS = "'Segoe UI', 'Helvetica Neue', Helvetica, Arial, sans-serif"
COND = "'Arial Narrow', 'Roboto Condensed', 'Segoe UI', Helvetica, Arial, sans-serif"
MONO = "Consolas, 'SF Mono', Menlo, 'DejaVu Sans Mono', 'Courier New', monospace"

REDUCED = "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def save(name, svg):
    with open(os.path.join(OUT, name), "w", encoding="utf-8", newline="\n") as f:
        f.write(" ".join(l.strip() for l in svg.strip().splitlines()))


def svg(W, H, body, css="", title=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
            f'role="img" aria-label="{esc(title)}"><title>{esc(title)}</title>'
            f'<style>{css}{REDUCED}</style>{body}</svg>')


# ---- perspective helpers ----------------------------------------------------
# Anything drawn at depth z=1 becomes depth z when scaled by 1/z about the
# vanishing point, so one keyframe track moves whole 3D objects correctly.
def zline(z0, z1, steps=18, t0=0.0, t1=1.0, fin=.08, fout=0.0):
    pts = []
    for k in range(steps + 1):
        f = k / steps
        o = 1.0
        if fin and f < fin:
            o = f / fin
        if fout and f > 1 - fout:
            o = min(o, (1 - f) / fout)
        pts.append((t0 + (t1 - t0) * f, z0 + (z1 - z0) * f, o))
    return pts


def zanim(name, vp, pts, fog=3.0):
    vx, vy = vp
    frames = []
    for t, z, o in pts:
        s = 1 / z
        op = o * min(1.0, s * fog)
        frames.append(f"{t * 100:.2f}%{{transform:translate({vx}px,{vy}px) scale({s:.4f}) "
                      f"translate({-vx}px,{-vy}px);opacity:{op:.3f}}}")
    return f"@keyframes {name}{{{''.join(frames)}}}"


def toward(p, vp, f):
    """Point p (at depth 1) pushed back to depth f along its ray to the VP."""
    return (vp[0] + (p[0] - vp[0]) / f, vp[1] + (p[1] - vp[1]) / f)


def pts(*ps):
    return " ".join(f"{x:.1f},{y:.1f}" for x, y in ps)


def extruded(x, y, w, h, d=8, front=PANEL, side="#0C0E10", rx=10, stroke=EDGE):
    """Flat panel with a visible bottom/right thickness."""
    return (f'<rect x="{x + d}" y="{y + d}" width="{w}" height="{h}" rx="{rx}" fill="{side}"/>'
            f'<path d="M{x + rx} {y + h} L{x + d + rx} {y + h + d} M{x + w} {y + rx} L{x + w + d} {y + rx + d}" '
            f'stroke="#000" stroke-opacity=".35"/>'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{front}" stroke="{stroke}"/>')


def chip(x, y, label, color, size=11.5):
    w = len(label) * size * .6 + 22
    return (f'<rect x="{x:.0f}" y="{y}" width="{w:.0f}" height="25" rx="5" fill="{color}" fill-opacity=".13" '
            f'stroke="{color}" stroke-opacity=".55"/>'
            f'<text x="{x + w / 2:.0f}" y="{y + 17}" text-anchor="middle" font-family="{MONO}" font-size="{size}" '
            f'fill="{color}">{esc(label)}</text>'), w


def chips(x, y, labels, colors, gap=7, size=11.5):
    out = []
    for i, l in enumerate(labels):
        s, w = chip(x, y, l, colors[i % len(colors)], size)
        out.append(s)
        x += w + gap
    return "".join(out)


def bullet(cx, cy, r, label, fill, fg=NIGHT, size=None):
    size = size or r * .9
    return (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}"/>'
            f'<text x="{cx}" y="{cy + size * .36:.1f}" text-anchor="middle" font-family="{SANS}" '
            f'font-weight="800" font-size="{size:.1f}" fill="{fg}">{esc(label)}</text>')


def rails(vp, ybottom, yground, lanes, bed=62, gauge=40, steel_id="rs"):
    """Static lane beds + rails converging to the vanishing point."""
    vx, vy = vp
    k = (ybottom - vy) / (yground - vy)
    out = []
    for c in lanes:
        out.append(f'<polygon points="{pts((vx, vy), (vx + k * (c - bed), ybottom), (vx + k * (c + bed), ybottom))}" '
                   f'fill="#0B0D0F" opacity=".75"/>')
    for c in lanes:
        for g in (-gauge, gauge):
            xb = vx + k * (c + g)
            out.append(f'<polygon points="{pts((vx, vy), (xb - 2.6, ybottom), (xb + 2.6, ybottom))}" fill="url(#{steel_id})"/>')
    return "".join(out)


# =============================================================================
# HERO — sunny open-air runner track: catenary poles, street of buildings,
# coins, an oncoming train and an original developer runner seen from behind
# =============================================================================
def hero():
    import random
    rnd = random.Random(7)
    W, H = 1000, 440
    vx, vy = 500, 170
    VP = (vx, vy)
    GY = 128                  # ground offset below the VP at depth 1
    G = vy + GY
    lanes = (-185, 0, 185)
    N, T = 20, 4.0

    def P(X, Y, z):
        return (vx + X / z, vy + Y / z)

    css = [zanim("run", VP, zline(16, .42, 24, fin=.14), fog=7)]

    # ---- moving slots: ties, catenary poles, coins
    slots = []
    for i in range(N):
        ties = "".join(f'<rect x="{vx + c - 64}" y="{G}" width="128" height="10" rx="2" fill="#5E4330"/>'
                       f'<rect x="{vx + c - 64}" y="{G + 7}" width="128" height="3" fill="#3F2C1F"/>' for c in lanes)
        pole = ""
        if i % 4 == 0:
            for sgn in (-1, 1):
                px = vx + sgn * 330
                arm_end = vx + sgn * 100
                pole += (f'<rect x="{px - 8}" y="{vy - 215}" width="16" height="{G - vy + 219}" fill="#B4472F"/>'
                         f'<rect x="{px + (2 if sgn < 0 else -8)}" y="{vy - 215}" width="6" height="{G - vy + 219}" fill="#7E2F1F"/>'
                         f'<rect x="{min(px, arm_end)}" y="{vy - 168}" width="{abs(px - arm_end)}" height="9" fill="#B4472F"/>'
                         f'<rect x="{arm_end - 4}" y="{vy - 161}" width="8" height="16" rx="2" fill="#3A4249"/>'
                         f'<circle cx="{px}" cy="{vy - 120}" r="9" fill="#2A2F33"/>'
                         f'<circle cx="{px}" cy="{vy - 120}" r="5" fill="{["#7CC4A4", AMBER][(i // 4) % 2]}"/>')
        coin = ""
        if i % 5 != 4:
            lane = lanes[(i // 5) % 3]
            cx, cy = vx + lane, G - 44
            coin = (f'<ellipse cx="{cx}" cy="{G + 3}" rx="13" ry="4" fill="#000" opacity=".25"/>'
                    f'<g class="spin" style="transform-origin:{cx}px {cy}px"><circle cx="{cx}" cy="{cy}" r="16" fill="{AMBER}"/>'
                    f'<circle cx="{cx}" cy="{cy}" r="10.5" fill="none" stroke="#9A6418" stroke-width="2.5"/>'
                    f'<rect x="{cx - 3}" y="{cy - 12}" width="3.5" height="11" rx="1.7" fill="#FFF3D6" opacity=".85"/></g>')
        slots.append(f'<g class="z" style="animation-delay:-{i * T / N:.3f}s">{ties}{pole}{coin}</g>')

    # ---- static street of buildings on both sides (true perspective)
    pal = [("#C9653F", "#A9512F"), ("#D9A24A", "#B9842F"), ("#4F8F86", "#3B7068"),
           ("#E4D8BE", "#C7B999"), ("#6E8FB5", "#56739A"), ("#B8826A", "#966651")]
    build = []
    for sgn in (-1, 1):
        X = sgn * 440
        z = 0.5
        blocks = []
        while z < 14:
            zb = z * (1.24 + rnd.random() * .22)
            h = rnd.choice([170, 210, 250, 300, 340, 400])
            blocks.append((z, zb, h, rnd.choice(pal)))
            z = zb * 1.03
        for za, zb, h, (cf, cs) in reversed(blocks):
            Yt = GY - h
            Xo = X + sgn * 260
            fac = pts(P(X, Yt, za), P(X, Yt, zb), P(X, GY, zb), P(X, GY, za))
            front = pts(P(X, Yt, za), P(Xo, Yt, za), P(Xo, GY, za), P(X, GY, za))
            win = []
            rows = max(2, h // 62)
            for r in range(rows):
                y1 = Yt + 22 + r * 58
                y2 = y1 + 30
                if y2 > GY - 40:
                    break
                for k in range(3):
                    f1, f2 = .12 + k * .29, .12 + k * .29 + .17
                    z1, z2 = za + (zb - za) * f1, za + (zb - za) * f2
                    win.append(f'<polygon points="{pts(P(X, y1, z1), P(X, y1, z2), P(X, y2, z2), P(X, y2, z1))}" fill="#2E3A40" opacity=".85"/>')
            awn = pts(P(X, GY - 70, za), P(X, GY - 70, zb), P(X + -sgn * 26, GY - 56, zb), P(X + -sgn * 26, GY - 56, za))
            build.append(f'<polygon points="{front}" fill="{cs}"/><polygon points="{fac}" fill="{cf}"/>{"".join(win)}'
                         f'<polygon points="{awn}" fill="{["#ECE4D2", "#C9553D", "#3E8E84"][int(za * 10) % 3]}" opacity=".9"/>'
                         f'<path d="M{P(X, Yt, za)[0]:.1f} {P(X, Yt, za)[1]:.1f} L{P(X, Yt, zb)[0]:.1f} {P(X, Yt, zb)[1]:.1f}" stroke="#000" stroke-opacity=".18" stroke-width="2"/>')

    # ---- oncoming trains in the outer lanes
    def train(c, body, stripe, label, delay):
        x0, x1 = vx + c - 74, vx + c + 74
        top = G - 222
        ex = x1 if c < 0 else x0
        a, b = (ex, top + 16), (ex, G)
        a2, b2 = toward(a, VP, 2.6), toward(b, VP, 2.6)
        s1, s2 = toward((ex, G - 64), VP, 1.0), toward((ex, G - 64), VP, 2.6)
        s3, s4 = toward((ex, G - 50), VP, 2.6), toward((ex, G - 50), VP, 1.0)
        wins = "".join(f'<polygon points="{pts(toward((ex, top + 50), VP, f), toward((ex, top + 50), VP, f + .22), toward((ex, top + 100), VP, f + .22), toward((ex, top + 100), VP, f))}" fill="#25323A"/>'
                       for f in (1.12, 1.5, 1.95))
        side = (f'<polygon points="{pts(a, a2, b2, b)}" fill="{body}"/><polygon points="{pts(a, a2, b2, b)}" fill="#000" opacity=".16"/>'
                f'<polygon points="{pts(s1, s2, s3, s4)}" fill="{stripe}"/>{wins}')
        front = (f'<rect x="{x0}" y="{top}" width="148" height="{G - top}" rx="18" fill="{body}"/>'
                 f'<rect x="{x0 + 12}" y="{top + 12}" width="124" height="20" rx="3" fill="#0B0C0D"/>'
                 f'<text x="{vx + c}" y="{top + 26.5}" text-anchor="middle" font-family="{MONO}" font-size="11" font-weight="700" fill="{AMBER}">{esc(label)}</text>'
                 f'<rect x="{x0 + 14}" y="{top + 42}" width="120" height="66" rx="8" fill="#25323A"/>'
                 f'<path d="M{x0 + 22} {top + 104} L{x0 + 58} {top + 46}" stroke="#fff" stroke-opacity=".25" stroke-width="9"/>'
                 f'<rect x="{x0}" y="{G - 64}" width="148" height="14" fill="{stripe}"/>'
                 f'<circle cx="{x0 + 28}" cy="{G - 30}" r="10" fill="#FFF6DE"/><circle cx="{x1 - 28}" cy="{G - 30}" r="10" fill="#FFF6DE"/>'
                 f'<rect x="{x0 + 10}" y="{G - 12}" width="128" height="12" rx="3" fill="#2A2F33"/>')
        return f'<g class="train" style="animation-delay:{delay}s">{side}{front}</g>'

    css.append(zanim("trainrun", VP, zline(30, .5, 24, 0, .55, fin=.12, fout=.07) + [(.551, 30, 0), (1, 30, 0)], fog=8))

    # ---- original runner: ochre jacket, headphones, laptop backpack
    rx, ry = 500, 392
    runner = f'''<g class="jump"><ellipse class="shadow" cx="{rx}" cy="{ry + 2}" rx="30" ry="7" fill="#000" opacity=".28"/>
<g class="bob">
 <g class="legL"><rect x="{rx - 17}" y="{ry - 50}" width="14" height="44" rx="6" fill="#2B3440"/><rect x="{rx - 20}" y="{ry - 10}" width="20" height="11" rx="4" fill="#F2EEE4"/><rect x="{rx - 20}" y="{ry - 2}" width="20" height="3" rx="1.5" fill="{BRICK}"/></g>
 <g class="legR"><rect x="{rx + 3}" y="{ry - 50}" width="14" height="44" rx="6" fill="#2B3440"/><rect x="{rx}" y="{ry - 10}" width="20" height="11" rx="4" fill="#F2EEE4"/><rect x="{rx}" y="{ry - 2}" width="20" height="3" rx="1.5" fill="{BRICK}"/></g>
 <g class="armL"><rect x="{rx - 33}" y="{ry - 96}" width="11" height="40" rx="5.5" fill="#C98A33"/><circle cx="{rx - 27.5}" cy="{ry - 55}" r="5.5" fill="#B98060"/></g>
 <g class="armR"><rect x="{rx + 22}" y="{ry - 96}" width="11" height="40" rx="5.5" fill="#C98A33"/><circle cx="{rx + 27.5}" cy="{ry - 55}" r="5.5" fill="#B98060"/></g>
 <path d="M{rx - 26} {ry - 98} Q{rx} {ry - 104} {rx + 26} {ry - 98} L{rx + 20} {ry - 48} L{rx - 20} {ry - 48} Z" fill="#D9963A"/>
 <rect x="{rx - 20}" y="{ry - 52}" width="40" height="7" rx="3" fill="#B87B2B"/>
 <rect x="{rx - 16}" y="{ry - 94}" width="32" height="38" rx="7" fill="#34404A"/>
 <rect x="{rx - 12}" y="{ry - 76}" width="24" height="14" rx="3" fill="#2A333B"/>
 <text x="{rx}" y="{ry - 65}" text-anchor="middle" font-family="{MONO}" font-size="8" font-weight="700" fill="{AMBER}">&lt;/&gt;</text>
 <path d="M{rx - 14} {ry - 94} L{rx - 20} {ry - 99} M{rx + 14} {ry - 94} L{rx + 20} {ry - 99}" stroke="#2A333B" stroke-width="4"/>
 <rect x="{rx - 6}" y="{ry - 108}" width="12" height="9" fill="#B98060"/>
 <circle cx="{rx}" cy="{ry - 120}" r="15" fill="#2A211B"/>
 <path d="M{rx - 15} {ry - 121} A15 15 0 0 1 {rx + 15} {ry - 121}" fill="none" stroke="{TEAL}" stroke-width="3.5"/>
 <rect x="{rx - 19}" y="{ry - 126}" width="7" height="13" rx="3" fill="{TEAL}"/><rect x="{rx + 12}" y="{ry - 126}" width="7" height="13" rx="3" fill="{TEAL}"/>
</g></g>'''

    tick = ("OPEN TO INTERNSHIPS  ·  REMOTE / ON-SITE  ·  SDE · ML · DEVOPS  ·  NOW BUILDING: CAPSTONECONNECT  ·  "
            "rustc CONTRIBUTOR  ·  kkumar2_be24@thapar.edu  ·  ")
    L = len(tick) * 8.4
    hip = ry - 50
    css.append(f".tick{{animation:tick {L / 55:.1f}s linear infinite}}@keyframes tick{{to{{transform:translateX(-{L:.0f}px)}}}}"
               f".z{{animation:run {T}s linear infinite}}.train{{animation:trainrun 9s linear infinite}}"
               f".spin{{animation:spin 1s ease-in-out infinite}}@keyframes spin{{50%{{transform:scaleX(.15)}}}}"
               f".legL,.legR{{transform-origin:{rx}px {hip}px;animation:leg .44s ease-in-out infinite}}.legR{{animation-delay:-.22s}}"
               f"@keyframes leg{{0%,100%{{transform:scaleY(1)}}50%{{transform:translateY(-8px) scaleY(.72)}}}}"
               f".armL,.armR{{transform-origin:{rx}px {ry - 96}px;animation:arm .44s ease-in-out infinite}}.armL{{animation-delay:-.22s}}"
               f"@keyframes arm{{0%,100%{{transform:translateY(0)}}50%{{transform:translateY(-9px)}}}}"
               f".bob{{animation:bob .22s ease-in-out infinite alternate}}@keyframes bob{{to{{transform:translateY(-4px)}}}}"
               f".jump{{animation:jump 6s ease-in-out infinite}}"
               f"@keyframes jump{{0%,70%,86%,100%{{transform:translateY(0)}}78%{{transform:translateY(-46px)}}}}"
               f".shadow{{transform-origin:{rx}px {ry}px;animation:sh 6s ease-in-out infinite}}"
               f"@keyframes sh{{0%,70%,86%,100%{{transform:translateY(0) scale(1)}}78%{{transform:translateY(46px) scale(.6)}}}}"
               f".blink{{animation:blink 1.4s steps(2) infinite}}@keyframes blink{{50%{{opacity:.2}}}}")

    k = (H - vy) / GY
    wires = "".join(f'<path d="M{vx} {vy} L{vx + c * vy / 150:.0f} 0" stroke="#2A2F33" stroke-width="1.6"/>' for c in lanes) + \
        f'<path d="M{vx} {vy} L{vx - 330 * vy / 200:.0f} 0 M{vx} {vy} L{vx + 330 * vy / 200:.0f} 0" stroke="#2A2F33" stroke-width="1.2"/>'
    body = f'''
<defs>
 <clipPath id="c"><rect width="{W}" height="{H}" rx="16"/></clipPath>
 <clipPath id="tc"><rect x="112" y="398" width="{W - 112}" height="42"/></clipPath>
 <linearGradient id="sky" x1="0" y1="0" x2="0" y2="{vy}" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#7FA8B0"/><stop offset=".75" stop-color="#CFD6C4"/><stop offset="1" stop-color="#F1DDB2"/></linearGradient>
 <linearGradient id="ground" x1="0" y1="{vy}" x2="0" y2="{H}" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#D7C29C"/><stop offset="1" stop-color="#9D7F5B"/></linearGradient>
 <linearGradient id="rs" x1="0" y1="{vy}" x2="0" y2="{H}" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#A9B0B3" stop-opacity=".2"/><stop offset="1" stop-color="#E9ECEC"/></linearGradient>
 <radialGradient id="sun" cx="{vx}" cy="{vy - 6}" r="160" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#FFF4DA" stop-opacity=".95"/><stop offset="1" stop-color="#FFF4DA" stop-opacity="0"/></radialGradient>
</defs>
<g clip-path="url(#c)">
 <rect width="{W}" height="{vy + 2}" fill="url(#sky)"/>
 <circle cx="{vx}" cy="{vy - 6}" r="160" fill="url(#sun)"/>
 <path d="M{vx - 90} {vy} v-14 h16 v-8 h14 v12 h20 v-18 h12 v28 Z M{vx + 30} {vy} v-20 h18 v10 h22 v-16 h10 v26 Z" fill="#B9B7A2" opacity=".7"/>
 <rect y="{vy}" width="{W}" height="{H - vy}" fill="url(#ground)"/>
 {rails(VP, H, G, lanes, bed=70, gauge=42).replace('fill="#0B0D0F" opacity=".75"', 'fill="#8C7357" opacity=".55"')}
 {''.join(build)}
 {wires}
 {''.join(slots)}
 {train(-185, "#E6DECA", TEAL, "L1 · BACKEND", -1)}
 {train(185, "#4F8F86", "#ECE4D2", "L3 · ML", -5.5)}
 {runner}

 <!-- overhead gantry + station sign -->
 <rect x="0" y="0" width="{W}" height="16" fill="#3A4249"/><rect x="0" y="14" width="{W}" height="3" fill="#000" opacity=".25"/>
 <path d="M330 16 V34 M670 16 V34" stroke="#3A4249" stroke-width="4"/>
 <rect x="257" y="39" width="500" height="106" rx="7" fill="#000" opacity=".35"/>
 <rect x="250" y="32" width="500" height="106" rx="7" fill="#17302B" stroke="#0E1E1B" stroke-width="2"/>
 <rect x="250" y="32" width="125" height="5" fill="{AMBER}"/><rect x="375" y="32" width="125" height="5" fill="{BRICK}"/>
 <rect x="500" y="32" width="125" height="5" fill="#7CC4A4"/><rect x="625" y="32" width="125" height="5" fill="{SLATE}"/>
 {bullet(303, 87, 31, "KK", AMBER, size=24)}
 <text x="350" y="94" font-family="{COND}" font-size="46" font-weight="800" fill="{BONE}" textLength="370" lengthAdjust="spacingAndGlyphs">KRISH KUMAR</text>
 <text x="351" y="122" font-family="{SANS}" font-size="14.5" fill="#BFC7BC" textLength="370" lengthAdjust="spacingAndGlyphs">Machine Learning · Backend Systems · Cloud-Native Infra</text>

 <rect x="18" y="28" width="186" height="26" rx="13" fill="#111417" opacity=".85"/>
 <circle class="blink" cx="35" cy="41" r="4.5" fill="#7CC4A4"/>
 <text x="47" y="45.5" font-family="{MONO}" font-size="11" font-weight="700" letter-spacing="1.2" fill="{BONE}">SHIPPING ON K8S</text>
 <rect x="770" y="28" width="212" height="26" rx="13" fill="#111417" opacity=".85"/>
 <text x="876" y="45" text-anchor="middle" font-family="{MONO}" font-size="10.5" fill="{BONE}">CLIENT → GATEWAY → PODS → REDIS</text>

 <!-- LED ticker -->
 <rect x="0" y="398" width="{W}" height="42" fill="#08090A"/><rect x="0" y="398" width="{W}" height="2" fill="#2F363C"/>
 <rect x="0" y="400" width="112" height="40" fill="{AMBER}"/>
 <text x="56" y="425.5" text-anchor="middle" font-family="{SANS}" font-size="14" font-weight="800" letter-spacing="2" fill="{NIGHT}">NEXT ▸</text>
 <g clip-path="url(#tc)"><g class="tick">
  <text x="128" y="425" font-family="{MONO}" font-size="14" font-weight="700" fill="{AMBER}" xml:space="preserve" textLength="{L:.0f}" lengthAdjust="spacingAndGlyphs">{esc(tick)}</text>
  <text x="{128 + L:.0f}" y="425" font-family="{MONO}" font-size="14" font-weight="700" fill="{AMBER}" xml:space="preserve" textLength="{L:.0f}" lengthAdjust="spacingAndGlyphs">{esc(tick)}</text>
 </g></g>
</g>
<rect x=".75" y=".75" width="{W - 1.5}" height="{H - 1.5}" rx="15.5" fill="none" stroke="{EDGE}" stroke-width="1.5"/>'''
    return svg(W, H, body, "".join(css), "Krish Kumar — Machine Learning, Backend Systems, Cloud-Native Infra")


# =============================================================================
# HIGHLIGHTS — four extruded signal blocks
# =============================================================================
def highlights():
    W, H = 1000, 200
    items = [(AMBER, "500+", "CONCURRENT", "WEBSOCKETS", "stable under load"),
             (TEAL, "6", "MICROSERVICES", "ON KUBERNETES", "FastAPI · Redis Pub/Sub"),
             (BRICK, "rustc", "CONTRIBUTOR", "RUST-LANG/RUST", "merged upstream PR"),
             (SLATE, "3 CRDs", "KOPF OPERATOR", "ROOTLESS BUILDS", "Kaniko in-cluster")]
    bw, gap, x, y, h, d = 218, 22, 22, 46, 128, 14
    out, css = [], [".bob{animation:bob 3.2s ease-in-out infinite alternate}"
                    "@keyframes bob{to{transform:translateY(-6px)}}"
                    ".sweep{animation:sweep 6s ease-in-out infinite}"
                    "@keyframes sweep{0%,60%{transform:translateX(-120px)}100%{transform:translateX(330px)}}"]
    for i, (c, big, l1, l2, sub) in enumerate(items):
        top = pts((x, y), (x + d, y - d * .7), (x + bw + d, y - d * .7), (x + bw, y))
        side = pts((x + bw, y), (x + bw + d, y - d * .7), (x + bw + d, y + h - d * .7), (x + bw, y + h))
        out.append(f'''<ellipse cx="{x + bw / 2 + 8}" cy="{y + h + 14}" rx="{bw / 2}" ry="7" fill="#000" opacity=".45"/>
<g class="bob" style="animation-delay:-{i * .8:.1f}s">
<polygon points="{top}" fill="#2B3137"/><polygon points="{side}" fill="#0E1113"/>
<rect x="{x}" y="{y}" width="{bw}" height="{h}" fill="{PANEL}"/>
<clipPath id="k{i}"><rect x="{x}" y="{y}" width="{bw}" height="{h}"/></clipPath>
<g clip-path="url(#k{i})"><rect class="sweep" style="animation-delay:-{i * 1.5:.1f}s" x="{x}" y="{y - 20}" width="40" height="{h + 40}" fill="#fff" opacity=".05" transform="skewX(-20)"/></g>
<rect x="{x}" y="{y}" width="5" height="{h}" fill="{c}"/>
<text x="{x + 22}" y="{y + 54}" font-family="{SANS}" font-size="40" font-weight="800" fill="{c}">{esc(big)}</text>
<text x="{x + 22}" y="{y + 80}" font-family="{SANS}" font-size="13" font-weight="800" letter-spacing="1.3" fill="{BONE}">{esc(l1)}</text>
<text x="{x + 22}" y="{y + 97}" font-family="{SANS}" font-size="13" font-weight="800" letter-spacing="1.3" fill="{BONE}">{esc(l2)}</text>
<text x="{x + 22}" y="{y + 116}" font-family="{MONO}" font-size="11" fill="{MUTED}">{esc(sub)}</text>
</g>''')
        x += bw + gap
    return svg(W, H, "".join(out), "".join(css),
               "500+ concurrent WebSockets · 6 microservices on Kubernetes · rustc contributor · Kopf operator with 3 CRDs")


# =============================================================================
# SECTION HEADERS — hanging station signs on a track with a passing train light
# =============================================================================
def header(num, title, sub, color):
    W, H = 1000, 84
    css = (".pass{animation:pass 7s linear infinite}@keyframes pass{from{transform:translateX(-80px)}to{transform:translateX(1080px)}}"
           ".blink{animation:blink 1.4s steps(2) infinite}@keyframes blink{50%{opacity:.15}}")
    ties = "".join(f'<rect x="{x}" y="58" width="6" height="12" fill="#2A2F33"/>' for x in range(6, W, 22))
    body = f'''
{ties}<rect x="0" y="60" width="{W}" height="3" fill="#4B5257"/><rect x="0" y="66" width="{W}" height="3" fill="#4B5257"/>
<g class="pass"><rect x="0" y="57" width="70" height="15" rx="7" fill="{color}"/><circle cx="64" cy="64.5" r="3.5" fill="#FFF1CF"/>
<rect x="-160" y="62" width="160" height="5" fill="{color}" opacity=".18"/></g>
<path d="M330 0 V14 M670 0 V14" stroke="{STEEL}" stroke-width="3"/>
<rect x="246" y="18" width="520" height="48" rx="6" fill="#050607"/>
<rect x="240" y="12" width="520" height="48" rx="6" fill="#0D0F11" stroke="#2F363C"/>
<rect x="240" y="12" width="520" height="4" fill="{color}"/>
{bullet(274, 38, 17, num, color, size=14)}
<text x="302" y="45" font-family="{COND}" font-size="22" font-weight="800" letter-spacing="2.5" fill="{BONE}">{esc(title)}</text>
<text x="744" y="43" text-anchor="end" font-family="{MONO}" font-size="11" fill="{MUTED}">{esc(sub)} <tspan class="blink" fill="{color}">▸</tspan></text>'''
    return svg(W, H, body, css, f"{num} {title}")


# =============================================================================
# ABOUT — a transit route map of the "core line"
# =============================================================================
def about():
    W, H = 1000, 300
    y = 168
    st = [(84, None), (206, "up"), (336, "dn"), (466, "up"), (596, "dn"), (724, "up")]
    names = [("THAPAR · CSE", "start of the line"),
             ("Distributed Microservices", "& Async I/O"),
             ("Kubernetes Operators,", "Helm & GitOps"),
             ("High-Concurrency", "WebSockets & Pub/Sub"),
             ("BCNF Normalization &", "Atomic Transactions"),
             ("Deep Learning &", "Explainable ML")]
    jx, ux, uy, dy = 790, 860, 110, 230
    main = f"M{st[0][0]} {y} H{jx}"
    up = f"M{jx} {y} L{ux} {uy} H962"
    dn = f"M{jx} {y} L{ux} {dy} H962"

    def line(d, c):
        return (f'<path d="{d}" fill="none" stroke="#000" stroke-opacity=".22" stroke-width="12" stroke-linejoin="round" transform="translate(2 5)"/>'
                f'<path d="{d}" fill="none" stroke="{c}" stroke-width="11" stroke-linejoin="round" stroke-linecap="round"/>')

    marks, labels = [], []
    for i, ((x, pos), (a, b)) in enumerate(zip(st, names)):
        r = 12 if i == 0 else 8.5
        marks.append(f'<circle cx="{x + 1.5}" cy="{y + 4}" r="{r}" fill="#000" opacity=".2"/>'
                     f'<circle cx="{x}" cy="{y}" r="{r}" fill="#FFFDF7" stroke="{NIGHT}" stroke-width="3.5"/>')
        if i == 0:
            marks.append(f'<circle cx="{x}" cy="{y}" r="4" fill="{NIGHT}"/>')
            labels.append(f'<text x="{x - 22}" y="{y + 40}" font-family="{SANS}" font-size="15" font-weight="800" fill="{NIGHT}">{a}</text>'
                          f'<text x="{x - 22}" y="{y + 57}" font-family="{MONO}" font-size="11" fill="#5B5A52">{b}</text>'
                          f'<text x="{x - 22}" y="{y - 26}" font-family="{MONO}" font-size="10.5" font-weight="700" fill="{BRICK}">◉ YOU ARE HERE</text>')
            continue
        ty = (y - 42, y - 25) if pos == "up" else (y + 36, y + 53)
        labels.append(f'<text x="{x}" y="{ty[0]}" text-anchor="middle" font-family="{SANS}" font-size="13" font-weight="700" fill="{NIGHT}">{esc(a)}</text>'
                      f'<text x="{x}" y="{ty[1]}" text-anchor="middle" font-family="{SANS}" font-size="13" font-weight="700" fill="{NIGHT}">{esc(b)}</text>')
    for (tx, ty, c, k, v, ly) in ((962, uy, AMBER, "NOW BUILDING", "CapstoneConnect", -1), (962, dy, BRICK, "NOW LEARNING", "Istio · eBPF", 1)):
        marks.append(f'<rect x="{tx - 6}" y="{ty - 13}" width="12" height="26" rx="4" fill="#FFFDF7" stroke="{NIGHT}" stroke-width="3.5"/>')
        if ly < 0:
            labels.append(f'<text x="{tx + 8}" y="{ty - 38}" text-anchor="end" font-family="{MONO}" font-size="10.5" font-weight="700" fill="#8A5A12">{k}</text>'
                          f'<text x="{tx + 8}" y="{ty - 21}" text-anchor="end" font-family="{SANS}" font-size="15" font-weight="800" fill="{NIGHT}">{v}</text>')
        else:
            labels.append(f'<text x="{tx + 8}" y="{ty + 31}" text-anchor="end" font-family="{MONO}" font-size="10.5" font-weight="700" fill="#8E3A27">{k}</text>'
                          f'<text x="{tx + 8}" y="{ty + 48}" text-anchor="end" font-family="{SANS}" font-size="15" font-weight="800" fill="{NIGHT}">{v}</text>')

    def mover(path, dur, delay, c):
        return (f'<g><rect x="-17" y="-7.5" width="34" height="15" rx="7.5" fill="{NIGHT}"/>'
                f'<rect x="-11" y="-3.5" width="16" height="7" rx="2" fill="{c}"/><circle cx="13" cy="0" r="3" fill="#FFF1CF"/>'
                f'<animateMotion dur="{dur}s" begin="{delay}s" repeatCount="indefinite" rotate="auto" path="{path}" '
                f'keyPoints="0;1;1" keyTimes="0;.85;1" calcMode="linear"/></g>')

    body = f'''
<rect x="22" y="22" width="966" height="268" rx="10" fill="#A79F8B"/>
<rect x="14" y="14" width="966" height="268" rx="10" fill="{BONE}" stroke="#C9C0AA"/>
<path d="M14 54 H980" stroke="#D3CAB4"/>
<rect x="14" y="14" width="966" height="40" rx="10" fill="{NIGHT}"/><rect x="14" y="40" width="966" height="14" fill="{NIGHT}"/>
{bullet(40, 34, 12, "01", AMBER, size=10)}
<text x="60" y="39" font-family="{COND}" font-size="16" font-weight="800" letter-spacing="2" fill="{BONE}">CORE LINE · ROUTE MAP</text>
<text x="962" y="38.5" text-anchor="end" font-family="{MONO}" font-size="11" fill="{MUTED}">role: ML, Backend &amp; Cloud-Native Engineer</text>
{line(up, AMBER)}{line(dn, BRICK)}{line(main, TEAL)}
{''.join(marks)}{''.join(labels)}
{mover(main + f" L{ux} {uy} H962", 9, 0, AMBER)}
{mover(main + f" L{ux} {dy} H962", 9, -4.5, BRICK)}
<text x="34" y="270" font-family="{MONO}" font-size="11.5" fill="#5B5A52">fun_fact: "Resolved race conditions across 100+ simulated concurrent requests – and lived to tell the tale"</text>'''
    return svg(W, H, body, "", "Route map: Thapar CSE → microservices → Kubernetes operators → WebSockets → BCNF → explainable ML; now building CapstoneConnect, learning Istio and eBPF")


# =============================================================================
# TECH STACK — three running lanes, tech tokens rushing toward you
# =============================================================================
LANES = [
    ("LANE 1", "LANGUAGES & DATA", AMBER, ["Python", "Rust", "C++", "JavaScript", "TypeScript", "PostgreSQL", "MySQL", "SQLAlchemy"]),
    ("LANE 2", "BACKEND & INFRA", TEAL, ["FastAPI", "Flask", "Redis", "WebSockets", "Kubernetes", "Docker", "Helm", "ArgoCD", "GH Actions", "AWS"]),
    ("LANE 3", "ML & OBSERVABILITY", BRICK, ["TensorFlow", "scikit-learn", "XGBoost", "SHAP", "Gradio", "Prometheus", "Grafana", "Linux", "Git"]),
]


ABBR = {"Python": "Py", "Rust": "Rs", "C++": "C++", "JavaScript": "JS", "TypeScript": "TS", "PostgreSQL": "PG",
        "MySQL": "My", "SQLAlchemy": "SA", "FastAPI": "FA", "Flask": "Fl", "Redis": "Rd", "WebSockets": "WS",
        "Kubernetes": "K8s", "Docker": "Dk", "Helm": "Hm", "ArgoCD": "Ar", "GH Actions": "GA", "AWS": "AWS",
        "TensorFlow": "TF", "scikit-learn": "SK", "XGBoost": "XG", "SHAP": "SH", "Gradio": "Gr",
        "Prometheus": "Pr", "Grafana": "Gf", "Linux": "Lx", "Git": "Git"}


# =============================================================================
# TECH STACK — a dev desk on the platform: laptop + wall dashboards, with the
# stack orbiting around it as 3D tiles (three rings = three lines)
# =============================================================================
def stack_orbit():
    import math
    W, H = 1000, 530
    cx = 500
    rings = [(LANES[0], 300, 38, 112, 30), (LANES[1], 440, 58, 262, 40), (LANES[2], 400, 34, 404, 36)]
    css = [".bar{transform-box:fill-box;transform-origin:bottom;animation:bar 1.8s ease-in-out infinite alternate}"
           "@keyframes bar{from{transform:scaleY(.35)}}"
           ".blink{animation:blink 1.4s steps(2) infinite}@keyframes blink{50%{opacity:.2}}"
           ".spark{stroke-dasharray:420;animation:spark 4s linear infinite}@keyframes spark{from{stroke-dashoffset:420}to{stroke-dashoffset:0}}"]
    back, front = [], []
    for r, ((_, _, color, items), rx, ry, yc, period) in enumerate(rings):
        fb, ff = [], []
        steps = 36
        for k in range(steps + 1):
            th = 2 * math.pi * k / steps
            x, y = cx + rx * math.cos(th), yc + ry * math.sin(th)
            depth = (1 + math.sin(th)) / 2           # 1 = nearest
            s = .55 + .37 * depth
            infront = math.sin(th) > 1e-6 or (abs(math.sin(th)) < 1e-6 and False)
            ob = 0 if infront else .55 + .35 * depth
            of = 1 if infront else 0
            tr = f"transform:translate({x:.1f}px,{y:.1f}px) scale({s:.3f})"
            fb.append(f"{k * 100 / steps:.2f}%{{{tr};opacity:{ob:.2f}}}")
            ff.append(f"{k * 100 / steps:.2f}%{{{tr};opacity:{of:.2f}}}")
        css.append(f"@keyframes ob{r}{{{''.join(fb)}}}@keyframes of{r}{{{''.join(ff)}}}"
                   f".ob{r}{{animation:ob{r} {period}s linear infinite}}.of{r}{{animation:of{r} {period}s linear infinite}}")
        n = len(items)
        for i, name in enumerate(items):
            ab = ABBR.get(name, name[:2])
            fs = 21 if len(ab) <= 2 else 16
            lw = len(name) * 6.9 + 14
            tile = (f'<rect x="-27" y="-25" width="60" height="60" rx="13" fill="#000" opacity=".45"/>'
                    f'<rect x="-30" y="-30" width="60" height="60" rx="13" fill="{color}"/>'
                    f'<rect x="-30" y="-30" width="60" height="60" rx="13" fill="none" stroke="#fff" stroke-opacity=".35"/>'
                    f'<path d="M-22 -26 H18 Q26 -26 26 -18" fill="none" stroke="#fff" stroke-opacity=".45" stroke-width="3" stroke-linecap="round"/>'
                    f'<text x="0" y="{fs * .36:.1f}" text-anchor="middle" font-family="{SANS}" font-size="{fs}" font-weight="800" fill="{NIGHT}">{esc(ab)}</text>'
                    f'<rect x="{-lw / 2:.1f}" y="35" width="{lw:.1f}" height="19" rx="9.5" fill="#0B0D0F" opacity=".9"/>'
                    f'<text x="0" y="48.5" text-anchor="middle" font-family="{MONO}" font-size="11.5" font-weight="700" fill="{BONE}">{esc(name)}</text>')
            d = f"animation-delay:-{period * i / n:.2f}s"
            back.append((r, f'<g class="ob{r}" style="{d}">{tile}</g>'))
            front.append((r, f'<g class="of{r}" style="{d}">{tile}</g>'))
    back_s = "".join(t for r, t in sorted(back, key=lambda a: -a[0]))
    front_s = "".join(t for r, t in sorted(front, key=lambda a: a[0]))

    def screen(pts_, bars_x, seed):
        import random
        rnd = random.Random(seed)
        xs = [p[0] for p in pts_]
        ys = [p[1] for p in pts_]
        x0, y0, x1, y1 = min(xs), min(ys), max(xs), max(ys)
        line = " ".join(f"{x0 + 16 + i * (x1 - x0 - 32) / 23:.0f},{y0 + 40 + rnd.random() * 36:.0f}" for i in range(24))
        bars = "".join(f'<rect class="bar" style="animation-delay:-{rnd.random() * 2:.2f}s" x="{bars_x + i * 11}" y="{y1 - 20 - (h := rnd.randint(12, 46))}" width="7" height="{h}" fill="{[TEAL, AMBER, SLATE][i % 3]}"/>' for i in range(10))
        return (f'<polygon points="{pts(*pts_)}" fill="#0E1418" stroke="#2C3A40" stroke-width="3"/>'
                f'<polyline class="spark" points="{line}" fill="none" stroke="{AMBER}" stroke-width="2"/>{bars}')

    laptop = f'''
<ellipse cx="500" cy="372" rx="175" ry="30" fill="#000" opacity=".35"/>
<polygon points="380,338 620,338 664,378 336,378" fill="#9EA4A7"/>
<polygon points="336,378 664,378 664,384 336,384" fill="#6E7477"/>
<polygon points="392,342 608,342 638,368 362,368" fill="#2B3034"/>
{''.join(f'<path d="M{392 - j * 7.5:.1f} {342 + j * 6.5:.1f} H{608 + j * 7.5:.1f}" stroke="#3E4549" stroke-width="1"/>' for j in range(1, 4))}
<polygon points="470,370 530,370 534,376 466,376" fill="#848A8D"/>
<polygon points="392,196 608,196 618,338 382,338" fill="#1B1F22"/>
<polygon points="400,204 600,204 609,330 391,330" fill="#0F1417"/>
<rect x="408" y="212" width="86" height="54" rx="3" fill="#18232A"/>
<polyline class="spark" points="414,252 428,244 440,248 452,232 466,238 478,222 490,228" fill="none" stroke="{AMBER}" stroke-width="2"/>
<rect x="502" y="212" width="98" height="54" rx="3" fill="#18232A"/>
<circle cx="530" cy="239" r="18" fill="{TEAL}"/><path d="M530 239 L530 221 A18 18 0 0 1 547 245 Z" fill="{AMBER}"/><path d="M530 239 L547 245 A18 18 0 0 1 520 255 Z" fill="{BRICK}"/>
{''.join(f'<rect x="558" y="{220 + j * 10}" width="{34 - j * 6}" height="5" rx="2" fill="{[BONE, MUTED, STEEL, MUTED][j]}" opacity=".7"/>' for j in range(4))}
<rect x="404" y="272" width="200" height="52" rx="3" fill="#18232A"/>
{''.join(f'<rect class="bar" style="animation-delay:-{j * .3:.1f}s" x="{414 + j * 15}" y="{318 - (h := [18, 30, 24, 38, 28, 40, 22, 34, 26, 36, 20, 30][j])}" width="9" height="{h}" fill="{[TEAL, AMBER, SLATE][j % 3]}"/>' for j in range(12))}
<circle cx="500" cy="200" r="1.6" fill="#555"/>'''

    desk = f'''
<polygon points="120,330 880,330 1000,480 0,480" fill="#2A2622"/>
<polygon points="120,330 880,330 884,336 116,336" fill="#3A342E"/>
<polygon points="210,380 470,368 500,430 190,446" fill="#D7DEE2" opacity=".92"/>
<polygon points="210,380 470,368 500,430 190,446" fill="none" stroke="#9FB3C0" stroke-width=".8"/>
{''.join(f'<path d="M{225 + j * 26} {380 - j * 1.2:.0f} L{210 + j * 28} {444 - j * 1.3:.0f}" stroke="#9FB3C0" stroke-width=".6"/>' for j in range(10))}
<rect x="250" y="392" width="120" height="30" fill="none" stroke="#6E8FB5" stroke-width="1.2" transform="rotate(-3 300 400)"/>
<polygon points="640,372 704,366 712,404 646,410" fill="#E3B24E"/><polygon points="700,388 760,384 764,416 702,420" fill="#E4D8BE"/>
<polygon points="742,352 900,346 930,372 760,380" fill="#1B1F22"/><circle cx="890" cy="364" r="4" fill="{AMBER}" opacity=".6"/>'''

    walls = f'''
<rect width="{W}" height="{H}" fill="#121619"/>
{''.join(f'<path d="M0 {y} H{W}" stroke="#1A1F23"/>' for y in range(20, 330, 22))}
<rect x="0" y="16" width="{W}" height="8" fill="#0C0F11"/>
<rect x="0" y="16" width="250" height="4" fill="{AMBER}"/><rect x="250" y="16" width="250" height="4" fill="{BRICK}"/>
<rect x="500" y="16" width="250" height="4" fill="{TEAL}"/><rect x="750" y="16" width="250" height="4" fill="{SLATE}"/>
{screen([(40, 60), (330, 76), (330, 238), (40, 262)], 120, 3)}
{screen([(670, 76), (960, 60), (960, 262), (670, 238)], 760, 5)}
<text x="58" y="88" font-family="{MONO}" font-size="11" fill="{MUTED}">p99 latency · ws</text>
<text x="688" y="100" font-family="{MONO}" font-size="11" fill="{MUTED}">pods · requests/s</text>'''

    legend = []
    x = 210
    for _, title, color, _ in LANES:
        w = len(title) * 7.4 + 34
        legend.append(f'<rect x="{x}" y="494" width="{w:.0f}" height="24" rx="12" fill="#0B0D0F" stroke="{color}" stroke-opacity=".7"/>'
                      f'<circle cx="{x + 14}" cy="506" r="5" fill="{color}"/>'
                      f'<text x="{x + 25}" y="510.5" font-family="{MONO}" font-size="11.5" font-weight="700" fill="{BONE}">{esc(title)}</text>')
        x += w + 12
    body = f'''<defs><clipPath id="c"><rect width="{W}" height="{H}" rx="16"/></clipPath></defs>
<g clip-path="url(#c)">{walls}<g transform="translate(0 50)">{desk}</g>{back_s}<g transform="translate(0 50)">{laptop}</g>{front_s}{''.join(legend)}</g>
<rect x=".75" y=".75" width="{W - 1.5}" height="{H - 1.5}" rx="15.5" fill="none" stroke="{EDGE}" stroke-width="1.5"/>'''
    return svg(W, H, body, "".join(css), "Tech stack orbiting a laptop: " + "; ".join(f"{t}: {', '.join(i)}" for _, t, _, i in LANES))


def stack_board():
    rows = [("L1", AMBER, "Languages", "Python · Rust · C++ · JavaScript · TypeScript", "ON TIME"),
            ("L1", AMBER, "Data", "PostgreSQL · MySQL · SQLAlchemy · Redis", "ON TIME"),
            ("L2", TEAL, "Backend", "FastAPI · Flask · WebSockets · Async I/O", "BOARDING"),
            ("L2", TEAL, "Infra", "Kubernetes · Docker · Helm · ArgoCD · GitHub Actions · AWS", "BOARDING"),
            ("L3", BRICK, "Machine Learning", "TensorFlow · scikit-learn · XGBoost · SHAP · Gradio", "ON TIME"),
            ("L3", BRICK, "Observability", "Prometheus · Grafana · Linux · Git", "ON TIME")]
    W, rh, top = 1000, 38, 96
    H = top + rh * len(rows) + 30
    css = (".blink{animation:blink 1.2s steps(2) infinite}@keyframes blink{50%{opacity:.25}}"
           ".glass{animation:glass 8s ease-in-out infinite}@keyframes glass{0%,70%{transform:translateX(-300px)}100%{transform:translateX(1200px)}}")
    r = []
    for i, (ln, c, dest, via, status) in enumerate(rows):
        y = top + i * rh
        sc = AMBER if status == "BOARDING" else "#7CC4A4"
        cls = ' class="blink"' if status == "BOARDING" else ""
        r.append(f'<rect x="30" y="{y}" width="932" height="{rh}" fill="#fff" opacity="{.025 if i % 2 else 0}"/>'
                 f'{bullet(58, y + rh / 2, 12, ln, c, size=10.5)}'
                 f'<text x="86" y="{y + 24}" font-family="{SANS}" font-size="15" font-weight="700" fill="{BONE}">{dest}</text>'
                 f'<text x="262" y="{y + 24}" font-family="{MONO}" font-size="13" fill="{AMBER}">{esc(via)}</text>'
                 f'<text{cls} x="944" y="{y + 24}" text-anchor="end" font-family="{MONO}" font-size="12.5" font-weight="700" fill="{sc}">{status}</text>')
    body = f'''
<defs><clipPath id="gl"><rect x="18" y="18" width="956" height="{H - 46}" rx="6"/></clipPath>
<linearGradient id="sh" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".07"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient></defs>
<path d="M300 0 V10 M700 0 V10" stroke="{STEEL}" stroke-width="3"/>
<rect x="18" y="18" width="972" height="{H - 28}" rx="10" fill="#050607"/>
<rect x="8" y="8" width="972" height="{H - 28}" rx="10" fill="#2A3036"/>
<rect x="18" y="18" width="952" height="{H - 48}" rx="6" fill="#0A0C0D"/>
<text x="34" y="52" font-family="{COND}" font-size="22" font-weight="800" letter-spacing="3" fill="{AMBER}">DEPARTURES</text>
<text x="196" y="51" font-family="{MONO}" font-size="12" fill="{MUTED}">tech stack · all lines</text>
<circle class="blink" cx="884" cy="46" r="4.5" fill="#7CC4A4"/>
<text x="944" y="51" text-anchor="end" font-family="{MONO}" font-size="12" font-weight="700" fill="{BONE}">LIVE</text>
<path d="M30 66 H962" stroke="#2A3036"/>
<text x="46" y="85" font-family="{MONO}" font-size="10.5" letter-spacing="1.5" fill="#6D716E">LINE</text>
<text x="86" y="85" font-family="{MONO}" font-size="10.5" letter-spacing="1.5" fill="#6D716E">DESTINATION</text>
<text x="262" y="85" font-family="{MONO}" font-size="10.5" letter-spacing="1.5" fill="#6D716E">CALLING AT</text>
<text x="944" y="85" text-anchor="end" font-family="{MONO}" font-size="10.5" letter-spacing="1.5" fill="#6D716E">STATUS</text>
{''.join(r)}
<g clip-path="url(#gl)"><rect class="glass" x="0" y="0" width="220" height="{H}" fill="url(#sh)" transform="skewX(-25)"/></g>'''
    return svg(W, H, body, css, "Departures board — " + "; ".join(f"{d}: {v}" for _, _, d, v, _ in rows))


# =============================================================================
# PROJECTS — a stainless train pulls into the platform, one car per project
# =============================================================================
PROJECTS = [
    ("CapstoneConnect", "REAL-TIME PLATFORM", "500+ WS", "FastAPI · K8s · Redis · WebSockets", AMBER),
    ("Nimbus", "K8S SELF-SERVICE PAAS", "3 CRDs", "Python · Kopf · Kaniko", TEAL),
    ("Secure Share", "ENCRYPTED SHARING", "RUST CORE", "Rust · TypeScript · Async I/O", BRICK),
    ("Hospital Management", "HEALTHCARE PORTAL", "BCNF", "Flask · MySQL · SQLAlchemy", OLIVE),
    ("Turbofan RUL", "PREDICTIVE MAINT.", "BiLSTM", "TensorFlow · LSTM · Gradio", SLATE),
    ("Supply Chain Risk", "ML CLASSIFICATION", "4 MODELS", "XGBoost · SHAP · Gradio", AMBER),
]


def projects_train():
    W, H = 1000, 340
    cw, cg, top, bh = 300, 12, 92, 156
    pitch = cw + cg
    dz = (9, -11)    # oblique depth for the roof

    def person(x, y, s=1):
        return (f'<circle cx="{x}" cy="{y}" r="{7 * s}" fill="#2C3439"/>'
                f'<path d="M{x - 13 * s} {y + 26 * s} Q{x - 12 * s} {y + 9 * s} {x} {y + 9 * s} Q{x + 12 * s} {y + 9 * s} {x + 13 * s} {y + 26 * s} Z" fill="#2C3439"/>')

    cars = []
    for i, (name, tag, metric, tech, color) in enumerate(PROJECTS):
        x = i * pitch
        roof = pts((x, top), (x + dz[0], top + dz[1]), (x + cw + dz[0], top + dz[1]), (x + cw, top))
        wins = []
        for w in range(3):
            wx = x + 18 + w * 92
            ppl = person(wx + 26, 146, .9) + (person(wx + 58, 150, .8) if (i + w) % 2 == 0 else "")
            wins.append(f'<rect x="{wx}" y="128" width="80" height="44" rx="5" fill="#161B1F"/>'
                        f'<clipPath id="w{i}{w}"><rect x="{wx}" y="128" width="80" height="44" rx="5"/></clipPath>'
                        f'<g clip-path="url(#w{i}{w})"><rect x="{wx}" y="128" width="80" height="44" fill="{color}" opacity=".10"/>{ppl}'
                        f'<path d="M{wx + 6} 176 L{wx + 38} 124" stroke="#fff" stroke-opacity=".10" stroke-width="10"/></g>')
        nose = ""
        if i == 0:
            nose = (f'<path d="M{x} {top} L{x - 34} {top + 26} L{x - 40} {top + bh - 8} Q{x - 40} {top + bh} {x - 30} {top + bh} H{x} Z" fill="url(#steel)"/>'
                    f'<path d="M{x - 6} {top + 8} L{x - 30} {top + 28} L{x - 33} {top + 70} H{x - 6} Z" fill="#161B1F"/>'
                    f'<circle cx="{x - 26}" cy="{top + bh - 26}" r="6" fill="#FFF1CF"/><circle cx="{x - 26}" cy="{top + bh - 26}" r="16" fill="{AMBER}" opacity=".3"/>'
                    f'<path d="M{x} {top} L{x - 34} {top + 26} L{x - 34 + dz[0]} {top + 26 + dz[1]} L{x + dz[0]} {top + dz[1]} Z" fill="#9AA0A3"/>')
        coupler = "" if i == len(PROJECTS) - 1 else f'<rect x="{x + cw}" y="{top + 14}" width="{cg}" height="{bh - 30}" fill="#0E1012"/>'
        cars.append(f'''{nose}<polygon points="{roof}" fill="#B9BEC1"/>
<rect x="{x}" y="{top}" width="{cw}" height="{bh}" rx="4" fill="url(#steel)"/>
<path d="M{x + 100} {top + 4} V{top + bh - 4} M{x + 200} {top + 4} V{top + bh - 4}" stroke="#8D9396" stroke-opacity=".5"/>
<rect x="{x + 14}" y="{top + 9}" width="{cw - 28}" height="22" rx="3" fill="#0A0B0C"/>
<text x="{x + 24}" y="{top + 24.5}" font-family="{MONO}" font-size="11.5" font-weight="700" fill="{AMBER}">{i + 1:02d} ▸ {esc(tag)}</text>
<text x="{x + cw - 24}" y="{top + 24.5}" text-anchor="end" font-family="{MONO}" font-size="11.5" font-weight="700" fill="{color}">{esc(metric)}</text>
{''.join(wins)}
<rect x="{x}" y="{top + 88}" width="{cw}" height="9" fill="{color}"/>
<text x="{x + 18}" y="{top + 124}" font-family="{SANS}" font-size="21" font-weight="800" fill="#15181B">{esc(name)}</text>
<text x="{x + 18}" y="{top + 143}" font-family="{MONO}" font-size="11" fill="#3F4447">{esc(tech)}</text>
<rect x="{x + 34}" y="{top + bh}" width="84" height="14" rx="3" fill="#0E1012"/><rect x="{x + cw - 118}" y="{top + bh}" width="84" height="14" rx="3" fill="#0E1012"/>
<circle cx="{x + 52}" cy="{top + bh + 14}" r="8" fill="#2B3034"/><circle cx="{x + 100}" cy="{top + bh + 14}" r="8" fill="#2B3034"/>
<circle cx="{x + cw - 100}" cy="{top + bh + 14}" r="8" fill="#2B3034"/><circle cx="{x + cw - 52}" cy="{top + bh + 14}" r="8" fill="#2B3034"/>
{coupler}''')

    stop1, stop2, end = 46, 46 - 3 * pitch, -(len(PROJECTS) * pitch + 80)
    css = (f".train{{animation:arrive 13s infinite;animation-delay:-.9s}}"
           f"@keyframes arrive{{0%{{transform:translateX(1060px);animation-timing-function:cubic-bezier(.15,.6,.25,1)}}"
           f"12%{{transform:translateX({stop1}px)}}"
           f"42%{{transform:translateX({stop1}px);animation-timing-function:cubic-bezier(.55,0,.35,1)}}"
           f"50%{{transform:translateX({stop2}px)}}"
           f"82%{{transform:translateX({stop2}px);animation-timing-function:cubic-bezier(.6,0,.9,.5)}}"
           f"92%,100%{{transform:translateX({end}px)}}}}"
           ".lamp{animation:lamp 4s ease-in-out infinite alternate}@keyframes lamp{to{opacity:.6}}")
    tubes = "".join(f'<rect class="lamp" style="animation-delay:-{i * .7:.1f}s" x="{x}" y="58" width="120" height="6" rx="3" fill="#F3E9D2"/>'
                    f'<rect x="{x - 10}" y="52" width="140" height="18" rx="9" fill="#F3E9D2" opacity=".06"/>' for i, x in enumerate(range(40, W, 190)))
    tiles = "".join(f'<path d="M0 {y} H{W}" stroke="#20262A"/>' for y in range(80, 260, 18))
    body = f'''
<defs>
 <clipPath id="c"><rect width="{W}" height="{H}" rx="16"/></clipPath>
 <linearGradient id="steel" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#DADDDE"/><stop offset=".55" stop-color="#C3C8CA"/><stop offset="1" stop-color="#9EA4A7"/></linearGradient>
 <pattern id="dots" width="8" height="8" patternUnits="userSpaceOnUse"><circle cx="4" cy="4" r="1.6" fill="#8A5A12"/></pattern>
</defs>
<g clip-path="url(#c)">
<rect width="{W}" height="{H}" fill="#16191C"/>
{tiles}
<rect x="0" y="0" width="{W}" height="44" fill="#0C0E10"/>
<text x="24" y="28" font-family="{COND}" font-size="16" font-weight="800" letter-spacing="2.5" fill="{BONE}">ARRIVALS · PLATFORM 3</text>
<text x="976" y="27" text-anchor="end" font-family="{MONO}" font-size="11.5" fill="{MUTED}">6 projects on this service · stand behind the yellow line</text>
{tubes}
<rect x="0" y="262" width="{W}" height="30" fill="#0B0C0D"/>
<rect x="0" y="270" width="{W}" height="3" fill="#4B5257"/><rect x="0" y="280" width="{W}" height="3" fill="#4B5257"/>
<g class="train">{''.join(cars)}</g>
<polygon points="0,288 {W},288 {W},{H} 0,{H}" fill="#2A2825"/>
<rect x="0" y="286" width="{W}" height="4" fill="#3C3934"/>
<rect x="0" y="292" width="{W}" height="16" fill="{AMBER}"/><rect x="0" y="292" width="{W}" height="16" fill="url(#dots)" opacity=".5"/>
<path d="M0 330 H{W}" stroke="#34312C"/>
</g>
<rect x=".75" y=".75" width="{W - 1.5}" height="{H - 1.5}" rx="15.5" fill="none" stroke="{EDGE}" stroke-width="1.5"/>'''
    return svg(W, H, body, css, "Project train: " + ", ".join(p[0] for p in PROJECTS))


# =============================================================================
# FEATURED — CapstoneConnect with its architecture on a glowing isometric table
# =============================================================================
def featured():
    W, H = 1000, 350
    u, ox, oy = 32, 724, 78

    def iso(i, j, h=0):
        return (ox + (i - j) * u * .866, oy + (i + j) * u * .5 - h)

    def block(i, j, s, h, top_c, *_):
        A, B, C, D = iso(i, j, h), iso(i + s, j, h), iso(i + s, j + s, h), iso(i, j + s, h)
        b0, c0, d0 = iso(i + s, j), iso(i + s, j + s), iso(i, j + s)
        return (f'<polygon points="{pts(D, C, c0, d0)}" fill="#14181B"/>'
                f'<polygon points="{pts(B, C, c0, b0)}" fill="#0C0F11"/>'
                f'<polygon points="{pts(A, B, C, D)}" fill="{top_c}"/>'
                f'<path d="M{D[0]:.1f} {D[1]:.1f} L{A[0]:.1f} {A[1]:.1f} L{B[0]:.1f} {B[1]:.1f}" stroke="#fff" stroke-opacity=".35" fill="none"/>')

    def tag(i, j, s, h, c, label, dx=0, dy=-26):
        x, y = iso(i + s / 2, j + s / 2, h)
        lw = len(label) * 6.6 + 16
        x += dx
        y += dy
        return (f'<path d="M{x - dx:.1f} {y - dy - 2:.1f} L{x:.1f} {y + 6:.1f}" stroke="{c}" stroke-opacity=".7"/>'
                f'<rect x="{x - lw / 2:.1f}" y="{y - 12:.1f}" width="{lw:.1f}" height="19" rx="3" fill="#0A0C0D" stroke="{c}" stroke-opacity=".6"/>'
                f'<text x="{x:.1f}" y="{y + 1.5:.1f}" text-anchor="middle" font-family="{MONO}" font-size="11" fill="{BONE}">{esc(label)}</text>')

    def mid(i, j, s, *_):
        return iso(i + s / 2, j + s / 2)

    POD = "#D8D0BD"
    blocks = {
        "client": (0.0, 2.2, 1.0, 14, SLATE),
        "gw": (1.6, 2.2, 1.0, 26, TEAL),
        "redis": (6.3, 1.0, 1.0, 30, BRICK),
        "pg": (6.3, 3.6, 1.0, 30, SLATE),
    }
    for a_, i in enumerate((3.3, 4.6)):
        for b_, j in enumerate((0.5, 2.2, 3.9)):
            blocks[f"pod{a_}{b_}"] = (i, j, .95, 16, POD)
    tags = [(blocks["client"], "WS client", -30, 34), (blocks["gw"], "API gateway", 0, -30),
            (blocks["pod00"], "6 FastAPI pods", 0, -30), (blocks["redis"], "Redis pub/sub", 46, -30),
            (blocks["pg"], "PostgreSQL", 30, 40)]
    flows = [("client", "gw"), ("gw", "pod00"), ("gw", "pod01"), ("gw", "pod02"),
             ("pod10", "redis"), ("pod11", "redis"), ("pod11", "pg"), ("pod12", "pg")]
    fl = []
    for a, b in flows:
        p, q = mid(*blocks[a]), mid(*blocks[b])
        fl.append(f'<path class="flow" d="M{p[0]:.1f} {p[1]:.1f} L{q[0]:.1f} {q[1]:.1f}" stroke="{AMBER}" stroke-width="2.2" fill="none"/>')
    order = sorted(blocks.values(), key=lambda b: b[0] + b[1])
    blk = "".join(block(*b) for b in order) + "".join(tag(*b[:5], *t) for b, *t in tags)
    # slab
    s0, s1 = -0.5, 7.8
    sj0, sj1 = -0.4, 5.3
    A, B, C, D = iso(s0, sj0), iso(s1, sj0), iso(s1, sj1), iso(s0, sj1)
    th = 12
    grid = "".join(f'<path d="M{iso(i, sj0)[0]:.1f} {iso(i, sj0)[1]:.1f} L{iso(i, sj1)[0]:.1f} {iso(i, sj1)[1]:.1f}" stroke="{TEAL}" stroke-opacity=".22"/>' for i in range(0, 8)) +            "".join(f'<path d="M{iso(s0, j)[0]:.1f} {iso(s0, j)[1]:.1f} L{iso(s1, j)[0]:.1f} {iso(s1, j)[1]:.1f}" stroke="{TEAL}" stroke-opacity=".22"/>' for j in range(0, 6))
    slab = (f'<g clip-path="url(#fc)"><ellipse cx="{(A[0] + C[0]) / 2:.0f}" cy="{(B[1] + D[1]) / 2 + 20:.0f}" rx="215" ry="95" fill="{TEAL}" opacity=".10"/></g>'
            f'<polygon points="{pts(D, C, (C[0], C[1] + th), (D[0], D[1] + th))}" fill="#0F2522"/>'
            f'<polygon points="{pts(B, C, (C[0], C[1] + th), (B[0], B[1] + th))}" fill="#0A1B19"/>'
            f'<polygon points="{pts(A, B, C, D)}" fill="#163430"/>'
            f'<polygon class="pulse" points="{pts(A, B, C, D)}" fill="{TEAL}" opacity=".12"/>{grid}')
    css = (".flow{stroke-dasharray:5 6;animation:flow 1.1s linear infinite}@keyframes flow{to{stroke-dashoffset:-22}}"
           ".pulse{animation:pulse 2.6s ease-in-out infinite alternate}@keyframes pulse{to{opacity:.02}}"
           ".blink{animation:blink 1.4s steps(2) infinite}@keyframes blink{50%{opacity:.2}}")
    desc = ["Real-time platform that helps students find capstone",
            "teammates. A 6-service FastAPI backend on Kubernetes",
            "with bi-directional chat over WebSockets + Redis Pub/Sub,",
            "engineered to stay stable past 500 concurrent connections."]
    d = "".join(f'<text x="44" y="{138 + i * 23}" font-family="{SANS}" font-size="14.5" fill="{BONE}" fill-opacity=".85">{esc(l)}</text>' for i, l in enumerate(desc))
    body = f'''
<defs><clipPath id="fc"><rect x="10" y="10" width="970" height="322" rx="12"/></clipPath></defs>
{extruded(10, 10, 970, 322, d=8, front=SOOT, rx=12)}
<rect x="10" y="10" width="970" height="5" rx="2" fill="{AMBER}"/>
<rect x="44" y="40" width="112" height="25" rx="4" fill="{AMBER}"/>
<text x="100" y="57.5" text-anchor="middle" font-family="{MONO}" font-size="11" font-weight="700" letter-spacing="1.5" fill="{NIGHT}">★ FEATURED</text>
<circle class="blink" cx="176" cy="52.5" r="4.5" fill="#7CC4A4"/>
<text x="188" y="57" font-family="{MONO}" font-size="11" letter-spacing="1" fill="#7CC4A4">IN ACTIVE DEVELOPMENT</text>
<text x="42" y="110" font-family="{SANS}" font-size="34" font-weight="800" fill="{BONE}">CapstoneConnect</text>
{d}
{chips(44, 254, ["FastAPI", "Kubernetes", "Redis", "PostgreSQL", "WebSockets"], [AMBER, TEAL, BRICK, SLATE, OLIVE])}
<text x="44" y="306" font-family="{MONO}" font-size="11" fill="{MUTED}">client → gateway → 6 pods → redis / postgres</text>
<path d="M548 40 V302" stroke="{EDGE}"/>
{slab}{''.join(fl)}{blk}'''
    return svg(W, H, body, css, "Featured project: CapstoneConnect — 6-service FastAPI backend on Kubernetes, WebSockets + Redis Pub/Sub, 500+ concurrent connections")


# =============================================================================
# PROJECT CARDS — open 3D journals: taped polaroid, metric stamp, handwritten
# notes on ruled paper, a ribbon bookmark and a page that turns now and then
# =============================================================================
HAND = "'Segoe Print', 'Bradley Hand', 'Chalkboard SE', 'Comic Sans MS', cursive"
SERIF = "Georgia, 'Times New Roman', serif"
INK = "#20252A"
PAPER = "#F2EAD8"


def shade(hex_, f):
    c = [int(hex_[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{max(0, min(255, round(v * f))):02X}" for v in c)


def icon(kind, cx, cy, c):
    if kind == "helm":
        import math
        sp = "".join(f'<line x1="{cx}" y1="{cy}" x2="{cx + 19 * math.cos(math.radians(a)):.1f}" y2="{cy + 19 * math.sin(math.radians(a)):.1f}" stroke="{c}" stroke-width="3.5" stroke-linecap="round"/>'
                     for a in range(-90, 270, 360 // 7))
        return f'<circle cx="{cx}" cy="{cy}" r="15" fill="none" stroke="{c}" stroke-width="3.5"/>{sp}<circle cx="{cx}" cy="{cy}" r="5" fill="{c}"/>'
    if kind == "lock":
        return (f'<path d="M{cx - 9} {cy - 2} V{cy - 9} A9 9 0 0 1 {cx + 9} {cy - 9} V{cy - 2}" fill="none" stroke="{c}" stroke-width="4"/>'
                f'<rect x="{cx - 15}" y="{cy - 3}" width="30" height="22" rx="4" fill="{c}"/><circle cx="{cx}" cy="{cy + 7}" r="3.5" fill="{PAPER}"/>')
    if kind == "cross":
        return (f'<rect x="{cx - 6}" y="{cy - 18}" width="12" height="36" rx="2" fill="{c}"/>'
                f'<rect x="{cx - 18}" y="{cy - 6}" width="36" height="12" rx="2" fill="{c}"/>')
    if kind == "fan":
        import math
        bl = "".join(f'<path d="M{cx} {cy} Q{cx + 20 * math.cos(math.radians(a)):.1f} {cy + 20 * math.sin(math.radians(a)):.1f} {cx + 18 * math.cos(math.radians(a + 40)):.1f} {cy + 18 * math.sin(math.radians(a + 40)):.1f} Z" fill="{c}"/>'
                     for a in range(0, 360, 60))
        return f'<circle cx="{cx}" cy="{cy}" r="20" fill="none" stroke="{c}" stroke-width="2.5"/>{bl}<circle cx="{cx}" cy="{cy}" r="4" fill="{PAPER}"/>'
    # truck
    return (f'<rect x="{cx - 22}" y="{cy - 12}" width="28" height="20" rx="2" fill="{c}"/>'
            f'<path d="M{cx + 7} {cy - 6} H{cx + 16} L{cx + 22} {cy + 1} V{cy + 8} H{cx + 7} Z" fill="{c}"/>'
            f'<circle cx="{cx - 13}" cy="{cy + 10}" r="4.5" fill="{INK}"/><circle cx="{cx + 14}" cy="{cy + 10}" r="4.5" fill="{INK}"/>')


def card(title_lines, tag, metric, desc, tech, color, kind, idx):
    import textwrap
    W, H = 480, 300
    dark = shade(color, .55)
    LP = "M240 44 Q150 26 50 36 L34 262 Q140 256 240 274 Z"
    RP = "M240 44 Q330 26 430 36 L446 262 Q340 256 240 274 Z"
    COVER = "M240 36 Q150 16 40 26 L20 272 Q140 268 240 286 Q340 268 460 272 L440 26 Q330 16 240 36 Z"
    stack = "".join(f'<path d="{LP}" fill="{f}" transform="translate({-d * .6:.1f} {d})"/><path d="{RP}" fill="{f}" transform="translate({d * .6:.1f} {d})"/>'
                    for d, f in ((6, "#B9AC90"), (4, "#CFC2A6"), (2, "#E0D5BD")))
    ruled = "".join(f'<path d="M258 {y} L{432 + (y - 60) * .07:.1f} {y}" stroke="#D3C5A8" stroke-width="1"/>' for y in range(76, 252, 20))
    dots = "".join(f'<circle cx="{x}" cy="{y}" r=".9" fill="#CDBF9F"/>' for x in range(62, 232, 14) for y in range(58, 252, 14))
    tl = "".join(f'<text x="60" y="{92 + i * 24}" font-family="{SERIF}" font-size="21" font-weight="700" fill="{INK}">{esc(t)}</text>' for i, t in enumerate(title_lines))
    py = 108 + 24 * len(title_lines)
    polaroid = (f'<g transform="rotate(-5 112 {py + 46})">'
                f'<rect x="68" y="{py + 2}" width="92" height="92" fill="#000" opacity=".18" transform="translate(3 4)"/>'
                f'<rect x="68" y="{py}" width="92" height="92" fill="#FBF8F1"/>'
                f'<rect x="75" y="{py + 7}" width="78" height="62" fill="{shade(color, 1.0)}" opacity=".28"/>'
                f'{icon(kind, 114, py + 38, dark)}'
                f'<text x="114" y="{py + 85}" text-anchor="middle" font-family="{HAND}" font-size="10" fill="{INK}" textLength="44" lengthAdjust="spacingAndGlyphs">fig. {idx + 1}</text></g>'
                f'<rect x="92" y="{py - 8}" width="46" height="15" fill="{color}" opacity=".6" transform="rotate(8 115 {py})"/>')
    stamp = (f'<g transform="rotate(-14 192 {py + 64})" opacity=".85"><circle cx="192" cy="{py + 64}" r="27" fill="none" stroke="{dark}" stroke-width="2.5"/>'
             f'<circle cx="192" cy="{py + 64}" r="21" fill="none" stroke="{dark}" stroke-width="1" stroke-dasharray="2 2"/>'
             f'<text x="192" y="{py + 68}" text-anchor="middle" font-family="{MONO}" font-size="{10 if len(metric) < 8 else 8.5}" font-weight="700" fill="{dark}">{esc(metric)}</text></g>')
    lines = textwrap.wrap(desc, 24)[:7]
    notes = "".join(f'<text x="262" y="{73 + i * 20}" font-family="{HAND}" font-size="12.5" fill="{INK}" '
                    f'textLength="{min(len(l) * 6.2, 150):.0f}" lengthAdjust="spacingAndGlyphs">{esc(l)}</text>' for i, l in enumerate(lines))
    tapes, tx, ty = [], 262, 73 + len(lines) * 20 + 2
    for j, t in enumerate(tech):
        w = len(t) * 6.2 + 12
        if tx + w > 422:
            tx, ty = 262, ty + 24
        rot = (-3, 2, -1.5, 3)[j % 4]
        tapes.append(f'<g transform="rotate({rot} {tx + w / 2:.0f} {ty + 9})"><rect x="{tx}" y="{ty}" width="{w:.0f}" height="18" fill="{[color, "#CFC4AA", shade(color, .8)][j % 3]}" opacity=".55"/>'
                     f'<text x="{tx + w / 2:.0f}" y="{ty + 13}" text-anchor="middle" font-family="{MONO}" font-size="10" font-weight="700" fill="{INK}">{esc(t)}</text></g>')
        tx += w + 6
    assert ty + 18 <= 252, f"tech tags overflow the page: {title_lines}"
    css = (f".flip{{transform-origin:240px 0;animation:flip 9s ease-in-out infinite;animation-delay:-{idx * 1.7:.1f}s}}"
           "@keyframes flip{0%,72%{transform:scaleX(1);opacity:0}74%{transform:scaleX(.98);opacity:1}"
           "84%{transform:scaleX(-.02)}93%{transform:scaleX(-1);opacity:1}97%,100%{transform:scaleX(-1);opacity:0}}"
           ".rib{transform-origin:433px 40px;animation:rib 4s ease-in-out infinite alternate}@keyframes rib{to{transform:rotate(2.5deg)}}")
    body = f'''
<defs>
 <linearGradient id="gl" x1="50" x2="240" y1="0" y2="0" gradientUnits="userSpaceOnUse"><stop offset=".7" stop-color="{PAPER}"/><stop offset="1" stop-color="#CDBF9F"/></linearGradient>
 <linearGradient id="gr" x1="240" x2="430" y1="0" y2="0" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#CDBF9F"/><stop offset=".3" stop-color="{PAPER}"/></linearGradient>
 <linearGradient id="gf" x1="240" x2="430" y1="0" y2="0" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#D9CCAE"/><stop offset=".5" stop-color="#F6F0E2"/><stop offset="1" stop-color="#E5D9BF"/></linearGradient>
</defs>
<ellipse cx="240" cy="290" rx="226" ry="10" fill="#000" opacity=".4"/>
<path d="{COVER}" fill="{dark}"/><path d="{COVER}" fill="none" stroke="#000" stroke-opacity=".3"/>
{stack}
<path d="{LP}" fill="url(#gl)"/><path d="{RP}" fill="url(#gr)"/>
{dots}{ruled}<path d="M256 50 V266" stroke="{BRICK}" stroke-opacity=".35"/>
<text x="60" y="62" font-family="{MONO}" font-size="9.5" font-weight="700" letter-spacing="1.3" fill="{dark}">{esc(tag)}</text>
{tl}{polaroid}{stamp}{notes}{''.join(tapes)}
<path class="flip" d="{RP}" fill="url(#gf)"/>
<path class="rib" d="M428 31 H439 V296 L433.5 289 L428 296 Z" fill="{color}"/>
<path d="M240 44 V274" stroke="#000" stroke-opacity=".25" stroke-width="1.5"/>'''
    return svg(W, H, body, css, f"{' '.join(title_lines)} — {tag}")


def more_card():
    W, H = 480, 300
    css = (".fl{animation:fl 3.6s ease-in-out infinite alternate}@keyframes fl{to{transform:translateY(-6px)}}"
           ".cv{transform-origin:118px 0;animation:cv 7s ease-in-out infinite}"
           "@keyframes cv{0%,70%,100%{transform:scaleX(1)}82%,88%{transform:scaleX(.82)}}")
    body = f'''
<ellipse cx="240" cy="284" rx="170" ry="11" fill="#000" opacity=".4"/>
<g class="fl">
<polygon points="128,46 372,38 396,258 112,268" fill="#CFC2A6"/>
<polygon points="122,44 366,36 390,254 106,264" fill="#E6DCC4"/>
{''.join(f'<path d="M{368 + j * 3} {40 + j * 2} L{392 + j * 3} {256 + j}" stroke="#B9AC90" stroke-width="1"/>' for j in range(4))}
<g class="cv"><polygon points="118,40 362,32 386,250 102,260" fill="#1E3B35"/>
<polygon points="118,40 362,32 386,250 102,260" fill="none" stroke="#0E1E1B" stroke-width="2"/>
<rect x="150" y="96" width="190" height="88" rx="4" fill="{PAPER}" transform="rotate(-2 245 140)"/>
<text x="245" y="132" text-anchor="middle" font-family="{SERIF}" font-size="20" font-weight="700" fill="{INK}" transform="rotate(-2 245 140)">More on GitHub ▸</text>
<text x="245" y="158" text-anchor="middle" font-family="{HAND}" font-size="12" fill="#5B5A52" transform="rotate(-2 245 140)" textLength="170" lengthAdjust="spacingAndGlyphs">experiments · coursework · OSS</text>
<rect x="128" y="64" width="40" height="13" fill="{AMBER}" opacity=".7" transform="rotate(-20 148 70)"/></g>
<rect x="330" y="33" width="12" height="226" fill="{AMBER}" transform="skewX(6)"/>
</g>'''
    return svg(W, H, body, css, "More projects on GitHub")


# =============================================================================
# WHY HIRE ME — platform rules plaque with signal lamps
# =============================================================================
def why():
    W, H = 1000, 230
    rows = [(TEAL, "Defensive & idempotent design", "every state-changing endpoint tolerates partial failure and concurrency"),
            (AMBER, "Declarative infra & GitOps", "manifests, Helm charts and ArgoCD pipelines for repeatable deploys"),
            (BRICK, "Database efficiency first", "normalized schemas, stored procedures for atomic ops, Redis caching"),
            (SLATE, "Observability built in", "Prometheus + Grafana before incidents reach users")]
    css = ".lp{animation:lp 4s infinite}@keyframes lp{0%,20%{opacity:1}30%,100%{opacity:.25}}"
    r = []
    for i, (c, a, b) in enumerate(rows):
        y = 34 + i * 46
        r.append(f'<rect x="40" y="{y}" width="34" height="34" rx="17" fill="#0A0B0C"/>'
                 f'<circle cx="57" cy="{y + 17}" r="10" fill="{c}" opacity=".25"/>'
                 f'<circle class="lp" style="animation-delay:{i}s" cx="57" cy="{y + 17}" r="10" fill="{c}"/>'
                 f'<text x="92" y="{y + 22}" font-family="{SANS}" font-size="16" font-weight="800" fill="{BONE}">{esc(a)}'
                 f'<tspan font-weight="400" font-size="14" fill="{MUTED}">  —  {esc(b)}</tspan></text>')
    body = f'''{extruded(10, 10, 970, 204, d=8, front=SOOT, rx=12)}
<rect x="10" y="10" width="6" height="204" fill="{TEAL}"/>
{''.join(r)}'''
    return svg(W, H, body, css, "Why hire me: " + "; ".join(f"{a} – {b}" for _, a, b in rows))


# =============================================================================
# FOOTER — the last train's tail lights disappearing down the tunnel
# =============================================================================
def footer():
    W, H = 1000, 200
    vx, vy = 500, 78
    VP = (vx, vy)
    G = vy + 70
    css = [zanim("away", VP, list(reversed([(1 - t, z, o) for t, z, o in zline(16, .7, 18, fin=.25, fout=0)])), fog=6),
           zanim("rng", VP, zline(12, .5, 16, fin=.2), fog=5),
           ".away{animation:away 6s linear infinite}.rg{animation:rng 4s linear infinite}"]
    rings = "".join(f'<g class="rg" style="animation-delay:-{i * .8:.1f}s"><path d="M{vx - 170} {G} V{vy - 20} A170 60 0 0 1 {vx + 170} {vy - 20} V{G}" fill="none" stroke="#3A3E40" stroke-width="7"/></g>' for i in range(5))
    tail = (f'<g class="away"><rect x="{vx - 60}" y="{vy - 70}" width="120" height="{G - vy + 70}" rx="10" fill="#2C3134"/>'
            f'<rect x="{vx - 44}" y="{vy - 54}" width="88" height="40" rx="4" fill="#14181B"/>'
            f'<circle cx="{vx - 40}" cy="{G - 24}" r="8" fill="#E5533B"/><circle cx="{vx + 40}" cy="{G - 24}" r="8" fill="#E5533B"/>'
            f'<circle cx="{vx - 40}" cy="{G - 24}" r="20" fill="#E5533B" opacity=".25"/><circle cx="{vx + 40}" cy="{G - 24}" r="20" fill="#E5533B" opacity=".25"/></g>')
    k = (150 - vy) / (G - vy)
    body = f'''
<defs><clipPath id="c"><rect width="{W}" height="{H}" rx="16"/></clipPath>
<clipPath id="tun"><rect width="{W}" height="150"/></clipPath>
<linearGradient id="rs" x1="0" y1="{vy}" x2="0" y2="150" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="{STEEL}" stop-opacity="0"/><stop offset="1" stop-color="#C9CED1"/></linearGradient></defs>
<g clip-path="url(#c)"><rect width="{W}" height="{H}" fill="{NIGHT}"/>
<g clip-path="url(#tun)">
<polygon points="{pts((vx, vy), (vx - 170 * k, 150), (vx + 170 * k, 150))}" fill="#1E1F1E"/>
{rails(VP, 150, G, (0,), bed=60, gauge=38)}
{rings}{tail}
</g>
<rect x="0" y="150" width="{W}" height="50" fill="#0A0B0C"/><rect x="0" y="150" width="{W}" height="2" fill="#2F363C"/>
<text x="{vx}" y="172" text-anchor="middle" font-family="{SANS}" font-size="14.5" font-style="italic" fill="{BONE}" fill-opacity=".85">“Complexity is the enemy of reliability. Build simple, robust, and scalable systems.”</text>
<text x="{vx}" y="190" text-anchor="middle" font-family="{MONO}" font-size="10.5" letter-spacing="2" fill="{AMBER}">END OF LINE · THANKS FOR RIDING</text>
</g>
<rect x=".75" y=".75" width="{W - 1.5}" height="{H - 1.5}" rx="15.5" fill="none" stroke="{EDGE}" stroke-width="1.5"/>'''
    return svg(W, H, body, "".join(css), "Complexity is the enemy of reliability. Build simple, robust, and scalable systems.")


if __name__ == "__main__":
    save("hero.svg", hero())
    save("highlights.svg", highlights())
    save("h-about.svg", header("01", "ABOUT ME", "core line · route map", AMBER))
    save("h-stack.svg", header("02", "TECH STACK", "3 lanes · all lines", TEAL))
    save("h-projects.svg", header("03", "PROJECTS", "arrivals · platform 3", BRICK))
    save("h-why.svg", header("04", "WHY HIRE ME", "platform rules", SLATE))
    save("h-stats.svg", header("05", "GITHUB STATS", "live telemetry", OLIVE))
    save("about.svg", about())
    save("stack-orbit.svg", stack_orbit())
    save("stack-board.svg", stack_board())
    save("projects-train.svg", projects_train())
    save("project-capstoneconnect.svg", featured())
    save("project-nimbus.svg", card(["Nimbus"], "K8S SELF-SERVICE PAAS", "3 CRDs",
         "Ship apps to Kubernetes without raw YAML: a Python Kopf operator reconciles 3 CRDs; Kaniko does rootless in-cluster builds.",
         ["Python", "Kubernetes", "Kopf", "Kaniko"], TEAL, "helm", 0))
    save("project-secure-share.svg", card(["Secure Share"], "ENCRYPTED FILE SHARING", "RUST CORE",
         "Async, low-latency binary file sharing: Rust backend, TypeScript client, chunked transfer encoding + strict payload checks.",
         ["Rust", "TypeScript", "Async I/O", "Security"], BRICK, "lock", 1))
    save("project-hospital.svg", card(["Hospital", "Management"], "HEALTHCARE PORTAL", "BCNF",
         "8-table BCNF MySQL schema; 7 stored procs, 3 functions & 6 triggers keep appointment booking atomic. Flask + SQLAlchemy.",
         ["Flask", "MySQL", "SQLAlchemy"], OLIVE, "cross", 2))
    save("project-turbofan-rul.svg", card(["Turbofan RUL", "Prediction"], "PREDICTIVE MAINTENANCE", "BiLSTM",
         "RUL forecasts on NASA C-MAPSS with a BiLSTM + self-attention and Monte Carlo Dropout uncertainty, shipped on Gradio.",
         ["TensorFlow", "LSTM", "Gradio"], SLATE, "fan", 3))
    save("project-supply-chain.svg", card(["Supply Chain", "Risk Intel"], "ML CLASSIFICATION", "4 MODELS",
         "Predicts late / on-time / early / canceled deliveries on SMOTE-balanced data. XGBoost vs RF, KNN, LogReg, explained with SHAP.",
         ["XGBoost", "scikit-learn", "SHAP", "Gradio"], AMBER, "truck", 4))
    save("project-more.svg", more_card())
    save("why.svg", why())
    save("footer.svg", footer())
    for f in sorted(os.listdir(OUT)):
        if f.endswith(".svg"):
            print(f"{os.path.getsize(os.path.join(OUT, f)) / 1024:6.1f} KB  {f}")
