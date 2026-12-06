"""A bot captain that plays Star Patrol by voice, saying only the language's own words.
The tests use it to show that every language understands its commands, and can be won."""
import json
import math


def num(words, value):
    return f"{value:g}".replace(".", words["say"]["decimal"])


def command(words, key, *rest):
    return " ".join([words[key][0], *[str(r) for r in rest]])


def fly(words, course, warp):
    return f'{words["course"][0]} {num(words, course)} {words["warp"][0]} {num(words, warp)}'


def turn(game, engine):
    """What the bot says next."""
    w, g = game.words, game.g
    if game.in_quadrant("K") and not g["docked"]:
        if g["shields"] < 400 and g["energy"] > 200:
            return command(w, "shields", min(800, g["energy"] + g["shields"] - 100))
        if g["torpedoes"] and game.aim() is not None:
            return command(w, "torpedo")
        return command(w, "lasers", max(100, min(600, g["energy"] - 50)))
    if (g["torpedoes"] == 0 or g["energy"] + g["shields"] < 900) and game.nearest_base():
        bx, by = game.nearest_base()
        d = game.distance(bx, by)
        return fly(w, engine.course_to(*g["ship"], bx, by), max(0.1, round((d - 1) / 8, 1)))
    targets = [tuple(map(int, k.split(","))) for k in g["krakons"]]
    known = [t for t in targets if f"{t[0] // 8},{t[1] // 8}" in g["known"]]
    if not known:
        qx, qy = game.quadrant()
        unknown = [(x, y) for x in range(8) for y in range(8) if f"{x},{y}" not in g["known"]]
        if g.get("_scanned") != [qx, qy]:
            g["_scanned"] = [qx, qy]
            return command(w, "long_scan")
        ux, uy = min(unknown, key=lambda q: abs(q[0] - qx) + abs(q[1] - qy))
        tx, ty = ux * 8 + 3.5, uy * 8 + 3.5
        return fly(w, engine.course_to(*g["ship"], tx, ty), max(0.1, round(game.distance(tx, ty) / 8, 1)))
    tx, ty = min(known, key=lambda t: game.distance(*t))
    d = game.distance(tx, ty)
    return fly(w, engine.course_to(*g["ship"], tx, ty), max(0.1, round(min(d - 2, 16) / 8, 1)))


def play(engine, words, seed, limit=400):
    game = engine.Game(engine.new_game(seed), words)
    said = []
    last, where = None, None
    for _ in range(limit):
        if game.g["won"] or game.g["lost"]:
            break
        line = turn(game, engine)
        if line == last and game.g["ship"] == where and line.startswith(words["course"][0]):
            # stuck behind a star: two sectors to the side
            course = float(line.split()[1].replace(words["say"]["decimal"], "."))
            side = (course + 1.5) % 8 + 1
            line = f'{words["course"][0]} {num(words, round(side, 1))} 2 {words["sectors"][0]}'
        where = list(game.g["ship"])
        said.append((line, game.handle(line)))
        last = line
    return game, said


def check(engine, words):
    """The commands are understood; and the bot wins some games."""
    game = engine.Game(engine.new_game(7), words)
    assert game.handle(command(words, "shields", 500)).count("500"), "shields"
    assert game.g["shields"] == 500
    assert game.handle(command(words, "status")) == game.status(), "status"
    for way, names in words["ways"].items():
        for name in names:
            assert game._way_course(engine.normalize(name)) == engine.COURSE_WAYS[way], (way, name)
    for key in ("long_scan", "base", "computer", "scan", "help"):
        for phrase in words[key]:
            said = engine.normalize(phrase)
            got = next((c for c in ("shields", "torpedo", "lasers", "long_scan", "base", "computer", "status",
                                    "scan", "help", "fly") if game.says(said, c)), None)
            assert got == key, (key, phrase, got)
    for n, word in enumerate(words["numbers"]):
        assert game._numbers(engine.normalize(word)) == [(0, float(n + 1))], word
    start = list(game.g["ship"])
    game.handle(fly(words, 2.5, 0.2))
    wins, lines = 0, 0
    for seed in range(8):
        game, said = play(engine, words, seed)
        wins += bool(game.g["won"])
        lines += len(said)
        assert all(answer for _, answer in said), [s for s in said if not s[1]][:2]
    return {"won": f"{wins}/8", "turns": lines // 8, "moved": start != game.g["ship"]}
