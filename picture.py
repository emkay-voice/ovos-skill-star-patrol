# Copyright 2026 emkay-voice
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""The bridge's control panel: the viewscreen with the quadrant, the gauges and
the galaxy map. Deep space blue, glowing orange and violet, cyan gauges and
rounded panels. One plain SVG, 800 x 500 - no scripts, no animation, no filters
- so it shows on every screen, the Mark II's too."""
import base64
import math

W, H = 800, 500
FONT = 'font-family="DejaVu Sans, Verdana, sans-serif"'
CYAN, ORANGE, VIOLET, RED, GREEN, GOLD = "#4de8ff", "#ff9a3c", "#a66bff", "#ff4f6d", "#5dffb0", "#ffd25e"
CONDITION = {"red": RED, "green": GREEN, "yellow": GOLD, "docked": CYAN}

DEFS = (
    '<defs>'
    '<linearGradient id="space" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#040820"/>'
    '<stop offset="0.6" stop-color="#0a1440"/><stop offset="1" stop-color="#120a3a"/></linearGradient>'
    '<radialGradient id="nebv" cx="0.5" cy="0.5" r="0.5"><stop offset="0" stop-color="#8b3dff" stop-opacity="0.45"/>'
    '<stop offset="1" stop-color="#8b3dff" stop-opacity="0"/></radialGradient>'
    '<radialGradient id="nebo" cx="0.5" cy="0.5" r="0.5"><stop offset="0" stop-color="#ff7a29" stop-opacity="0.32"/>'
    '<stop offset="1" stop-color="#ff7a29" stop-opacity="0"/></radialGradient>'
    '<radialGradient id="sun" cx="0.5" cy="0.5" r="0.5"><stop offset="0" stop-color="#fffbe0"/>'
    '<stop offset="0.35" stop-color="#ffd25e"/><stop offset="0.7" stop-color="#ff8a2a" stop-opacity="0.6"/>'
    '<stop offset="1" stop-color="#ff5a1a" stop-opacity="0"/></radialGradient>'
    '<radialGradient id="glowc" cx="0.5" cy="0.5" r="0.5"><stop offset="0" stop-color="#4de8ff" stop-opacity="0.55"/>'
    '<stop offset="1" stop-color="#4de8ff" stop-opacity="0"/></radialGradient>'
    '<radialGradient id="glowk" cx="0.5" cy="0.5" r="0.5"><stop offset="0" stop-color="#ff3d8b" stop-opacity="0.55"/>'
    '<stop offset="1" stop-color="#ff3d8b" stop-opacity="0"/></radialGradient>'
    '<radialGradient id="engine" cx="0.5" cy="0.5" r="0.5"><stop offset="0" stop-color="#fff2c0"/>'
    '<stop offset="0.5" stop-color="#ff9a3c"/><stop offset="1" stop-color="#ff9a3c" stop-opacity="0"/></radialGradient>'
    '<linearGradient id="panel" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#16205c" stop-opacity="0.92"/>'
    '<stop offset="1" stop-color="#0a0f36" stop-opacity="0.92"/></linearGradient>'
    '<linearGradient id="screen" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#071034"/>'
    '<stop offset="1" stop-color="#0b0a2e"/></linearGradient>'
    '<linearGradient id="title" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#ffb35c"/>'
    '<stop offset="0.55" stop-color="#ff6fa8"/><stop offset="1" stop-color="#a66bff"/></linearGradient>'
    '<linearGradient id="energy" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#ff6a2a"/>'
    '<stop offset="1" stop-color="#ffc35c"/></linearGradient>'
    '<linearGradient id="shield" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#2a8cff"/>'
    '<stop offset="1" stop-color="#4de8ff"/></linearGradient>'
    '<linearGradient id="hull" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffffff"/>'
    '<stop offset="1" stop-color="#9fc4ff"/></linearGradient>'
    '</defs>')


def _stars():
    out = []
    for i in range(90):
        x, y = (i * 131 + (i * i * 7) % 53) % W, (i * 197 + (i * 3) % 41) % H
        r = 0.5 + (i % 4) * 0.35
        out.append(f'<circle cx="{x}" cy="{y}" r="{r:.2f}" fill="#cfe0ff" fill-opacity="{0.25 + (i % 5) * 0.12:.2f}"/>')
    return "".join(out)


def _emkay(cx, cy, s=1.0, shields=0):
    """The starship Emkay: a round saucer with two eyes, a slim body and two glowing engines."""
    out = []
    if shields > 0:
        out.append(f'<circle cx="{cx}" cy="{cy}" r="{24 * s:.1f}" fill="url(#glowc)"/>'
                   f'<circle cx="{cx}" cy="{cy}" r="{21 * s:.1f}" fill="none" stroke="{CYAN}" stroke-opacity="0.55" stroke-width="1.5"/>')
    out.append(f'<g transform="translate({cx} {cy}) scale({s})">'
               '<circle cx="-7" cy="13" r="6" fill="url(#engine)"/><circle cx="7" cy="13" r="6" fill="url(#engine)"/>'
               '<rect x="-10" y="0" width="5" height="13" rx="2.5" fill="#cfe0ff"/>'
               '<rect x="5" y="0" width="5" height="13" rx="2.5" fill="#cfe0ff"/>'
               '<path d="M-3 -2 L3 -2 L4 10 L-4 10 Z" fill="#b8d0ff"/>'
               '<ellipse cx="0" cy="-6" rx="13" ry="10" fill="url(#hull)"/>'
               '<ellipse cx="0" cy="-6" rx="13" ry="10" fill="none" stroke="#ffffff" stroke-width="1"/>'
               '<circle cx="-4.5" cy="-7" r="2.6" fill="#0b1a4a"/><circle cx="4.5" cy="-7" r="2.6" fill="#0b1a4a"/>'
               f'<circle cx="-4.5" cy="-7" r="1.1" fill="{CYAN}"/><circle cx="4.5" cy="-7" r="1.1" fill="{CYAN}"/>'
               '</g>')
    return "".join(out)


def _krakon(cx, cy, power, s=1.0):
    """A Krakon ship: a sharp violet wedge with a hot red eye, and its energy under it."""
    bar = max(0.0, min(1.0, power / 300))
    return (f'<circle cx="{cx}" cy="{cy}" r="{22 * s:.1f}" fill="url(#glowk)"/>'
            f'<g transform="translate({cx} {cy}) scale({s})">'
            '<path d="M0 -15 L16 6 L7 3 L0 13 L-7 3 L-16 6 Z" fill="#5a1f9e"/>'
            f'<path d="M0 -15 L16 6 L7 3 L0 13 L-7 3 L-16 6 Z" fill="none" stroke="{VIOLET}" stroke-width="1.5"/>'
            '<path d="M0 -9 L5 1 L0 6 L-5 1 Z" fill="#ff3d6e"/><circle cx="0" cy="0" r="2" fill="#ffe0ea"/>'
            '</g>'
            f'<rect x="{cx - 14}" y="{cy + 18 * s:.1f}" width="28" height="3.5" rx="1.75" fill="#2a1240"/>'
            f'<rect x="{cx - 14}" y="{cy + 18 * s:.1f}" width="{28 * bar:.1f}" height="3.5" rx="1.75" fill="#ff4f8b"/>')


def _base(cx, cy):
    """A starbase: a cyan ring station with four arms."""
    return (f'<circle cx="{cx}" cy="{cy}" r="22" fill="url(#glowc)"/>'
            f'<circle cx="{cx}" cy="{cy}" r="13" fill="none" stroke="{CYAN}" stroke-width="3.5"/>'
            f'<circle cx="{cx}" cy="{cy}" r="13" fill="none" stroke="#e8fbff" stroke-width="1"/>'
            f'<rect x="{cx - 2}" y="{cy - 17}" width="4" height="34" rx="2" fill="#bff6ff"/>'
            f'<rect x="{cx - 17}" y="{cy - 2}" width="34" height="4" rx="2" fill="#bff6ff"/>'
            f'<circle cx="{cx}" cy="{cy}" r="5" fill="#e8fbff"/>')


def _sun(cx, cy):
    return f'<circle cx="{cx}" cy="{cy}" r="20" fill="url(#sun)"/><circle cx="{cx}" cy="{cy}" r="6.5" fill="#fffbe0"/>'


def _bar(x, y, w, h, frac, fill):
    frac = max(0.0, min(1.0, frac))
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{h / 2}" fill="#0a1238" stroke="#2c3c8a" stroke-width="1"/>'
            f'<rect x="{x + 2}" y="{y + 2}" width="{max(0.0, (w - 4) * frac):.1f}" height="{h - 4}" rx="{(h - 4) / 2}" fill="url(#{fill})"/>')


def _viewscreen(game, sx, sy, size, label_size=13):
    """The quadrant, 8 x 8 sectors, in a square at sx, sy."""
    from .engine import Q, quadrant_name
    g = game.g
    qx, qy = game.quadrant()
    cond = game.condition()
    cell = size / Q
    edge = RED if cond == "red" else CYAN
    out = [f'<rect x="{sx - 8}" y="{sy - 8}" width="{size + 16}" height="{size + 16}" rx="30" fill="url(#panel)" '
           f'stroke="{edge}" stroke-opacity="0.55" stroke-width="2"/>',
           f'<rect x="{sx}" y="{sy}" width="{size}" height="{size}" rx="22" fill="url(#screen)"/>']
    for i in range(1, Q):
        p = sx + i * cell
        out.append(f'<line x1="{p:.1f}" y1="{sy + 6}" x2="{p:.1f}" y2="{sy + size - 6}" stroke="{CYAN}" stroke-opacity="0.08"/>'
                   f'<line x1="{sx + 6}" y1="{p:.1f}" x2="{sx + size - 6}" y2="{p:.1f}" stroke="{CYAN}" stroke-opacity="0.08"/>')
    for i in range(Q):
        c = sx + i * cell + cell / 2
        out.append(f'<text x="{c:.1f}" y="{sy + size - 6}" {FONT} font-size="9" fill="{CYAN}" fill-opacity="0.35" text-anchor="middle">{i + 1}</text>'
                   f'<text x="{sx + 7}" y="{sy + i * cell + cell / 2 + 3:.1f}" {FONT} font-size="9" fill="{CYAN}" fill-opacity="0.35">{i + 1}</text>')
    ex, ey = g["ship"]
    shx, shy = sx + (ex - qx * Q) * cell + cell / 2, sy + (ey - qy * Q) * cell + cell / 2
    out.append(f'<clipPath id="view"><rect x="{sx}" y="{sy}" width="{size}" height="{size}" rx="22"/></clipPath><g clip-path="url(#view)">')
    for r in (60, 120, 180, 240):
        rr = r * size / 456
        out.append(f'<circle cx="{shx:.1f}" cy="{shy:.1f}" r="{rr:.0f}" fill="none" stroke="{CYAN}" stroke-opacity="{0.16 - r / 3000:.3f}" stroke-dasharray="3 7"/>')
    if cond == "red" and g.get("lost") != "destroyed":
        for kx, ky in game.in_quadrant("K"):
            tx, ty = sx + (kx - qx * Q) * cell + cell / 2, sy + (ky - qy * Q) * cell + cell / 2
            out.append(f'<line x1="{shx:.1f}" y1="{shy:.1f}" x2="{tx:.1f}" y2="{ty:.1f}" stroke="{RED}" stroke-opacity="0.45" '
                       f'stroke-width="1.4" stroke-dasharray="6 5"/>')
    out.append('</g>')
    k = size / 456
    for y in range(qy * Q, qy * Q + Q):
        for x in range(qx * Q, qx * Q + Q):
            what = game.at(x, y)
            cx, cy = sx + (x - qx * Q) * cell + cell / 2, sy + (y - qy * Q) * cell + cell / 2
            if what == "*":
                out.append(f'<g transform="translate({cx:.1f} {cy:.1f}) scale({k:.3f})">{_sun(0, 0)}</g>')
            elif what == "B":
                out.append(f'<g transform="translate({cx:.1f} {cy:.1f}) scale({k:.3f})">{_base(0, 0)}</g>')
            elif what == "K":
                out.append(_krakon(cx, cy, g["krakons"][f"{x},{y}"], 1.2 * k))
    if g.get("lost") != "destroyed":
        out.append(_emkay(shx, shy, 1.3 * k, g["shields"]))
    for cx, cy, a in ((sx, sy, 0), (sx + size, sy, 90), (sx + size, sy + size, 180), (sx, sy + size, 270)):
        out.append(f'<path d="M0 40 L0 18 A18 18 0 0 1 18 0 L40 0" transform="translate({cx} {cy}) rotate({a})" '
                   f'fill="none" stroke="{ORANGE}" stroke-width="3.5" stroke-linecap="round"/>')
    name = quadrant_name(qx, qy).upper()
    out.append(f'<rect x="{sx + 14}" y="{sy + 12}" width="{len(name) * label_size * 0.7 + 26:.0f}" height="{label_size + 11}" rx="{(label_size + 11) / 2}" '
               f'fill="#050a26" fill-opacity="0.75" stroke="{VIOLET}" stroke-opacity="0.6"/>'
               f'<text x="{sx + 27}" y="{sy + 17 + label_size}" {FONT} font-size="{label_size}" fill="#e9e2ff" letter-spacing="1">{name}</text>')
    if g.get("won") or g.get("lost"):
        text, fill = ("★ ★ ★", GOLD) if g.get("won") else ("GAME OVER", RED)
        out.append(f'<rect x="{sx + 40}" y="{sy + size / 2 - 44}" width="{size - 80}" height="88" rx="24" '
                   f'fill="#050a26" fill-opacity="0.85" stroke="{fill}" stroke-width="2"/>'
                   f'<text x="{sx + size / 2}" y="{sy + size / 2 + 15}" {FONT} font-size="42" font-weight="bold" '
                   f'fill="{fill}" text-anchor="middle">{text}</text>')
    return out


def _lamp(game, x, y, w, h=30, size=14):
    cond = game.condition()
    lamp = CONDITION[cond]
    label = game.words["say"]["hud_" + cond]
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{h / 2}" fill="{lamp}" fill-opacity="0.16" '
            f'stroke="{lamp}" stroke-width="1.6"/>'
            f'<circle cx="{x + h * 0.66:.1f}" cy="{y + h / 2}" r="{h * 0.2:.1f}" fill="{lamp}"/>'
            f'<circle cx="{x + h * 0.66:.1f}" cy="{y + h / 2}" r="{h * 0.37:.1f}" fill="{lamp}" fill-opacity="0.25"/>'
            f'<text x="{x + w / 2 + 8}" y="{y + h / 2 + size * 0.36:.1f}" {FONT} font-size="{size}" font-weight="bold" fill="{lamp}" '
            f'text-anchor="middle" letter-spacing="2">{label}</text>')


def _gauges(game, x, y, w, gap=46, label=11, value=14, bar=14):
    from .engine import ENERGY
    g, say = game.g, game.words["say"]
    out = []
    for i, (name, val, frac, fill) in enumerate([
            (say["hud_energy"], g["energy"], g["energy"] / ENERGY, "energy"),
            (say["hud_shields"], g["shields"], g["shields"] / 1500, "shield")]):
        yy = y + i * gap
        out.append(f'<text x="{x}" y="{yy + label}" {FONT} font-size="{label}" fill="{CYAN}" letter-spacing="2">{name}</text>'
                   f'<text x="{x + w}" y="{yy + label}" {FONT} font-size="{value}" font-weight="bold" fill="#ffffff" text-anchor="end">{val}</text>')
        out.append(_bar(x, yy + label + 6, w, bar, frac, fill))
    return out


def _torpedoes(game, x, y, w, label=11, h=10):
    from .engine import TORPEDOES
    g, say = game.g, game.words["say"]
    out = [f'<text x="{x}" y="{y + label}" {FONT} font-size="{label}" fill="{CYAN}" letter-spacing="2">{say["hud_torpedoes"]}</text>']
    step = w / TORPEDOES
    for i in range(TORPEDOES):
        on = i < g["torpedoes"]
        out.append(f'<rect x="{x + i * step:.1f}" y="{y + label + 8}" width="{step - 6:.1f}" height="{h}" rx="{h / 2}" '
                   f'fill="{ORANGE if on else "#1a2350"}" stroke="{ORANGE}" stroke-opacity="{0.9 if on else 0.35}"/>')
    return out


def _galaxy(game, x, y, ms, label=11):
    from .engine import Q
    g, say = game.g, game.words["say"]
    qx, qy = game.quadrant()
    k = ms / 23
    out = [f'<text x="{x}" y="{y - 6}" {FONT} font-size="{label}" fill="{CYAN}" letter-spacing="2">{say["hud_galaxy"]}</text>']
    known = set(g["known"])
    for yy in range(Q):
        for xx in range(Q):
            px, py = x + xx * ms, y + yy * ms
            key = f"{xx},{yy}"
            out.append(f'<rect x="{px:.1f}" y="{py:.1f}" width="{ms - 3:.1f}" height="{ms - 3:.1f}" rx="{6 * k:.1f}" '
                       f'fill="{"#132062" if key in known else "#0a1030"}"/>')
            if key in known:
                c = game.counts((xx, yy))
                for n in range(min(c["K"], 3)):
                    out.append(f'<circle cx="{px + (6 + n * 5) * k:.1f}" cy="{py + 7 * k:.1f}" r="{2.4 * k:.1f}" fill="#ff4f8b"/>')
                if c["B"]:
                    out.append(f'<circle cx="{px + ms - 9 * k:.1f}" cy="{py + ms - 9 * k:.1f}" r="{3.2 * k:.1f}" fill="none" '
                               f'stroke="{CYAN}" stroke-width="1.6"/>')
            if (xx, yy) == (qx, qy):
                out.append(f'<rect x="{px - 1.5:.1f}" y="{py - 1.5:.1f}" width="{ms:.1f}" height="{ms:.1f}" rx="{7 * k:.1f}" fill="none" '
                           f'stroke="{ORANGE}" stroke-width="2.2"/>')
    return out


def _numbers(game, x, y, gap=66, label=8.5, big=22, small=14):
    g, say = game.g, game.words["say"]
    out = []
    for i, (name, value) in enumerate([(say["hud_krakons"], f'{len(g["krakons"])}'),
                                       (say["hud_days"], f'{max(0, g["end"] - g["date"]):.1f}'.replace(".", say["decimal"])),
                                       (say["hud_date"], f'{g["date"]:.1f}'.replace(".", say["decimal"]))]):
        yy = y + i * gap
        out.append(f'<text x="{x}" y="{yy}" {FONT} font-size="{label}" fill="{CYAN}">{name}</text>'
                   f'<text x="{x}" y="{yy + big + 4}" {FONT} font-size="{big if i < 2 else small}" font-weight="bold" '
                   f'fill="{ORANGE if i == 0 else "#ffffff"}">{value}</text>')
    return out


def compose(game, title="STAR PATROL", portrait=False):
    """The SVG of the bridge as it is now: 800 x 500 lying, or 480 x 960 standing."""
    return _portrait(game, title) if portrait else _landscape(game, title)


def _landscape(game, title):
    from .engine import Q
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">', DEFS,
           f'<rect width="{W}" height="{H}" fill="url(#space)"/>',
           '<ellipse cx="640" cy="90" rx="260" ry="170" fill="url(#nebv)"/>',
           '<ellipse cx="120" cy="430" rx="240" ry="150" fill="url(#nebo)"/>', _stars()]
    out += _viewscreen(game, 22, 22, 456)
    rx, rw = 500, 280
    out.append(f'<rect x="{rx}" y="14" width="{rw}" height="472" rx="30" fill="url(#panel)" stroke="{VIOLET}" '
               f'stroke-opacity="0.5" stroke-width="2"/>')
    out.append(f'<text x="{rx + rw / 2}" y="52" {FONT} font-size="27" font-weight="bold" fill="url(#title)" '
               f'text-anchor="middle" letter-spacing="3">{title.upper()}</text>')
    out.append(_lamp(game, rx + 24, 66, rw - 48))
    gx = rx + 24
    out += _gauges(game, gx, 112, rw - 48)
    out += _torpedoes(game, gx, 206, rw - 48)
    out += _galaxy(game, gx, 258, 23)
    out += _numbers(game, gx + Q * 23 + 8, 270)
    out.append("</svg>")
    return "".join(out)


PW, PH = 480, 960


def _portrait(game, title):
    """Standing: title and alarm on top, the viewscreen in the full width, the gauges,
    then the galaxy map with the numbers beside it."""
    from .engine import Q
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {PW} {PH}" width="{PW}" height="{PH}">', DEFS,
           f'<rect width="{PW}" height="{PH}" fill="url(#space)"/>',
           '<ellipse cx="380" cy="120" rx="240" ry="200" fill="url(#nebv)"/>',
           '<ellipse cx="90" cy="820" rx="240" ry="200" fill="url(#nebo)"/>', _stars()]
    out.append(f'<text x="{PW / 2}" y="46" {FONT} font-size="32" font-weight="bold" fill="url(#title)" '
               f'text-anchor="middle" letter-spacing="4">{title.upper()}</text>')
    out.append(_lamp(game, 24, 62, PW - 48, h=36, size=17))
    out += _viewscreen(game, 24, 118, PW - 48, label_size=15)
    py = 118 + PW - 48 + 22                                    # under the viewscreen
    out.append(f'<rect x="14" y="{py}" width="{PW - 28}" height="{PH - py - 12}" rx="28" fill="url(#panel)" '
               f'stroke="{VIOLET}" stroke-opacity="0.5" stroke-width="2"/>')
    x, w = 36, PW - 72
    out += _gauges(game, x, py + 14, w, gap=46, label=14, value=18, bar=16)
    out += _torpedoes(game, x, py + 108, w, label=14, h=12)
    ms = 24
    gy = py + 170
    out += _galaxy(game, x, gy, ms, label=14)
    out += _numbers(game, x + Q * ms + 18, gy + 14, gap=60, label=12, big=26, small=18)
    out.append("</svg>")
    return "".join(out)


def data_url(svg):
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode("utf-8")).decode("ascii")
