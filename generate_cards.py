import math, os, sys

OUT = sys.argv[1]
os.makedirs(f"{OUT}/assets", exist_ok=True)

PINK, PURPLE, CYAN, YELLOW, GREEN = "#FF206E", "#8338EC", "#00F5FF", "#FFD23F", "#3FB950"
BG, CARD, MUTED, TEXT = "#0D1117", "#161B22", "#8B949E", "#E6EDF3"
SANS = "'Segoe UI', Inter, Ubuntu, 'Helvetica Neue', Arial, sans-serif"
MONO = "'Fira Code', 'JetBrains Mono', Consolas, 'Courier New', monospace"


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def save(name, svg):
    with open(f"{OUT}/assets/{name}", "w") as f:
        f.write(svg)


def chip(x, y, label, color, size=12):
    w = len(label) * size * 0.62 + 24
    return (f'<rect x="{x}" y="{y}" width="{w:.0f}" height="26" rx="13" fill="{color}" fill-opacity="0.12" '
            f'stroke="{color}" stroke-opacity="0.55"/>'
            f'<text x="{x + w / 2:.0f}" y="{y + 17.5}" text-anchor="middle" font-family="{MONO}" '
            f'font-size="{size}" fill="{color}">{esc(label)}</text>'), w


def chips(x, y, labels, colors, gap=8, size=12):
    out = []
    for i, l in enumerate(labels):
        s, w = chip(x, y, l, colors[i % len(colors)], size)
        out.append(s)
        x += w + gap
    return "".join(out)


BAR_CSS = """
.b{transform-box:fill-box;transform-origin:center;animation:eq 1.6s ease-in-out infinite alternate}
@keyframes eq{0%{transform:scaleY(.35)}100%{transform:scaleY(1)}}
.pulse{animation:pulse 1.8s ease-in-out infinite}
@keyframes pulse{0%,100%{opacity:1}50%{opacity:.25}}
.flow{stroke-dasharray:6 6;animation:flow 1.2s linear infinite}
@keyframes flow{to{stroke-dashoffset:-24}}
@media (prefers-reduced-motion:reduce){.b,.pulse,.flow{animation:none}}
"""


def lerp_color(c1, c2, t):
    a = [int(c1[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(c2[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(a[i] + (b[i] - a[i]) * t):02X}" for i in range(3))


def grad3(t):
    return lerp_color(PINK, PURPLE, t * 2) if t < .5 else lerp_color(PURPLE, CYAN, (t - .5) * 2)


# ---------------- HERO ----------------
def hero():
    W, H = 900, 270
    bars, n, x0, x1, base = [], 120, 40, 860, 215
    step = (x1 - x0) / n
    for i in range(n):
        t = i / (n - 1)
        h = 8 + 34 * abs(math.sin(i * .21) * .6 + math.sin(i * .07 + 1) * .4) * (.55 + .45 * math.sin(i * .5) ** 2)
        bars.append(f'<rect class="b" x="{x0 + i * step:.1f}" y="{base - h / 2:.1f}" width="{step * .5:.1f}" '
                    f'height="{h:.1f}" rx="1.5" fill="{grad3(t)}" fill-opacity="0.85" '
                    f'style="animation-delay:-{(i * .137) % 1.6:.2f}s"/>')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<style>{BAR_CSS}</style>
<defs>
 <radialGradient id="g1" cx="85%" cy="0%" r="70%"><stop offset="0" stop-color="{PURPLE}" stop-opacity=".45"/><stop offset="1" stop-color="{PURPLE}" stop-opacity="0"/></radialGradient>
 <radialGradient id="g2" cx="5%" cy="100%" r="60%"><stop offset="0" stop-color="{PINK}" stop-opacity=".30"/><stop offset="1" stop-color="{PINK}" stop-opacity="0"/></radialGradient>
 <linearGradient id="bd" x1="0" x2="1"><stop offset="0" stop-color="{PINK}"/><stop offset=".5" stop-color="{PURPLE}"/><stop offset="1" stop-color="{CYAN}"/></linearGradient>
 <pattern id="grid" width="24" height="24" patternUnits="userSpaceOnUse"><path d="M24 0H0V24" fill="none" stroke="#ffffff" stroke-opacity=".04"/></pattern>
 <clipPath id="c"><rect width="{W}" height="{H}" rx="18"/></clipPath>
</defs>
<g clip-path="url(#c)">
 <rect width="{W}" height="{H}" fill="{BG}"/><rect width="{W}" height="{H}" fill="url(#grid)"/>
 <rect width="{W}" height="{H}" fill="url(#g1)"/><rect width="{W}" height="{H}" fill="url(#g2)"/>
</g>
<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="17" fill="none" stroke="url(#bd)" stroke-opacity=".7" stroke-width="1.5"/>
<rect x="40" y="30" width="196" height="26" rx="13" fill="{GREEN}" fill-opacity=".12" stroke="{GREEN}" stroke-opacity=".6"/>
<circle class="pulse" cx="56" cy="43" r="4.5" fill="{GREEN}"/>
<text x="68" y="47.5" font-family="{MONO}" font-size="11.5" font-weight="700" letter-spacing="1.5" fill="{GREEN}">SHIPPING ON K8S</text>
<text x="860" y="47" text-anchor="end" font-family="{MONO}" font-size="12" fill="{MUTED}" letter-spacing="1">CLIENT → GATEWAY → PODS → REDIS</text>
<text x="38" y="122" font-family="{SANS}" font-size="64" font-weight="800" fill="#FFFFFF" letter-spacing="-1.5">Krish Kumar</text>
<text x="41" y="160" font-family="{SANS}" font-size="20" fill="{TEXT}" fill-opacity=".85">Machine Learning · Backend Systems · Cloud-Native Infra</text>
{''.join(bars)}
</svg>'''


# ---------------- STATUS ----------------
def status():
    W, H = 900, 150
    eq = []
    hs = [62, 38, 50, 26, 44, 58]
    cols = [GREEN, CYAN, PURPLE, PURPLE, CYAN, PINK]
    for i, h in enumerate(hs):
        eq.append(f'<rect class="b" x="{745 + i * 18}" y="{70 - h / 2}" width="9" height="{h}" rx="3" fill="{cols[i]}" '
                  f'style="animation-delay:-{i * .37:.2f}s"/>')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<style>{BAR_CSS}</style>
<defs><linearGradient id="bd" x1="0" x2="1"><stop offset="0" stop-color="{GREEN}"/><stop offset=".55" stop-color="{PURPLE}"/><stop offset="1" stop-color="{CYAN}"/></linearGradient></defs>
<rect x="1.5" y="1.5" width="{W - 3}" height="{H - 3}" rx="16" fill="{CARD}" stroke="url(#bd)" stroke-width="2"/>
<circle cx="42" cy="38" r="11" fill="{GREEN}" fill-opacity=".18"/><circle class="pulse" cx="42" cy="38" r="6" fill="{GREEN}"/>
<text x="62" y="43" font-family="{SANS}" font-size="14" font-weight="700" letter-spacing="2" fill="{GREEN}">OPEN TO INTERNSHIPS<tspan dx="10" font-weight="400" letter-spacing=".5" fill="{MUTED}">·  remote · on-site · SDE / ML / DevOps</tspan></text>
<text x="32" y="83" font-family="{SANS}" font-size="25" font-weight="700" fill="#FFFFFF">Backend, ML &amp; Cloud-Native Engineer</text>
{chips(32, 102, ["FastAPI · Flask", "Kubernetes · Helm", "Python · Rust · C++", "TensorFlow · XGBoost"], [GREEN, "#58A6FF", PURPLE, YELLOW])}
{''.join(eq)}
<text x="852" y="126" text-anchor="end" font-family="{MONO}" font-size="12" fill="{MUTED}">kkumar2_be24@thapar.edu</text>
</svg>'''


# ---------------- HIGHLIGHTS ----------------
def highlights():
    W, H = 900, 200
    rows = [(GREEN, "6-service", " microservices backend on Kubernetes"),
            ("#58A6FF", "rustc contributor", " · rust-lang/rust"),
            (YELLOW, "Kopf operator", " · 3 CRDs · rootless Kaniko builds")]
    r = []
    for i, (c, b, rest) in enumerate(rows):
        y = 26 + i * 52
        r.append(f'<rect x="505" y="{y}" width="370" height="42" rx="10" fill="{BG}" stroke="#30363D"/>'
                 f'<circle cx="527" cy="{y + 21}" r="5" fill="{c}"/>'
                 f'<text x="544" y="{y + 26}" font-family="{SANS}" font-size="14" fill="{TEXT}">'
                 f'<tspan font-weight="700" fill="#FFFFFF">{esc(b)}</tspan>{esc(rest)}</text>')
    # hexagon icon
    cx, cy, R = 92, 100, 46
    pts = " ".join(f"{cx + R * math.cos(math.radians(60 * k - 90)):.1f},{cy + R * math.sin(math.radians(60 * k - 90)):.1f}" for k in range(6))
    spokes = "".join(f'<line x1="{cx}" y1="{cy}" x2="{cx + 26 * math.cos(math.radians(360 / 7 * k - 90)):.1f}" '
                     f'y2="{cy + 26 * math.sin(math.radians(360 / 7 * k - 90)):.1f}" stroke="{BG}" stroke-width="4" stroke-linecap="round"/>' for k in range(7))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<style>{BAR_CSS}</style>
<defs>
 <linearGradient id="gold" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFE57A"/><stop offset="1" stop-color="#E0A400"/></linearGradient>
 <linearGradient id="side" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{YELLOW}"/><stop offset="1" stop-color="{PINK}"/></linearGradient>
</defs>
<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="16" fill="{CARD}" stroke="#30363D"/>
<rect x="1" y="14" width="6" height="{H - 28}" rx="3" fill="url(#side)"/>
<polygon points="{pts}" fill="url(#gold)"/>
<circle cx="{cx}" cy="{cy}" r="27" fill="none" stroke="{BG}" stroke-width="4"/>{spokes}<circle cx="{cx}" cy="{cy}" r="7" fill="{BG}"/>
<circle class="pulse" cx="150" cy="44" r="3" fill="{YELLOW}"/><circle class="pulse" cx="40" cy="160" r="2.5" fill="{YELLOW}" style="animation-delay:-.9s"/>
<text x="162" y="126" font-family="{SANS}" font-size="66" font-weight="800" fill="url(#gold)">500+</text>
<text x="352" y="90" font-family="{SANS}" font-size="16" font-weight="800" letter-spacing="1.5" fill="#FFFFFF">CONCURRENT</text>
<text x="352" y="112" font-family="{SANS}" font-size="16" font-weight="800" letter-spacing="1.5" fill="#FFFFFF">WEBSOCKETS</text>
<text x="352" y="134" font-family="{MONO}" font-size="11.5" fill="{MUTED}">stable under load</text>
<line x1="485" y1="28" x2="485" y2="{H - 28}" stroke="#30363D"/>
{''.join(r)}
</svg>'''


# ---------------- PROJECT CARDS ----------------
def card(slug, title, tag, metric, lines, tech, accent, accent2, icon):
    W, H = 440, 250
    desc = "".join(f'<text x="28" y="{124 + i * 22}" font-family="{SANS}" font-size="14" fill="{TEXT}" fill-opacity=".82">{esc(l)}</text>' for i, l in enumerate(lines))
    mw = len(metric) * 7.4 + 22
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs>
 <linearGradient id="a" x1="0" x2="1"><stop offset="0" stop-color="{accent}"/><stop offset="1" stop-color="{accent2}"/></linearGradient>
 <radialGradient id="glow" cx="100%" cy="0%" r="80%"><stop offset="0" stop-color="{accent2}" stop-opacity=".22"/><stop offset="1" stop-color="{accent2}" stop-opacity="0"/></radialGradient>
 <clipPath id="c"><rect width="{W}" height="{H}" rx="16"/></clipPath>
</defs>
<g clip-path="url(#c)"><rect width="{W}" height="{H}" fill="{CARD}"/><rect width="{W}" height="{H}" fill="url(#glow)"/><rect width="{W}" height="4" fill="url(#a)"/></g>
<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="15.5" fill="none" stroke="#30363D"/>
<rect x="28" y="28" width="40" height="40" rx="11" fill="url(#a)"/>
<text x="48" y="54.5" text-anchor="middle" font-family="{MONO}" font-size="15" font-weight="800" fill="#0D1117">{esc(icon)}</text>
<rect x="{W - 28 - mw:.0f}" y="34" width="{mw:.0f}" height="26" rx="13" fill="{accent}" fill-opacity=".14" stroke="{accent}" stroke-opacity=".6"/>
<text x="{W - 28 - mw / 2:.0f}" y="51.5" text-anchor="middle" font-family="{MONO}" font-size="12" font-weight="700" fill="{accent}">{esc(metric)}</text>
<text x="28" y="96" font-family="{SANS}" font-size="21" font-weight="700" fill="#FFFFFF">{esc(title)}</text>
<text x="80" y="47" font-family="{MONO}" font-size="10.5" letter-spacing="1.2" fill="{accent}">{esc(tag)}</text>
{desc}
{chips(28, 200, tech, [accent, accent2, MUTED], gap=7, size=11)}
</svg>'''


def more_card():
    W, H = 440, 250
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs><linearGradient id="a" x1="0" x2="1"><stop offset="0" stop-color="{PINK}"/><stop offset=".5" stop-color="{PURPLE}"/><stop offset="1" stop-color="{CYAN}"/></linearGradient></defs>
<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="15" fill="{BG}" stroke="#30363D" stroke-dasharray="7 6" stroke-width="1.5"/>
<text x="{W / 2}" y="112" text-anchor="middle" font-family="{SANS}" font-size="44" font-weight="300" fill="url(#a)">+</text>
<text x="{W / 2}" y="146" text-anchor="middle" font-family="{SANS}" font-size="19" font-weight="700" fill="#FFFFFF">More on GitHub</text>
<text x="{W / 2}" y="172" text-anchor="middle" font-family="{MONO}" font-size="12" fill="{MUTED}">experiments · coursework · OSS →</text>
</svg>'''


def featured():
    W, H = 900, 280
    # mini architecture diagram on the right
    def box(x, y, w, label, color, sub=None):
        s = (f'<rect x="{x}" y="{y}" width="{w}" height="34" rx="8" fill="{BG}" stroke="{color}" stroke-opacity=".75"/>'
             f'<text x="{x + w / 2}" y="{y + 21.5}" text-anchor="middle" font-family="{MONO}" font-size="11.5" fill="{color}">{esc(label)}</text>')
        return s
    arch = [
        box(540, 50, 100, "WS Client", CYAN),
        box(540, 118, 100, "API Gateway", PURPLE),
        box(680, 34, 92, "auth", PINK), box(782, 34, 92, "teams", PINK),
        box(680, 84, 92, "chat", PINK), box(782, 84, 92, "match", PINK),
        box(680, 134, 92, "profile", PINK), box(782, 134, 92, "notify", PINK),
        box(680, 200, 92, "Redis Pub/Sub", "#FF5F56"), box(782, 200, 92, "PostgreSQL", "#58A6FF"),
    ]
    flows = [
        (590, 84, 590, 118), (640, 135, 680, 51), (640, 135, 680, 101), (640, 135, 680, 151),
        (726, 168, 726, 200), (828, 168, 828, 200),
    ]
    fl = "".join(f'<path class="flow" d="M{a} {b} L{c} {d}" stroke="{MUTED}" stroke-width="1.4" fill="none"/>' for a, b, c, d in flows)
    lines = ["Real-time platform that helps students find capstone",
             "teammates. A 6-service FastAPI backend on Kubernetes",
             "with bi-directional chat over WebSockets + Redis Pub/Sub,",
             "engineered to stay stable past 500 concurrent connections."]
    desc = "".join(f'<text x="32" y="{124 + i * 22}" font-family="{SANS}" font-size="14.5" fill="{TEXT}" fill-opacity=".85">{esc(l)}</text>' for i, l in enumerate(lines))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<style>{BAR_CSS}</style>
<defs>
 <linearGradient id="a" x1="0" x2="1"><stop offset="0" stop-color="{PINK}"/><stop offset=".5" stop-color="{PURPLE}"/><stop offset="1" stop-color="{CYAN}"/></linearGradient>
 <radialGradient id="glow" cx="0%" cy="0%" r="70%"><stop offset="0" stop-color="{PINK}" stop-opacity=".18"/><stop offset="1" stop-color="{PINK}" stop-opacity="0"/></radialGradient>
 <clipPath id="c"><rect width="{W}" height="{H}" rx="18"/></clipPath>
</defs>
<g clip-path="url(#c)"><rect width="{W}" height="{H}" fill="{CARD}"/><rect width="{W}" height="{H}" fill="url(#glow)"/></g>
<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="17" fill="none" stroke="url(#a)" stroke-width="2"/>
<rect x="32" y="30" width="118" height="24" rx="12" fill="{YELLOW}" fill-opacity=".14" stroke="{YELLOW}" stroke-opacity=".6"/>
<text x="91" y="46.5" text-anchor="middle" font-family="{MONO}" font-size="11" font-weight="700" letter-spacing="1.5" fill="{YELLOW}">★ FEATURED</text>
<circle class="pulse" cx="170" cy="42" r="4" fill="{GREEN}"/>
<text x="181" y="46.5" font-family="{MONO}" font-size="11" letter-spacing="1" fill="{GREEN}">IN ACTIVE DEVELOPMENT</text>
<text x="30" y="96" font-family="{SANS}" font-size="32" font-weight="800" fill="#FFFFFF">CapstoneConnect</text>
{desc}
{chips(32, 226, ["FastAPI", "Kubernetes", "Redis", "PostgreSQL", "WebSockets"], [PINK, PURPLE, "#FF5F56", "#58A6FF", CYAN], gap=7, size=11.5)}
<line x1="515" y1="30" x2="515" y2="{H - 30}" stroke="#30363D"/>
{fl}{''.join(arch)}
</svg>'''


save("hero.svg", hero())
save("status.svg", status())
save("highlights.svg", highlights())
save("project-capstoneconnect.svg", featured())
save("project-nimbus.svg", card("nimbus", "Nimbus", "K8S SELF-SERVICE PAAS", "3 CRDs",
     ["Ship apps to Kubernetes without writing raw", "YAML. A custom Kopf operator in Python reconciles", "3 CRDs; Kaniko does rootless in-cluster builds."],
     ["Python", "Kubernetes", "Kopf", "Kaniko"], "#58A6FF", PURPLE, "Nb"))
save("project-secure-share.svg", card("secure-share", "Secure Share", "ENCRYPTED FILE SHARING", "Rust core",
     ["Async, low-latency binary file distribution with", "a Rust backend and TypeScript client. Chunked", "transfer encoding + strict payload verification."],
     ["Rust", "TypeScript", "Async I/O", "Security"], "#FF7A45", PINK, "Ss"))
save("project-hospital.svg", card("hospital", "Hospital Management", "HEALTHCARE PORTAL", "BCNF",
     ["8-table BCNF MySQL schema with 7 stored procs,", "3 functions and 6 triggers that guarantee atomic", "appointment scheduling. Flask + SQLAlchemy layer."],
     ["Flask", "MySQL", "SQLAlchemy"], GREEN, CYAN, "Hm"))
save("project-turbofan-rul.svg", card("turbofan", "Turbofan RUL Prediction", "PREDICTIVE MAINTENANCE", "BiLSTM",
     ["Remaining-useful-life forecasts on NASA C-MAPSS", "with a BiLSTM + self-attention and Monte Carlo", "Dropout for uncertainty. Shipped as a Gradio app."],
     ["TensorFlow", "LSTM", "Gradio"], PURPLE, CYAN, "Rl"))
save("project-supply-chain.svg", card("supply", "Supply Chain Risk Intel", "ML CLASSIFICATION", "4 models",
     ["Predicts delivery outcomes (late, on-time, early,", "canceled) on SMOTE-balanced data. XGBoost vs RF,", "KNN & LogReg, explained with SHAP, on Gradio."],
     ["XGBoost", "scikit-learn", "SHAP", "Gradio"], YELLOW, PINK, "Sc"))
save("project-more.svg", more_card())
print("ok")
