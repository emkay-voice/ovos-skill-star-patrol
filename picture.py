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


def compose(game, title="STAR PATROL"):
    """The SVG of the bridge as it is now."""
    from .engine import Q, ENERGY, TORPEDOES, quadrant_name
    g = game.g
    say = game.words["say"]
    qx, qy = game.quadrant()
    cond = game.condition()
    lamp = CONDITION[cond]
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">', DEFS,
           f'<rect width="{W}" height="{H}" fill="url(#space)"/>',
           '<ellipse cx="640" cy="90" rx="260" ry="170" fill="url(#nebv)"/>',
           '<ellipse cx="120" cy="430" rx="240" ry="150" fill="url(#nebo)"/>', _stars()]
    # -- the viewscreen: this quadrant, 8 x 8 sectors
    sx, sy, size = 22, 22, 456
    cell = size / Q
    edge = RED if cond == "red" else CYAN
    out.append(f'<rect x="{sx - 8}" y="{sy - 8}" width="{size + 16}" height="{size + 16}" rx="30" fill="url(#panel)" '
               f'stroke="{edge}" stroke-opacity="0.55" stroke-width="2"/>')
    out.append(f'<rect x="{sx}" y="{sy}" width="{size}" height="{size}" rx="22" fill="url(#screen)"/>')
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
        out.append(f'<circle cx="{shx:.1f}" cy="{shy:.1f}" r="{r}" fill="none" stroke="{CYAN}" stroke-opacity="{0.16 - r / 3000:.3f}" stroke-dasharray="3 7"/>')
    if cond == "red" and g.get("lost") != "destroyed":
        for kx, ky in game.in_quadrant("K"):
            tx, ty = sx + (kx - qx * Q) * cell + cell / 2, sy + (ky - qy * Q) * cell + cell / 2
            out.append(f'<line x1="{shx:.1f}" y1="{shy:.1f}" x2="{tx:.1f}" y2="{ty:.1f}" stroke="{RED}" stroke-opacity="0.45" '
                       f'stroke-width="1.4" stroke-dasharray="6 5"/>')
    out.append('</g>')
    for y in range(qy * Q, qy * Q + Q):
        for x in range(qx * Q, qx * Q + Q):
            what = game.at(x, y)
            cx, cy = sx + (x - qx * Q) * cell + cell / 2, sy + (y - qy * Q) * cell + cell / 2
            if what == "*":
                out.append(_sun(cx, cy))
            elif what == "B":
                out.append(_base(cx, cy))
            elif what == "K":
                out.append(_krakon(cx, cy, g["krakons"][f"{x},{y}"], 1.2))
    if g.get("lost") != "destroyed":
        out.append(_emkay(shx, shy, 1.3, g["shields"]))
    # orange corner brackets
    for cx, cy, a in ((sx, sy, 0), (sx + size, sy, 90), (sx + size, sy + size, 180), (sx, sy + size, 270)):
        out.append(f'<path d="M0 40 L0 18 A18 18 0 0 1 18 0 L40 0" transform="translate({cx} {cy}) rotate({a})" '
                   f'fill="none" stroke="{ORANGE}" stroke-width="3.5" stroke-linecap="round"/>')
    out.append(f'<rect x="{sx + 14}" y="{sy + 12}" width="{len(quadrant_name(qx, qy)) * 9 + 26}" height="24" rx="12" '
               f'fill="#050a26" fill-opacity="0.75" stroke="{VIOLET}" stroke-opacity="0.6"/>'
               f'<text x="{sx + 27}" y="{sy + 29}" {FONT} font-size="13" fill="#e9e2ff" letter-spacing="1">{quadrant_name(qx, qy).upper()}</text>')
    # -- the right side: title, condition, gauges
    rx, rw = 500, 280
    out.append(f'<rect x="{rx}" y="14" width="{rw}" height="472" rx="30" fill="url(#panel)" stroke="{VIOLET}" '
               f'stroke-opacity="0.5" stroke-width="2"/>')
    out.append(f'<text x="{rx + rw / 2}" y="52" {FONT} font-size="27" font-weight="bold" fill="url(#title)" '
               f'text-anchor="middle" letter-spacing="3">{title.upper()}</text>')
    label = say["hud_" + cond]
    out.append(f'<rect x="{rx + 24}" y="66" width="{rw - 48}" height="30" rx="15" fill="{lamp}" fill-opacity="0.16" '
               f'stroke="{lamp}" stroke-width="1.6"/>'
               f'<circle cx="{rx + 44}" cy="81" r="6" fill="{lamp}"/><circle cx="{rx + 44}" cy="81" r="11" fill="{lamp}" fill-opacity="0.25"/>'
               f'<text x="{rx + rw / 2 + 8}" y="86" {FONT} font-size="14" font-weight="bold" fill="{lamp}" '
               f'text-anchor="middle" letter-spacing="2">{label}</text>')
    gx = rx + 24
    for i, (name, value, frac, fill) in enumerate([
            (say["hud_energy"], g["energy"], g["energy"] / ENERGY, "energy"),
            (say["hud_shields"], g["shields"], g["shields"] / 1500, "shield")]):
        y = 112 + i * 46
        out.append(f'<text x="{gx}" y="{y + 10}" {FONT} font-size="11" fill="{CYAN}" letter-spacing="2">{name}</text>'
                   f'<text x="{rx + rw - 24}" y="{y + 10}" {FONT} font-size="14" font-weight="bold" fill="#ffffff" text-anchor="end">{value}</text>')
        out.append(_bar(gx, y + 16, rw - 48, 14, frac, fill))
    y = 206
    out.append(f'<text x="{gx}" y="{y + 10}" {FONT} font-size="11" fill="{CYAN}" letter-spacing="2">{say["hud_torpedoes"]}</text>')
    for i in range(TORPEDOES):
        on = i < g["torpedoes"]
        out.append(f'<rect x="{gx + i * 23.2:.1f}" y="{y + 18}" width="17" height="10" rx="5" fill="{ORANGE if on else "#1a2350"}" '
                   f'stroke="{ORANGE}" stroke-opacity="{0.9 if on else 0.35}"/>')
    # -- the galaxy map, 8 x 8 quadrants
    my, ms = 258, 23
    out.append(f'<text x="{gx}" y="{my - 6}" {FONT} font-size="11" fill="{CYAN}" letter-spacing="2">{say["hud_galaxy"]}</text>')
    known = set(g["known"])
    for y in range(Q):
        for x in range(Q):
            px, py = gx + x * ms, my + y * ms
            k = f"{x},{y}"
            fill = "#132062" if k in known else "#0a1030"
            out.append(f'<rect x="{px}" y="{py}" width="{ms - 3}" height="{ms - 3}" rx="6" fill="{fill}"/>')
            if k in known:
                c = game.counts((x, y))
                for n in range(min(c["K"], 3)):
                    out.append(f'<circle cx="{px + 6 + n * 5}" cy="{py + 7}" r="2.4" fill="#ff4f8b"/>')
                if c["B"]:
                    out.append(f'<circle cx="{px + ms - 9}" cy="{py + ms - 9}" r="3.2" fill="none" stroke="{CYAN}" stroke-width="1.6"/>')
            if (x, y) == (qx, qy):
                out.append(f'<rect x="{px - 1.5}" y="{py - 1.5}" width="{ms}" height="{ms}" rx="7" fill="none" '
                           f'stroke="{ORANGE}" stroke-width="2.2"/>')
    # numbers beside the map
    nx = gx + Q * ms + 8
    for i, (name, value) in enumerate([(say["hud_krakons"], f'{len(g["krakons"])}'),
                                       (say["hud_days"], f'{max(0, g["end"] - g["date"]):.1f}'.replace(".", say["decimal"])),
                                       (say["hud_date"], f'{g["date"]:.1f}'.replace(".", say["decimal"]))]):
        y = my + 12 + i * 66
        out.append(f'<text x="{nx}" y="{y}" {FONT} font-size="8.5" fill="{CYAN}">{name}</text>'
                   f'<text x="{nx}" y="{y + 26}" {FONT} font-size="{22 if i < 2 else 14}" font-weight="bold" '
                   f'fill="{ORANGE if i == 0 else "#ffffff"}">{value}</text>')
    # -- the end
    if g.get("won") or g.get("lost"):
        text, fill = ("★ ★ ★", GOLD) if g.get("won") else ("GAME OVER", RED)
        out.append(f'<rect x="{sx + 40}" y="{sy + size / 2 - 44}" width="{size - 80}" height="88" rx="24" '
                   f'fill="#050a26" fill-opacity="0.85" stroke="{fill}" stroke-width="2"/>'
                   f'<text x="{sx + size / 2}" y="{sy + size / 2 + 15}" {FONT} font-size="42" font-weight="bold" '
                   f'fill="{fill}" text-anchor="middle">{text}</text>')
    out.append("</svg>")
    return "".join(out)


def data_url(svg):
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode("utf-8")).decode("ascii")
