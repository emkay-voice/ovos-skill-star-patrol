"""The game: the galaxy, flying, shields, lasers, torpedoes, docking, losing and winning - in every language."""
import json

import pytest

from conftest import LANGS, ROOT, load, words_for
from ovos_skill_star_patrol import engine
from ovos_skill_star_patrol.picture import compose
import bot


def game(words, seed=1):
    return engine.Game(engine.new_game(seed), words)


def empty_quadrant(gm):
    """The ship alone in the middle of its quadrant."""
    g = gm.g
    qx, qy = gm.quadrant()
    for key in [k for k in g["cells"] if (int(k.split(",")[0]) // 8, int(k.split(",")[1]) // 8) == (qx, qy)]:
        del g["cells"][key]
    for key in [k for k in g["krakons"] if (int(k.split(",")[0]) // 8, int(k.split(",")[1]) // 8) == (qx, qy)]:
        del g["krakons"][key]
    g["ship"] = [qx * 8 + 3, qy * 8 + 3]
    return qx * 8, qy * 8


def test_a_new_galaxy():
    g = engine.new_game(5)
    assert len(g["krakons"]) == engine.KRAKONS and list(g["cells"].values()).count("B") == engine.BASES
    gm = engine.Game(g, words_for("en-US"))
    assert not gm.in_quadrant("K")                                   # you start in peace
    assert engine.new_game(5) == engine.new_game(5)                  # the seed makes the galaxy


def test_courses():
    assert engine.course_to(0, 0, 1, 0) == 1 and engine.course_to(0, 0, 0, -1) == 3
    assert engine.course_to(0, 0, -1, 0) == 5 and engine.course_to(0, 0, 0, 1) == 7
    assert engine.course_to(0, 0, 1, -1) == 2 and engine.course_to(0, 0, 1, 1) == 8


def test_shields(words):
    gm = game(words)
    assert gm.handle("shields 500") == "Shields at 500. 2500 energy left."
    assert gm.handle("shields full").startswith("Shields at 3000.")
    assert gm.handle("shields 0").startswith("Shields at 0.")


def test_fly_and_stop_in_front_of_a_star(words):
    gm = game(words)
    x0, y0 = empty_quadrant(gm)
    gm.g["cells"][f"{x0 + 6},{y0 + 3}"] = "*"
    said = gm.handle("course 1 warp 1")
    assert "A star is in the way" in said and gm.g["ship"] == [x0 + 5, y0 + 3]
    said = gm.handle("fly up 2 sectors")
    assert gm.g["ship"] == [x0 + 5, y0 + 1] and said == "We moved 2 sectors."


def test_warp_one_is_a_quadrant(words):
    gm = game(words)
    x0, y0 = empty_quadrant(gm)
    q = gm.quadrant()
    if q[0] == 7:
        gm.g["ship"][0] -= 8
        q = gm.quadrant()
    for y in range(y0, y0 + 8):
        gm.g["cells"].pop(f"{x0 + 11},{y}", None)
        gm.g["krakons"].pop(f"{x0 + 11},{y}", None)
    date = gm.g["date"]
    said = gm.handle("course 1 warp 1")
    if "in the way" not in said:
        assert gm.quadrant() == (q[0] + 1, q[1]) and "New quadrant." in said
        assert gm.g["date"] == date + 1


def test_torpedo_and_the_krakons_fire_back(words):
    gm = game(words)
    x0, y0 = empty_quadrant(gm)
    gm.g["krakons"][f"{x0 + 3},{y0 + 6}"] = 200
    gm.g["krakons"][f"{x0 + 6},{y0 + 3}"] = 200
    gm.handle("shields 800")
    said = gm.handle("torpedo")
    assert said.startswith("Torpedo away, course 7!") or said.startswith("Torpedo away, course 1!")
    assert "Hit! The Krakon ship explodes." in said and "A Krakon fires!" in said
    assert gm.g["shields"] < 800 and gm.g["torpedoes"] == 9
    said = gm.handle("torpedo course 7" if "course 1!" in said else "torpedo course 1")
    assert "Hit!" in said and "The quadrant is clear." in said


def test_lasers(words):
    gm = game(words)
    x0, y0 = empty_quadrant(gm)
    gm.g["krakons"][f"{x0 + 4},{y0 + 3}"] = 150
    gm.handle("shields 500")
    said = gm.handle("lasers 600")
    assert "the Krakon is destroyed!" in said and gm.g["energy"] == 3000 - 500 - 600
    assert gm.handle("lasers 100") == "There are no Krakons in this quadrant."


def test_the_shields_fail(words):
    gm = game(words)
    x0, y0 = empty_quadrant(gm)
    for n in range(3):
        gm.g["krakons"][f"{x0 + n},{y0}"] = 299
    said = gm.handle("lasers 10")
    assert gm.g["lost"] == "destroyed" and "the Emkay is lost" in said
    assert gm.handle("status") == ""
    assert "GAME OVER" in compose(gm)


def test_docking_fills_up(words):
    gm = game(words)
    x0, y0 = empty_quadrant(gm)
    gm.g["cells"][f"{x0 + 6},{y0 + 3}"] = "B"
    gm.g["torpedoes"], gm.g["energy"] = 2, 400
    said = gm.handle("fly right")
    assert "We are docked at the starbase" in said and gm.g["torpedoes"] == 10 and gm.g["energy"] == 3000


def test_scans_and_the_computer(words):
    gm = game(words)
    x0, y0 = empty_quadrant(gm)
    gm.g["krakons"][f"{x0 + 3},{y0 + 6}"] = 200
    assert "A Krakon at course 7, 3 sectors away." in gm.handle("scan")
    assert gm.handle("computer") == "A Krakon at course 7, 3 sectors away."
    assert gm.handle("nearest base").startswith("The nearest starbase: course")
    gm.handle("long range scan")
    assert len(gm.g["known"]) >= 4


def test_the_last_krakon_wins(words):
    gm = game(words)
    x0, y0 = empty_quadrant(gm)
    gm.g["krakons"] = {f"{x0 + 3},{y0 + 5}": 100}
    said = gm.handle("torpedo")
    assert gm.g["won"] and "The galaxy is safe" in said


def test_time_runs_out(words):
    gm = game(words)
    empty_quadrant(gm)
    gm.g["date"] = gm.g["end"] - 0.1
    said = gm.handle("fly left 3 sectors")
    assert gm.g["lost"] == "time" and "Time is up." in said


def test_a_game_is_plain_json(words):
    gm = game(words)
    gm.handle("long range scan")
    g = json.loads(json.dumps(gm.g))
    assert engine.Game(g, words).scan() == gm.scan()


@pytest.mark.parametrize("lang", LANGS)
def test_every_language_has_every_text(lang):
    en, w = load(ROOT / "locale" / "en-US" / "starpatrol.json"), load(ROOT / "locale" / lang / "starpatrol.json")
    assert set(w) == set(en) and set(w["say"]) == set(en["say"]) and set(w["ways"]) == set(en["ways"])
    assert len(w["numbers"]) == 9 and set(w["count"]) == set(en["count"])


@pytest.mark.parametrize("lang", LANGS)
def test_every_language_is_understood_and_can_be_won(lang):
    report = bot.check(engine, words_for(lang))
    assert int(report["won"].split("/")[0]) >= 2


@pytest.mark.parametrize("portrait", [False, True])
def test_the_picture(words, portrait):
    gm = game(words)
    svg = compose(gm, "Star Patrol", portrait=portrait)
    assert svg.startswith("<svg") and ('viewBox="0 0 480 960"' in svg) == portrait
    assert "STAR PATROL" in svg and words["say"]["hud_galaxy"] in svg
