"""RPP Agency GitHub profil banner'ı: yazan başlık + Google Haritalar geo-grid animasyonu.

Yazı tipleri alt küme (subset) olarak SVG'nin içine gömülür; yazma efektinin
harf genişlikleri gerçek bir Chromium'da ölçülür, böylece imleç harfleri kesmez.

Kullanım:
    pip install fonttools brotli playwright
    npm pack @fontsource/inter @fontsource/jetbrains-mono   # fonts/ klasörüne açın
    python build_banner.py            # -> rpp-banner.svg

Ortam değişkenleri:
    FONTS_DIR    fontsource paketlerinin açıldığı klasör (varsayılan: ./fonts)
    CHROME_PATH  Chrome/Chromium yolu (boşsa Playwright'ın kendi Chromium'u)
"""
import base64, io, json, os, sys
from pathlib import Path
from fontTools import subset
from fontTools.ttLib import TTFont

ROOT = Path(__file__).parent
FONTS = Path(os.environ.get("FONTS_DIR", ROOT / "fonts"))

def font_file(name):
    hits = sorted(FONTS.rglob(name))
    if not hits:
        sys.exit(f"Yazı tipi bulunamadı: {name} ({FONTS} altında). README'deki kurulum adımına bakın.")
    return hits[0]

W, H = 900, 260
T = 12.0  # döngü süresi (sn)

# ---- içerik -------------------------------------------------------------
LINES = [  # (beyaz kısım, mavi kısım)
    ("Google Haritalar'da ", "ilk 3"),
    ("Satış getiren ", "web siteleri"),
    ("Doğru müşteriye ", "Google Ads"),
    ("Yapay zekâda ", "görünürlük"),
]
PILL = "Elazığ & İzmir · Dijital Pazarlama Ajansı"
SUB = "Google Haritalar SEO · Web Tasarım · Google Ads · GEO"
FOOT = "› rpp.agency"
GRID_LABEL = "GOOGLE HARİTALAR · 5×5"

# geo-grid: önce / sonra sıralamaları (5x5)
BEFORE = [
    ["20+", "17", "14", "19", "20+"],
    ["16", "11", "8", "12", "18"],
    ["13", "9", "6", "10", "15"],
    ["18", "12", "9", "14", "20+"],
    ["20+", "19", "15", "17", "20+"],
]
AFTER = [
    ["4", "3", "2", "3", "5"],
    ["3", "1", "1", "2", "3"],
    ["2", "1", "1", "1", "2"],
    ["3", "2", "1", "2", "4"],
    ["5", "3", "2", "3", "4"],
]

def rank_color(r):
    n = 21 if r.endswith("+") else int(r)
    if n <= 3:
        return "#10B981"
    if n <= 10:
        return "#F59E0B"
    return "#EF4444"

# ---- yazı tipleri -------------------------------------------------------
def sub_font(path, text):
    opts = subset.Options()
    opts.flavor = "woff2"
    opts.layout_features = ["kern", "liga", "calt"]
    opts.name_IDs = []
    f = TTFont(path)
    s = subset.Subsetter(opts)
    s.populate(text=text)
    s.subset(f)
    buf = io.BytesIO()
    f.flavor = "woff2"
    f.save(buf)
    return base64.b64encode(buf.getvalue()).decode()

LATIN_RANGE = "U+0000-00FF,U+0131,U+2000-206F"
EXT_RANGE = "U+0100-0130,U+0132-02FF"

def faces(family, prefix, weight, text):
    css = []
    for part, rng in (("latin", LATIN_RANGE), ("latin-ext", EXT_RANGE)):
        p = font_file(f"{prefix}-{part}-{weight}-normal.woff2")
        b64 = sub_font(p, text + " ")
        css.append(
            f"@font-face{{font-family:'{family}';font-weight:{weight};"
            f"src:url(data:font/woff2;base64,{b64}) format('woff2');unicode-range:{rng};}}"
        )
    return "".join(css)

all_lines = "".join(a + b for a, b in LINES)
grid_nums = "".join("".join(r) for r in BEFORE + AFTER)
FONT_CSS = (
    faces("RInter", "inter", 700, all_lines + "RPP")
    + faces("RInter", "inter", 300, "Agency")
    + faces("RInter", "inter", 500, PILL + SUB)
    + faces("RMono", "jetbrains-mono", 700, grid_nums + GRID_LABEL + FOOT)
)

# ---- yerleşim ----------------------------------------------------------
TX, TY = 48, 160          # yazan satırın taban çizgisi
FS = 36                   # yazan satır punto
GX0, GY0, GS, GR = 676, 80, 34, 12.5  # grid ilk merkez, aralık, yarıçap
PANEL = (636, 20, 216, 220)

def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

def line_text(i, a, b, extra=""):
    return (
        f'<text id="l{i}" x="{TX}" y="{TY}" class="h" {extra}>'
        f'<tspan fill="#F8FAFC">{esc(a)}</tspan><tspan fill="#3B82F6">{esc(b)}</tspan></text>'
    )

STYLE = f"""<style>{FONT_CSS}
.h{{font-family:'RInter',Inter,system-ui,sans-serif;font-weight:700;font-size:{FS}px;letter-spacing:-0.5px}}
.wm{{font-family:'RInter',Inter,system-ui,sans-serif;font-size:24px;letter-spacing:-0.4px}}
.s{{font-family:'RInter',Inter,system-ui,sans-serif;font-weight:500}}
.m{{font-family:'RMono','JetBrains Mono',ui-monospace,monospace;font-weight:700}}
</style>"""

# ---- 1. aşama: genişlikleri Chrome'da ölç -----------------------------
def measure():
    from playwright.sync_api import sync_playwright
    body = "".join(line_text(i, a, b) for i, (a, b) in enumerate(LINES))
    pill_t = f'<text id="pill" x="0" y="20" class="s" font-size="12.5">{esc(PILL)}</text>'
    wm = '<text id="wm" x="0" y="40" class="wm"><tspan font-weight="700">RPP</tspan></text>'
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}">{STYLE}{body}{pill_t}{wm}</svg>'
    with sync_playwright() as p:
        chrome = os.environ.get("CHROME_PATH")
        b = p.chromium.launch(executable_path=chrome or None)
        pg = b.new_page()
        pg.set_content(f"<html><body style='margin:0'>{svg}</body></html>")
        pg.wait_for_timeout(400)
        res = pg.evaluate(
            """(n) => { const out = {lines: []};
              for (let i = 0; i < n; i++) { const t = document.getElementById('l'+i);
                const c = t.getNumberOfChars(); const w = [0];
                for (let k = 1; k <= c; k++) w.push(t.getSubStringLength(0, k));
                out.lines.push(w); }
              out.pill = document.getElementById('pill').getComputedTextLength();
              out.rpp = document.getElementById('wm').getComputedTextLength();
              out.fontOk = document.fonts.check("700 30px RInter");
              return out; }""",
            len(LINES),
        )
        b.close()
    return res

# ---- 2. aşama: animasyonlu SVG ----------------------------------------
def kt(t):
    return f"{max(0.0, min(1.0, t / T)):.5f}"

def build(m):
    widths = m["lines"]
    slot = T / len(LINES)
    TYPE, ERASE = 0.055, 0.018
    clip_anims, cursor_events = [], []
    for i, w in enumerate(widths):
        n = len(w) - 1
        s = i * slot + 0.15
        ev = [(0.0, 0.0)]
        for k in range(1, n + 1):
            ev.append((s + k * TYPE, w[k]))
        hold_end = i * slot + slot - 0.62
        for k in range(n - 1, -1, -1):
            ev.append((hold_end + (n - k) * ERASE, w[k]))
        # aynı anı tekrar etme, sıralı
        ev = sorted(dict(ev).items())
        clip_anims.append(ev)
        cursor_events += [(t, v) for t, v in ev if t > 0 or i == 0]
    cursor_events = sorted(dict(cursor_events).items())

    defs, texts = [], []
    for i, ((a, b), ev) in enumerate(zip(LINES, clip_anims)):
        vals = ";".join(f"{v + 3:.2f}" if v > 0 else "0" for _, v in ev)
        keys = ";".join(kt(t) for t, _ in ev)
        defs.append(
            f'<clipPath id="c{i}"><rect x="{TX - 3}" y="{TY - 40}" width="0" height="54">'
            f'<animate attributeName="width" values="{vals}" keyTimes="{keys}" dur="{T}s" '
            f'calcMode="discrete" repeatCount="indefinite"/></rect></clipPath>'
        )
        texts.append(line_text(i, a, b, f'clip-path="url(#c{i})"'))
    cvals = ";".join(f"{TX + v + 3:.2f}" for _, v in cursor_events)
    ckeys = ";".join(kt(t) for t, _ in cursor_events)
    cursor = (
        f'<rect x="{TX}" y="{TY - 30}" width="3" height="38" rx="1.5" fill="#3B82F6">'
        f'<animate attributeName="x" values="{cvals}" keyTimes="{ckeys}" dur="{T}s" calcMode="discrete" repeatCount="indefinite"/>'
        f'<animate attributeName="opacity" values="1;0" keyTimes="0;0.5" dur="1s" calcMode="discrete" repeatCount="indefinite"/></rect>'
    )

    # geo-grid
    cells = []
    c = 2
    for r in range(5):
        for col in range(5):
            cx, cy = GX0 + col * GS, GY0 + r * GS
            ring = max(abs(r - c), abs(col - c))
            d = ring * 0.45 + ((r * 7 + col * 3) % 5) * 0.06
            t1, t2 = 1.3 + d, 10.4 + d * 0.5
            b0, a0 = BEFORE[r][col], AFTER[r][col]
            cb, ca = rank_color(b0), rank_color(a0)
            keys = ";".join(kt(x) for x in (0, t1, t1 + 0.35, t2, t2 + 0.3, T))
            fills = ";".join((cb, cb, ca, ca, cb, cb))
            fade_out = "1;1;0;0;1;1"
            fade_in = "0;0;1;1;0;0"
            fsz = 9.5 if len(b0) > 2 else 11
            cells.append(
                f'<circle cx="{cx}" cy="{cy}" r="{GR}" fill="{cb}">'
                f'<animate attributeName="fill" values="{fills}" keyTimes="{keys}" dur="{T}s" repeatCount="indefinite"/></circle>'
                f'<text x="{cx}" y="{cy + 3.8}" text-anchor="middle" class="m" font-size="{fsz}" fill="#fff">{b0}'
                f'<animate attributeName="opacity" values="{fade_out}" keyTimes="{keys}" dur="{T}s" repeatCount="indefinite"/></text>'
                f'<text x="{cx}" y="{cy + 3.8}" text-anchor="middle" class="m" font-size="11" fill="#fff" opacity="0">{a0}'
                f'<animate attributeName="opacity" values="{fade_in}" keyTimes="{keys}" dur="{T}s" repeatCount="indefinite"/></text>'
            )
    ccx, ccy = GX0 + 2 * GS, GY0 + 2 * GS
    pulse = (
        f'<circle cx="{ccx}" cy="{ccy}" r="{GR}" fill="none" stroke="#3B82F6" stroke-width="2">'
        f'<animate attributeName="r" values="{GR};{GR + 9}" dur="2s" repeatCount="indefinite"/>'
        f'<animate attributeName="opacity" values="0.9;0" dur="2s" repeatCount="indefinite"/></circle>'
    )
    px, py, pw, ph = PANEL
    roads = (
        f'<g stroke="#1E2B40" stroke-width="6" fill="none" stroke-linecap="round" opacity="0.9">'
        f'<path d="M{px} {py + 70} C {px + 70} {py + 60}, {px + 120} {py + 120}, {px + pw} {py + 104}"/>'
        f'<path d="M{px + 92} {py} C {px + 100} {py + 70}, {px + 70} {py + 140}, {px + 84} {py + ph}"/>'
        f'<path d="M{px} {py + 168} L {px + pw} {py + 150}" stroke-width="4"/></g>'
    )

    pill_w = m["pill"] + 40
    rpp_w = m["rpp"]

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t">
<title id="t">RPP Agency — Google Haritalar SEO, web tasarım, Google Ads ve GEO</title>
{STYLE}
<defs>
<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0A1628"/><stop offset="1" stop-color="#0D1B30"/></linearGradient>
<radialGradient id="glowO" cx="0.62" cy="0.5" r="0.42"><stop offset="0" stop-color="#F97316" stop-opacity="0.16"/><stop offset="1" stop-color="#F97316" stop-opacity="0"/></radialGradient>
<radialGradient id="glowB" cx="0.08" cy="0.0" r="0.55"><stop offset="0" stop-color="#2563EB" stop-opacity="0.22"/><stop offset="1" stop-color="#2563EB" stop-opacity="0"/></radialGradient>
<clipPath id="card"><rect width="{W}" height="{H}" rx="18"/></clipPath>
<clipPath id="panel"><rect x="{px}" y="{py}" width="{pw}" height="{ph}" rx="14"/></clipPath>
{"".join(defs)}
</defs>
<g clip-path="url(#card)">
<rect width="{W}" height="{H}" fill="url(#bg)"/>
<rect width="{W}" height="{H}" fill="url(#glowO)"/>
<rect width="{W}" height="{H}" fill="url(#glowB)"/>
</g>
<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="18" fill="none" stroke="#FFFFFF" stroke-opacity="0.08"/>

<text x="{TX}" y="62" class="wm" fill="#FFFFFF"><tspan font-weight="700">RPP</tspan><tspan font-weight="300" fill="#CBD5E1" dx="5">Agency</tspan></text>

<g transform="translate({TX},{82})">
<rect width="{pill_w:.1f}" height="26" rx="13" fill="#FFFFFF" fill-opacity="0.05" stroke="#FFFFFF" stroke-opacity="0.12"/>
<circle cx="15" cy="13" r="3.5" fill="#10B981"/>
<circle cx="15" cy="13" r="3.5" fill="none" stroke="#10B981" stroke-width="1.5"><animate attributeName="r" values="3.5;9" dur="2s" repeatCount="indefinite"/><animate attributeName="opacity" values="0.8;0" dur="2s" repeatCount="indefinite"/></circle>
<text x="27" y="17.4" class="s" font-size="12.5" fill="#CBD5E1">{esc(PILL)}</text>
</g>

{"".join(texts)}
{cursor}

<text x="{TX}" y="194" class="s" font-size="14.5" fill="#94A3B8">{esc(SUB)}</text>
<text x="{TX}" y="230" class="m" font-size="12" fill="#3B82F6">{esc(FOOT)}</text>

<g clip-path="url(#panel)">
<rect x="{px}" y="{py}" width="{pw}" height="{ph}" fill="#0B1424"/>
{roads}
</g>
<rect x="{px + 0.5}" y="{py + 0.5}" width="{pw - 1}" height="{ph - 1}" rx="14" fill="none" stroke="#FFFFFF" stroke-opacity="0.10"/>
<text x="{px + 14}" y="{py + 24}" class="m" font-size="9.5" fill="#64748B" letter-spacing="0.6">{esc(GRID_LABEL)}</text>
{pulse}
{"".join(cells)}
</svg>'''
    return svg

if __name__ == "__main__":
    m = measure()
    print(json.dumps({"fontOk": m["fontOk"], "maxw": [round(w[-1], 1) for w in m["lines"]], "pill": m["pill"]}))
    out = ROOT / "rpp-banner.svg"
    out.write_text(build(m), encoding="utf-8")
    print(out, out.stat().st_size, "bytes")
