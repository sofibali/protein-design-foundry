"""The identity mark: the foundry as one round.

Three outputs, one source, so the drawing cannot drift into three hands:

  static/foundry-mark.svg   the figure with the name, for standalone use
  static/foundry-loop.svg   the same drawing wordless, for the page masthead
                            where the h1 already carries the name
  _card-flat.svg            an intermediate with the light palette written out
                            as plain hex, because the share card has to be a
                            raster and librsvg supports neither custom
                            properties nor context-stroke on a marker

To rebuild all three and re-render the card:

    MARK_OUT=static python3 -I scripts/make_mark.py
    convert -background "#f5f7f7" -density 300 static/_card-flat.svg \
        -resize 1200x627 -depth 8 -strip static/foundry-card.png
    rm static/_card-flat.svg

1200x627 is the Open Graph size, and the drawing is laid out at 440x230 so the
ratio is already 1.91:1 and nothing is cropped. Colours are the site's own
tokens from static/css/main.css; the two SVGs carry a prefers-color-scheme
block so they follow the page, and the PNG is light-mode only because a share
card has no theme to follow.
"""

import os

STACK   = 'ui-monospace,"SF Mono",Menlo,Consolas,monospace'
WEIGHT  = 500
TRACK   = -0.4
SIZE    = 20

HOLLOW = [(64,44),(80,44),(96,44),(112,44),(128,44),(80,61),(96,61),(112,61),(96,78)]
FILLED = [(80,104),(96,104),(112,104)]
BOXES  = [178,236,294]
LANE   = [(352,True),(330,False),(308,False),(286,True)]

def hairpin(c):
    return (f'<line class="mk-a" x1="{c-8}" y1="120" x2="{c-8}" y2="103"/>'
            f'<polygon class="mk-f" points="{c-11.5},103 {c-4.5},103 {c-8},98"/>'
            f'<path class="mk-a" d="M{c-8},98 C{c-8},90 {c+8},90 {c+8},98"/>'
            f'<line class="mk-a" x1="{c+8}" y1="98" x2="{c+8}" y2="113"/>'
            f'<polygon class="mk-f" points="{c+4.5},113 {c+11.5},113 {c+8},118"/>')

def helix(c):
    return (f'<path class="mk-a" d="M{c-8},96 C{c+8},96 {c+8},103 {c-8},103 '
            f'C{c+8},103 {c+8},110 {c-8},110 C{c+8},110 {c+8},117 {c-8},117"/>')

def alphabeta(c):
    return (f'<line class="mk-a" x1="{c-12}" y1="120" x2="{c-12}" y2="101"/>'
            f'<polygon class="mk-f" points="{c-15.5},101 {c-8.5},101 {c-12},96"/>'
            f'<path class="mk-a" d="M{c-12},96 C{c-12},89 {c+2},89 {c+2},99"/>'
            f'<path class="mk-a" d="M{c+2},99 C{c+15},99 {c+15},105.5 {c+2},105.5 '
            f'C{c+15},105.5 {c+15},112 {c+2},112 C{c+15},112 {c+15},118.5 {c+2},118.5"/>')

FOLDS = [hairpin, helix, alphabeta]

def head(x, y, d, cls):
    """Solid arrowhead, 8 wide across the base, 6 long. d is r, l or down."""
    if d == "r":
        pts = f'{x-6},{y-4} {x-6},{y+4} {x},{y}'
    elif d == "l":
        pts = f'{x+6},{y-4} {x+6},{y+4} {x},{y}'
    else:
        pts = f'{x-4},{y-6} {x+4},{y-6} {x},{y}'
    return f'<polygon class="{cls}" points="{pts}"/>'

def build(with_name=True, mode="themed"):
    p = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 440 230" '
         'width="880" height="460" role="img">',
         '<title>UCSF Protein Design Foundry</title>',
         '<desc>Nine hollow circles taper from a row of five to one; three filled survivors pass '
         'into three sealed boxes on a shared track, holding a beta hairpin, a helix and a '
         'connected strand-and-helix unit. A lane returns underneath carrying a mix of filled and '
         'hollow circles and rises to the circles again.</desc>']
    flat = mode == "flat"
    if mode == "inline":
        p = ['<svg class="mark" viewBox="0 0 440 230" aria-hidden="true">']
        p.append('<style>'
                 '.mk-l{fill:none;stroke:var(--ink-dim);stroke-width:1.2}'
                 '.mk-lw{fill:none;stroke:var(--ink-dim);stroke-width:1.5}'
                 '.mk-lf{fill:var(--ink-dim)}'
                 '.mk-a{fill:none;stroke:var(--accent);stroke-width:1.8;stroke-linecap:round}'
                 '.mk-aw{fill:none;stroke:var(--accent);stroke-width:1.5}'
                 '.mk-f{fill:var(--accent)}'
                 '</style>')
    elif flat:
        p.append('<style>'
                 '.mk-l{fill:none;stroke:#5a6568;stroke-width:1.2}'
                 '.mk-lw{fill:none;stroke:#5a6568;stroke-width:1.5}'
                 '.mk-lf{fill:#5a6568}'
                 '.mk-a{fill:none;stroke:#0b7a6e;stroke-width:1.8;stroke-linecap:round}'
                 '.mk-aw{fill:none;stroke:#0b7a6e;stroke-width:1.5}'
                 '.mk-f{fill:#0b7a6e}'
                 f'.mk-n{{fill:#14191b;font-family:{STACK};font-weight:{WEIGHT};'
                 f'font-size:{SIZE}px;letter-spacing:{TRACK}px}}'
                 '</style>')
    else:
        p.append('<style>'
                 ':root{--line:#5a6568;--accent:#0b7a6e;--ink:#14191b}'
                 '@media (prefers-color-scheme:dark){'
                 ':root{--line:#93a3a4;--accent:#4fd0bd;--ink:#e6edec}}'
                 '.mk-l{fill:none;stroke:var(--line);stroke-width:1.2}'
                 '.mk-lw{fill:none;stroke:var(--line);stroke-width:1.5}'
                 '.mk-lf{fill:var(--line)}'
                 '.mk-a{fill:none;stroke:var(--accent);stroke-width:1.8;stroke-linecap:round}'
                 '.mk-aw{fill:none;stroke:var(--accent);stroke-width:1.5}'
                 '.mk-f{fill:var(--accent)}'
                 f'.mk-n{{fill:var(--ink);font:{WEIGHT} {SIZE}px {STACK};letter-spacing:{TRACK}px}}'
                 '</style>')
    for x, y in HOLLOW:
        p.append(f'<circle class="mk-l" cx="{x}" cy="{y}" r="4.5"/>')
    for x, y in FILLED:
        p.append(f'<circle class="mk-f" cx="{x}" cy="{y}" r="4.5"/>')
    p.append('<line class="mk-aw" x1="124" y1="104" x2="166" y2="104"/>')
    p.append(head(172, 104, "r", "mk-f"))
    for bx, fold in zip(BOXES, FOLDS):
        p.append(f'<rect class="mk-l" x="{bx}" y="82" width="44" height="44" rx="7"/>')
        p.append(fold(bx + 22))
        p.append(f'<line class="mk-l" x1="{bx+22}" y1="126" x2="{bx+22}" y2="140"/>')
    p.append('<line class="mk-lw" x1="168" y1="140" x2="370" y2="140"/>')
    if with_name:
        p.append(f'<text class="mk-n" x="40" y="182">UCSF Protein Design Foundry</text>')
    p.append('<path class="mk-l" d="M370,140 C412,140 428,156 428,174 C428,192 414,206 394,206 '
             'L376,206"/>')
    p.append(head(370, 206, "l", "mk-lf"))
    for x, fill in LANE:
        p.append(f'<circle class="mk-{"f" if fill else "l"}" cx="{x}" cy="206" r="4.5"/>')
    p.append('<path class="mk-l" d="M268,206 L40,206 C28,206 20,198 20,188 L20,32 C20,25 25,20 32,20 '
             'L96,20 L96,26"/>')
    p.append(head(96, 32, "d", "mk-lf"))
    p.append('</svg>')
    return "\n".join(p)

TARGETS = {
    "foundry-mark.svg": dict(with_name=True,  mode="themed"),
    "foundry-loop.svg": dict(with_name=False, mode="themed"),
    "_card-flat.svg":   dict(with_name=True,  mode="flat"),
}
out = os.environ.get("MARK_OUT", os.path.dirname(os.path.abspath(__file__)))
for fname, kw in TARGETS.items():
    path = os.path.join(out, fname)
    open(path, "w").write(build(**kw))
    print(path, os.path.getsize(path), "bytes")

# The masthead copy is written straight into the page between two markers.
# It cannot be an <img>: the site carries a manual data-theme override as well
# as the OS preference, and an SVG loaded through <img> is a separate document
# that sees neither the attribute nor the page's custom properties. Inlined, it
# reads --ink-dim and --accent from the page and follows both.
START = "<!-- MARK:START generated by scripts/make_mark.py - do not hand-edit -->"
END = "<!-- MARK:END -->"
page = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                    "pages", "foundry.html")
if os.path.exists(page):
    html = open(page, encoding="utf-8").read()
    if START in html and END in html:
        pre, rest = html.split(START, 1)
        _, tail = rest.split(END, 1)
        svg = build(with_name=False, mode="inline")
        html = pre + START + "\n    " + svg + "\n    " + END + tail
        open(page, "w", encoding="utf-8").write(html)
        print(page, "masthead refreshed")
    else:
        print(page, "has no MARK markers - masthead left alone")
