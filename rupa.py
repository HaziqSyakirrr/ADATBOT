"""PART: WAN IMRAN. Look of the chat screen (rupa = appearance).

Everything is drawn here as SVG, so the look needs no internet and no image files.
- Page background: songket cloth with scattered flowers (bunga tabur).
- Banner: a kampung house at dusk with a wau bulan, edged with bamboo shoots (pucuk rebung).
The base colours are in .streamlit/config.toml.
"""
from urllib.parse import quote

GOLD = "#E9B949"
MAROON = "#4A0E1A"

# Songket patterns are woven thread by thread, so the motifs are drawn on a grid.
# This is the top left quarter of one flower. The rest is a mirror image.
FLOWER = ["......#",
          ".##..##",
          ".###.##",
          "..##.#.",
          "......#",
          ".###..#",
          "###.###"]
DIAMOND = ["...#",
           "..#.",
           ".#.#",
           "#.##"]


def _svg(width, height, body, extra=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
            f'viewBox="0 0 {width} {height}" {extra}>{body}</svg>')


def _url(svg):
    return f'url("data:image/svg+xml,{quote(svg)}")'


def _motif(quarter, cx, cy, size):
    """Mirror a quarter pattern into a full motif centred on (cx, cy)."""
    last = len(quarter) - 1
    cells = {(sx * (last - c), sy * (last - r))
             for r, row in enumerate(quarter) for c, mark in enumerate(row) if mark == "#"
             for sx in (1, -1) for sy in (1, -1)}
    return "".join(f"M{cx + x * size - size / 2:g} {cy + y * size - size / 2:g}h{size}v{size}h-{size}z"
                   for x, y in sorted(cells))


def _songket():
    path = _motif(FLOWER, 60, 60, 3)
    for x, y in ((0, 0), (120, 0), (0, 120), (120, 120)):
        path += _motif(DIAMOND, x, y, 3)
    return _svg(120, 120, f'<path d="{path}" fill="{GOLD}" fill-opacity=".3"/>', 'shape-rendering="crispEdges"')


def _pucuk_rebung():
    """One bamboo shoot: a stepped triangle with a smaller one inside."""
    path = ""
    for row in range(12):
        for x in range(-row, row + 1):
            edge = row - abs(x)
            if edge < 2 or (edge >= 4 and (row + x) % 2 == 0):
                path += f"M{(x + 12) * 2} {row * 2}h2v2h-2z"
    return _svg(48, 28, f'<path d="{path}M0 25h48v2h-48z" fill="{GOLD}"/>', 'shape-rendering="crispEdges"')


WAU = f"""
<path d="M0-62C10-48 10-34 0-22C-10-34-10-48 0-62z" fill="{GOLD}"/>
<path d="M-92-18C-60-52-26-46 0-26C26-46 60-52 92-18C58-8 28 2 0 2C-28 2-58-8-92-18z" fill="#C8202F" stroke="{GOLD}" stroke-width="4"/>
<path d="M-66-21C-46-36-26-32-10-18C-28-10-46-13-66-21zM66-21C46-36 26-32 10-18C28-10 46-13 66-21z" fill="#0F6B52" stroke="{GOLD}" stroke-width="2"/>
<path d="M0-24C9-8 9 22 0 42C-9 22-9-8 0-24z" fill="{GOLD}"/>
<path d="M-56 26C-46 60-22 74 0 74C22 74 46 60 56 26C40 42 20 46 0 40C-20 46-40 42-56 26z" fill="#C8202F" stroke="{GOLD}" stroke-width="4"/>
<g fill="{GOLD}"><circle cy="-13" r="5"/><circle cx="-38" cy="-23" r="5"/><circle cx="38" cy="-23" r="5"/>
<circle cy="58" r="6"/><circle cx="-24" cy="54" r="4"/><circle cx="24" cy="54" r="4"/></g>"""


def _palm(x, y, height, lean):
    top_x, top_y = x + lean, y - height
    fronds = "".join(
        f"M{top_x} {top_y}q{dx * .5:g} {dy - 22} {dx} {dy}q{-dx * .5:g} {-dy * .5 - 6:g} {-dx} {-dy}z"
        for dx, dy in ((-62, 12), (-50, -20), (-36, 38), (62, 12), (50, -20), (36, 38), (-8, -46)))
    return (f'<path d="M{x - 5} {y}Q{x} {y - height / 2:g} {top_x - 2} {top_y}h5Q{x + 9} {y - height / 2:g} {x + 6} {y}z{fronds}"/>')


def _kampung():
    house = """
<path d="M770 206L806 140H954L990 206z"/><path d="M800 146L786 122L812 140zM960 146L974 122L948 140z"/>
<path d="M788 206H972V262H788z"/><path d="M690 226L716 184H792V226z"/><path d="M704 226H790V262H704z"/>
<path d="M708 262h8v44h-8zM752 262h8v44h-8zM794 262h9v44h-9zM850 262h9v44h-9zM906 262h9v44h-9zM960 262h9v44h-9z"/>
<path d="M700 262L672 306H682L710 262z"/><path d="M680 290h24v4h-24zM688 277h20v4h-20z"/>"""
    windows = "".join(f'<path d="M{x} 218h24v32h-24z"/>' for x in (808, 868, 928)) + '<path d="M734 232h22v30h-22z"/>'
    bars = "".join(f"M{x + 11} 218h2v32h-2zM{x} 233h24v2h-24z" for x in (808, 868, 928))
    body = f"""
<defs><linearGradient id="s" x1="0" y1="0" x2=".55" y2="1"><stop offset="0" stop-color="#5A1020"/>
<stop offset=".45" stop-color="#8E1F2A"/><stop offset=".78" stop-color="#D4572B"/><stop offset="1" stop-color="#F2A640"/></linearGradient></defs>
<path d="M0 0h1200v320H0z" fill="url(#s)"/>
<circle cx="1040" cy="222" r="74" fill="#FFD777"/>
<path d="M0 290Q180 236 360 268T720 244T1010 262T1200 226V320H0z" fill="#8A2430"/>
<g fill="#2B0810"><path d="M0 306Q300 290 640 304T1200 298V320H0z"/>{house}{_palm(1082, 306, 150, 26)}{_palm(1130, 306, 104, -10)}</g>
<g fill="#FFC95C">{windows}</g><path d="{bars}" fill="#2B0810"/>
<path d="M724 92Q700 190 560 304" fill="none" stroke="#FFE3A3" stroke-width="1.5"/>
<g transform="translate(730 78) rotate(14) scale(.86)">{WAU}</g>"""
    return _svg(1200, 320, body, 'preserveAspectRatio="xMaxYMax slice"')


BOT_AVATAR = _svg(200, 200, f'<g transform="translate(100 96)">{WAU}</g>')

CSS = f"""<style>
.stApp {{ background: {MAROON} {_url(_songket())}; }}
[data-testid="stHeader"], [data-testid="stBottom"], [data-testid="stBottom"] > div {{ background: transparent; }}
[data-testid="stBottom"] {{ background: linear-gradient(transparent, {MAROON} 38%); }}
[data-testid="stMainBlockContainer"] {{ padding-top: 3.5rem; }}

.banner {{
  position: relative; overflow: hidden; min-height: 236px; box-sizing: border-box;
  padding: 34px 32px 60px; border: 2px solid {GOLD}; border-radius: 6px;
  background: {_url(_kampung())} right bottom / cover no-repeat;
}}
.banner::after {{
  content: ""; position: absolute; inset: auto 0 0; height: 28px;
  background: #5A1020 {_url(_pucuk_rebung())} center bottom / 48px 28px repeat-x;
}}
.banner h1 {{
  margin: 0; padding: 0; color: #FFF4E0; font: 700 3.5rem/1 "Source Serif", Georgia, serif; letter-spacing: .01em;
}}
.banner p {{ margin: 12px 0 0; max-width: 17rem; color: #FFF4E0; font-size: 1.05rem; line-height: 1.45; }}

[data-testid="stChatMessage"] {{
  background: #330812; border: 1px solid #96584A; border-radius: 4px 16px 16px 16px; padding: 1rem 1.15rem;
}}
[data-testid="stChatMessage"]:has([aria-label="Chat message from user"]) {{
  background: {GOLD}; border-color: {GOLD}; border-radius: 16px 4px 16px 16px;
  width: fit-content; max-width: 88%; margin-left: auto;
}}
[data-testid="stChatMessage"]:has([aria-label="Chat message from user"]) * {{ color: #33070F; }}
[data-testid="stChatMessageAvatarUser"], [data-testid="stChatMessageAvatarCustom"] {{ background: transparent; border: 0; }}
[data-testid="stChatMessage"] [data-testid="stCaptionContainer"] {{ color: #E9CDB4; opacity: 1; }}
[data-testid="stButton"] button:hover, [data-testid="stButton"] button:focus-visible {{ border-color: {GOLD}; color: {GOLD}; }}
[data-testid="stChatInput"] > div {{ border: 1px solid {GOLD}; }}
.limits {{ margin: 0; padding: 8px 12px; background: {MAROON}; color: #E9CDB4; font-size: .875rem; line-height: 1.5; }}

[data-testid="stSidebar"] {{ border-right: 2px solid {GOLD}; }}

@media (max-width: 640px) {{
  [data-testid="stMainBlockContainer"] {{ padding-top: 3.25rem; padding-bottom: .5rem; }}
  [data-testid="stBottomBlockContainer"] {{ padding-bottom: 1rem; }}
  [data-testid="stMainBlockContainer"] [data-testid="stVerticalBlock"] {{ gap: .6rem; }}
  .banner {{ min-height: 160px; padding: 16px 18px; background-position: 60% bottom; }}
  .banner h1 {{ font-size: 2.1rem; }}
  .banner p {{ display: none; }}  /* the welcome message says the same */
}}
</style>"""


def banner(tagline):
    return f'<div class="banner"><h1>ADATBOT</h1><p>{tagline}</p></div>'
