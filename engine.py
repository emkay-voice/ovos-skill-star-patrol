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

"""The game: the starship Emkay against the Krakons, after the 1971 space game.

The galaxy is 8 x 8 quadrants, each 8 x 8 sectors - one 64 x 64 grid, here.
In it: Krakon ships, stars and starbases. You fly ("course 3 warp 1", or
"fly up"), raise the shields ("shields 500"), fire lasers ("lasers 300" -
shared among the Krakons in the quadrant) and torpedoes ("torpedo course 2.5",
or just "torpedo" - the computer aims at the nearest Krakon). After you fire,
or fly away from them, the Krakons in the quadrant fire back at you: the
shields take it, and if they fail, the Emkay is lost. Next to a starbase you
dock - full energy and torpedoes. Destroy every Krakon before time runs out.

Courses are the old ones: 1 is right, 3 up, 5 left, 7 down, and every
number between (2.5 is half way between up-right and up).

The game is plain data (``g``), so it is saved as JSON and goes on later.
Nothing here speaks or draws: the texts come from the language's words."""
import math
import random
import re
import unicodedata

SIZE = 64                       # sectors across the galaxy; 8 quadrants of 8
Q = 8
ENERGY, TORPEDOES = 3000, 10
KRAKONS, BASES = 12, 3
DAYS = 40
START_DATE = 3100
#: course -> (dx, dy) on the grid, y down
COURSE_WAYS = {"right": 1, "up_right": 2, "up": 3, "up_left": 4, "left": 5, "down_left": 6, "down": 7, "down_right": 8}
STARS1 = ["Antares", "Rigel", "Procyon", "Vega", "Canopus", "Altair", "Sagittarius", "Pollux"]
STARS2 = ["Sirius", "Deneb", "Capella", "Betelgeuse", "Aldebaran", "Regulus", "Arcturus", "Spica"]


def normalize(text):
    text = unicodedata.normalize("NFKC", str(text or "")).lower()
    text = re.sub(r"(\d),(\d)", r"\1.\2", text)            # 2,5 -> 2.5
    return " ".join(re.sub(r"[^\w\s.]|(?<!\d)\.|\.(?!\d)", " ", text).split())


def vector(course):
    a = (course - 1) * math.pi / 4
    return math.cos(a), -math.sin(a)


def course_to(sx, sy, tx, ty):
    a = math.atan2(-(ty - sy), tx - sx)
    c = 1 + a / (math.pi / 4)
    return round(c + 8 if c < 1 else c, 1)


def quadrant_name(qx, qy):
    names = STARS1 if qx < 4 else STARS2
    return f"{names[qy]} {qx % 4 + 1}"


def new_game(seed=None):
    seed = random.randrange(1 << 30) if seed is None else seed
    rng = random.Random(seed)
    cells = {}
    quads = [(x, y) for x in range(Q) for y in range(Q)]

    def free_in(qx, qy):
        while True:
            x, y = qx * Q + rng.randrange(Q), qy * Q + rng.randrange(Q)
            if (x, y) not in cells:
                return x, y
    for qx, qy in quads:
        for _ in range(rng.randrange(0, 4)):
            cells[free_in(qx, qy)] = "*"
    start = rng.choice(quads)
    others = [q for q in quads if q != start]
    for q in rng.sample(others, BASES):
        cells[free_in(*q)] = "B"
    krakons = {}
    near = [q for q in others if abs(q[0] - start[0]) + abs(q[1] - start[1]) <= 4]
    places = rng.sample(near, min(4, len(near))) + rng.sample(others, KRAKONS)
    for q in places[:KRAKONS]:
        x, y = free_in(*q)
        cells[(x, y)] = "K"
        krakons[f"{x},{y}"] = rng.randrange(120, 300)
    ship = list(free_in(*start))
    return {"seed": seed, "ship": ship, "energy": ENERGY - 0, "shields": 0, "torpedoes": TORPEDOES,
            "date": START_DATE, "end": START_DATE + DAYS, "krakons": krakons, "total": len(krakons),
            "cells": {f"{x},{y}": c for (x, y), c in cells.items() if c != "K"},
            "known": [f"{start[0]},{start[1]}"], "docked": False, "won": False, "lost": "", "turn": 0}


class Game:
    """One game, played with one language's words."""

    def __init__(self, g, words):
        self.g = g
        self.words = words

    # -- the galaxy -------------------------------------------------------------

    def at(self, x, y):
        key = f"{x},{y}"
        if key in self.g["krakons"]:
            return "K"
        return self.g["cells"].get(key, "")

    def quadrant(self, pos=None):
        x, y = pos or self.g["ship"]
        return x // Q, y // Q

    def in_quadrant(self, kind, q=None):
        qx, qy = q or self.quadrant()
        out = []
        for y in range(qy * Q, qy * Q + Q):
            for x in range(qx * Q, qx * Q + Q):
                if self.at(x, y) == kind:
                    out.append((x, y))
        return out

    def counts(self, q):
        return {k: len(self.in_quadrant(k, q)) for k in "KB*"}

    def distance(self, x, y):
        sx, sy = self.g["ship"]
        return math.hypot(x - sx, y - sy)

    def _rng(self):
        self.g["turn"] += 1
        return random.Random(self.g["seed"] * 104729 + self.g["turn"])

    def _dock(self):
        sx, sy = self.g["ship"]
        docked = any(self.at(sx + dx, sy + dy) == "B" for dx in (-1, 0, 1) for dy in (-1, 0, 1))
        if docked:
            self.g["energy"] = ENERGY - self.g["shields"] if self.g["shields"] < ENERGY else 0
            self.g["torpedoes"] = TORPEDOES
        self.g["docked"] = docked
        return docked

    def condition(self):
        if self.g["docked"]:
            return "docked"
        if self.in_quadrant("K"):
            return "red"
        if self.g["energy"] + self.g["shields"] < 500:
            return "yellow"
        return "green"

    # -- the Krakons fire ---------------------------------------------------------

    def krakons_fire(self):
        """Every Krakon in the quadrant fires; the shields take it. Returns the hits."""
        g = self.g
        hits = []
        if g["docked"]:
            return hits
        rng = self._rng()
        for x, y in self.in_quadrant("K"):
            power = g["krakons"][f"{x},{y}"]
            hit = int(power * rng.uniform(0.35, 0.7) / max(1.0, self.distance(x, y)) ** 0.5)
            g["shields"] -= hit
            hits.append((x, y, hit))
            if g["shields"] < 0:
                g["shields"] = 0
                g["lost"] = "destroyed"
                break
        return hits

    # -- what you can do ------------------------------------------------------------

    def set_shields(self, amount):
        g = self.g
        total = g["energy"] + g["shields"]
        amount = max(0, min(int(amount), total))
        g["energy"], g["shields"] = total - amount, amount
        return amount

    def fly(self, course, sectors):
        """Fly along a course; stop before anything in the way or at the galaxy's edge."""
        g = self.g
        done = {"course": course, "from": self.quadrant(), "blocked": "", "edge": False, "fired": []}
        if self.in_quadrant("K") and not g["docked"]:
            done["fired"] = self.krakons_fire()                 # they fire as you go
            if g["lost"]:
                return done
        sectors = max(0.0, float(sectors))
        dx, dy = vector(course)
        sx, sy = g["ship"]
        fx, fy = sx + 0.5, sy + 0.5
        steps = int(round(sectors * 4))
        last = (sx, sy)
        for i in range(1, steps + 1):
            nx, ny = fx + dx * i / 4, fy + dy * i / 4
            cx, cy = int(math.floor(nx)), int(math.floor(ny))
            if (cx, cy) == last:
                continue
            if not (0 <= cx < SIZE and 0 <= cy < SIZE):
                done["edge"] = True
                break
            if self.at(cx, cy):
                done["blocked"] = self.at(cx, cy)
                break
            last = (cx, cy)
        moved = math.hypot(last[0] - sx, last[1] - sy)
        g["ship"] = list(last)
        if moved:
            g["energy"] = max(0, g["energy"] - int(moved) - 10)
            g["date"] = round(g["date"] + max(0.1, round(moved / Q, 1)), 1)
        q = self.quadrant()
        key = f"{q[0]},{q[1]}"
        if key not in g["known"]:
            g["known"].append(key)
        done["to"] = q
        done["moved"] = moved
        done["docked"] = self._dock()
        self._check_end()
        return done

    def lasers(self, amount):
        g = self.g
        done = {"fired": [], "hits": [], "short": False}
        amount = int(amount)
        targets = self.in_quadrant("K")
        if not targets:
            done["none"] = True
            return done
        if amount <= 0 or amount > g["energy"]:
            done["short"] = True
            return done
        g["energy"] -= amount
        rng = self._rng()
        share = amount / len(targets)
        for x, y in targets:
            key = f"{x},{y}"
            hit = int(share * 2.5 / (self.distance(x, y) ** 0.5 + 1.5) * rng.uniform(0.8, 1.2))
            g["krakons"][key] -= hit
            gone = g["krakons"][key] <= 0
            if gone:
                del g["krakons"][key]
            done["hits"].append((x, y, hit, gone, max(0, g["krakons"].get(key, 0))))
        self._check_end()
        if not g["won"]:
            done["fired"] = self.krakons_fire()
            self._check_end()
        return done

    def nearest_krakon(self):
        targets = self.in_quadrant("K")
        return min(targets, key=lambda t: self.distance(*t)) if targets else None

    def _line(self, course):
        """Where a torpedo on this course ends: (what it hits or "missed", x, y)."""
        dx, dy = vector(course)
        sx, sy = self.g["ship"]
        q = self.quadrant()
        for i in range(1, 60):
            cx, cy = int(math.floor(sx + 0.5 + dx * i / 4)), int(math.floor(sy + 0.5 + dy * i / 4))
            if (cx, cy) == (sx, sy):
                continue
            if not (0 <= cx < SIZE and 0 <= cy < SIZE) or self.quadrant((cx, cy)) != q:
                return "missed", cx, cy
            what = self.at(cx, cy)
            if what:
                return what, cx, cy
        return "missed", sx, sy

    def aim(self):
        """The computer's course for a torpedo: the nearest Krakon with nothing in the way."""
        for target in sorted(self.in_quadrant("K"), key=lambda t: self.distance(*t)):
            course = course_to(*self.g["ship"], *target)
            if self._line(course)[0] == "K":
                return course
        return None

    def torpedo(self, course=None):
        g = self.g
        done = {"fired": [], "hit": "", "course": course}
        if g["torpedoes"] <= 0:
            done["empty"] = True
            return done
        if course is None:
            if not self.in_quadrant("K"):
                done["none"] = True
                return done
            course = self.aim()
            if course is None:
                done["blocked"] = True
                return done
            done["course"] = course
        g["torpedoes"] -= 1
        what, cx, cy = self._line(course)
        if what == "K":
            del g["krakons"][f"{cx},{cy}"]
        elif what == "B":
            del g["cells"][f"{cx},{cy}"]
        done["hit"] = what
        self._check_end()
        if not g["won"]:
            done["fired"] = self.krakons_fire()
            self._check_end()
        return done

    def long_scan(self):
        qx, qy = self.quadrant()
        out = []
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                q = (qx + dx, qy + dy)
                if (dx, dy) != (0, 0) and 0 <= q[0] < Q and 0 <= q[1] < Q:
                    key = f"{q[0]},{q[1]}"
                    if key not in self.g["known"]:
                        self.g["known"].append(key)
                    out.append(((dx, dy), self.counts(q)))
        return out

    def nearest_base(self):
        bases = [tuple(map(int, k.split(","))) for k, v in self.g["cells"].items() if v == "B"]
        return min(bases, key=lambda b: self.distance(*b)) if bases else None

    def _check_end(self):
        g = self.g
        if g["lost"]:
            return
        if not g["krakons"]:
            g["won"] = True
        elif g["date"] >= g["end"]:
            g["lost"] = "time"
        elif g["energy"] + g["shields"] <= 10 and not g["docked"]:
            g["lost"] = "stranded"

    # -- words ----------------------------------------------------------------------

    def _say(self, key, **values):
        text = self.words["say"][key]
        if isinstance(text, list):
            text = random.choice(text)
        return text.format(**values)

    def _num(self, value):
        text = f"{value:g}" if isinstance(value, float) else str(value)
        return text.replace(".", self.words["say"]["decimal"])

    def _count(self, kind, n):
        one, many, none = self.words["count"][kind]
        return none if n == 0 else one if n == 1 else many.format(n=n)

    def _join(self, names):
        word = self.words["say"]["and"]
        names = [n for n in names if n]
        if not names:
            return ""
        return names[0] if len(names) == 1 else ", ".join(names[:-1]) + f" {word} " + names[-1]

    def _where(self, x, y):
        sx, sy = self.g["ship"]
        return self._say("bearing", course=self._num(course_to(sx, sy, x, y)), steps=self._count("S", int(round(self.distance(x, y)))))

    def scan(self):
        """The short range scan, in words: where you are, what is here, and where."""
        g = self.g
        qx, qy = self.quadrant()
        c = self.counts((qx, qy))
        parts = [self._say("in_quadrant", name=quadrant_name(qx, qy),
                           what=self._join([self._count("K", c["K"]), self._count("B", c["B"]), self._count("*", c["*"])]))]
        for x, y in sorted(self.in_quadrant("K"), key=lambda t: self.distance(*t)):
            parts.append(self._say("krakon_at", where=self._where(x, y)))
        for x, y in self.in_quadrant("B"):
            parts.append(self._say("base_at", where=self._where(x, y)))
        parts.append(self.alert())
        return " ".join(p for p in parts if p)

    def alert(self):
        cond = self.condition()
        if cond == "red":
            return self._say("red_alert", shields=self.g["shields"])
        if cond == "docked":
            return self._say("docked")
        if cond == "yellow":
            return self._say("low_energy", energy=self.g["energy"])
        return ""

    def status(self):
        g = self.g
        return self._say("status", energy=g["energy"], shields=g["shields"], torpedoes=g["torpedoes"],
                         krakons=len(g["krakons"]), days=self._num(round(g["end"] - g["date"], 1)),
                         date=self._num(g["date"]))

    def _fired(self, hits):
        out = []
        for x, y, hit in hits:
            out.append(self._say("krakon_fires", hit=hit))
        if out and not self.g["lost"]:
            out.append(self._say("shields_left", shields=self.g["shields"]))
        return out

    def describe(self):
        return self.scan()

    # -- understanding what was said ---------------------------------------------------

    def says(self, utterance, key):
        said = f" {normalize(utterance)} "
        return any(f" {normalize(w)} " in said for w in self.words[key])

    def _numbers(self, said):
        """The numbers in what was said - digits, or the language's words for one to nine."""
        words = {normalize(w): n + 1 for n, w in enumerate(self.words["numbers"])}
        out = []
        for i, tok in enumerate(said.split()):
            if re.fullmatch(r"\d+(\.\d+)?", tok):
                out.append((i, float(tok)))
            elif tok in words:
                out.append((i, float(words[tok])))
        return out

    def _after(self, said, key):
        """The number said right after one of the words for key ("course 3")."""
        toks = said.split()
        nums = dict(self._numbers(said))
        for w in self.words[key]:
            wt = normalize(w).split()
            for i in range(len(toks) - len(wt) + 1):
                if toks[i:i + len(wt)] == wt and i + len(wt) in nums:
                    return nums[i + len(wt)]
        return None

    def _way_course(self, said):
        found = []
        s = f" {said} "
        for way, names in self.words["ways"].items():
            for name in names:
                n = normalize(name)
                i = s.find(f" {n} ")
                if n and i >= 0:
                    found.append((-len(n), i, way))
        return COURSE_WAYS[min(found)[2]] if found else None

    def handle(self, utterance):
        """What was said -> what the Emkay does, in words."""
        g = self.g
        if g["won"] or g["lost"]:
            return ""
        said = normalize(utterance)
        cmd = next((c for c in ("shields", "torpedo", "lasers", "long_scan", "base", "computer", "status",
                                "scan", "help", "fly") if self.says(said, c)), None)
        if cmd is None and (self._way_course(said) or self._after(said, "course") is not None
                            or self._after(said, "warp") is not None):
            cmd = "fly"
        if cmd == "shields":
            n = self._after(said, "shields")
            if n is None:
                nums = self._numbers(said)
                n = nums[-1][1] if nums else None
            if self.says(said, "full"):
                n = g["energy"] + g["shields"] if n is None else n
            if n is None:
                return self._say("shields_how", shields=g["shields"], energy=g["energy"])
            amount = self.set_shields(n)
            return self._say("shields_set", shields=amount, energy=g["energy"])
        if cmd == "torpedo":
            course = self._after(said, "course")
            if course is None:
                course = self._way_course(said)
            if course is not None and not 1 <= course < 9:
                return self._say("bad_course")
            done = self.torpedo(course)
            if done.get("empty"):
                return self._say("no_torpedoes")
            if done.get("none"):
                return self._say("no_target")
            if done.get("blocked"):
                return self._say("no_clear_shot")
            parts = [self._say("torpedo_away", course=self._num(done["course"]))]
            parts.append(self._say({"K": "torpedo_krakon", "B": "torpedo_base", "*": "torpedo_star",
                                    "missed": "torpedo_missed"}[done["hit"] or "missed"]))
            return self._after_attack(parts, done["fired"])
        if cmd == "lasers":
            n = self._after(said, "lasers")
            if n is None:
                nums = self._numbers(said)
                n = nums[-1][1] if nums else None
            if n is None:
                return self._say("lasers_how", energy=g["energy"])
            done = self.lasers(n)
            if done.get("none"):
                return self._say("no_target")
            if done.get("short"):
                return self._say("lasers_short", energy=g["energy"])
            parts = []
            for x, y, hit, gone, left in done["hits"]:
                parts.append(self._say("laser_destroyed" if gone else "laser_hit", hit=hit, left=left))
            return self._after_attack(parts, done["fired"])
        if cmd == "long_scan":
            parts = []
            for (dx, dy), c in self.long_scan():
                way = {(1, 0): "right", (1, -1): "up_right", (0, -1): "up", (-1, -1): "up_left", (-1, 0): "left",
                       (-1, 1): "down_left", (0, 1): "down", (1, 1): "down_right"}[(dx, dy)]
                what = self._join([self._count("K", c["K"]), self._count("B", c["B"])]) if c["K"] or c["B"] else ""
                if what:
                    parts.append(self._say("long_scan_line", way=self.words["way"][way], what=what))
            return " ".join(parts) if parts else self._say("long_scan_empty")
        if cmd == "base":
            base = self.nearest_base()
            if base is None:
                return self._say("no_bases")
            return self._say("base_course", course=self._num(course_to(*g["ship"], *base)),
                             warp=self._num(round(self.distance(*base) / Q, 1)))
        if cmd == "computer":
            target = self.nearest_krakon()
            if target:
                return self._say("krakon_at", where=self._where(*target))
            known = [k for k in g["known"]]
            best = None
            for qx in range(Q):
                for qy in range(Q):
                    if f"{qx},{qy}" in known and self.in_quadrant("K", (qx, qy)):
                        cx, cy = qx * Q + 3.5, qy * Q + 3.5
                        d = self.distance(cx, cy)
                        if best is None or d < best[0]:
                            best = (d, cx, cy)
            if best is None:
                return self._say("computer_none")
            return self._say("computer_course", course=self._num(course_to(*g["ship"], best[1], best[2])),
                             warp=self._num(round(best[0] / Q, 1)))
        if cmd == "status":
            return self.status()
        if cmd == "scan":
            return self.scan()
        if cmd == "help":
            return self._say("help")
        if cmd == "fly":
            course = self._after(said, "course")
            if course is None:
                course = self._way_course(said)
            if course is None:
                return self._say("fly_how")
            if not 1 <= course < 9:
                return self._say("bad_course")
            warp = self._after(said, "warp")
            sectors = None
            if True:
                toks = said.split()
                for i, tok in enumerate(toks):
                    if any(normalize(w) == tok for w in self.words["sectors"]):
                        prev = dict(self._numbers(said)).get(i - 1)
                        if prev is not None:
                            sectors = prev
            if sectors is None:
                sectors = (warp if warp is not None else 1) * Q
            q = self.quadrant()
            done = self.fly(course, min(sectors, 8 * Q))
            parts = self._fired(done["fired"])
            if g["lost"]:
                return " ".join(parts + [self._end()])
            if done["blocked"]:
                parts.append(self._say("blocked_" + {"*": "star", "B": "base", "K": "krakon"}[done["blocked"]]))
            elif done["edge"]:
                parts.append(self._say("edge"))
            if self.quadrant() != q:
                parts.append(self._say("arrived"))
                parts.append(self.scan())
            else:
                parts.append(self._say("moved", steps=self._count("S", int(round(done["moved"])))))
                if g["docked"]:
                    parts.append(self._say("docked"))
            if g["lost"] or g["won"]:
                parts.append(self._end())
            return " ".join(parts)
        return self._say("unknown")

    def _after_attack(self, parts, fired):
        g = self.g
        if g["won"]:
            return " ".join(parts + [self._end()])
        parts += self._fired(fired)
        if g["lost"]:
            parts.append(self._end())
        elif not self.in_quadrant("K"):
            parts.append(self._say("quadrant_clear", krakons=self._count("K", len(g["krakons"]))))
        return " ".join(parts)

    def _end(self):
        g = self.g
        if g["won"]:
            return self._say("won", days=self._num(round(g["end"] - g["date"], 1)))
        return self._say("lost_" + g["lost"], krakons=self._count("K", len(g["krakons"])))
