"""The skill on a fake bus: starting, playing, saving, OCP, the screen and the music."""
from ovos_bus_client.message import Message

from conftest import sent


def say(text):
    return Message("test", {"utterance": text, "lang": "en-US"})


def turn(skill, text):
    return skill.converse(Message("test", {"utterances": [text], "lang": "en-US"}))


def test_play(skill):
    skill.handle_play(say("play star patrol"))
    assert skill.game and skill.said[-1].startswith("Captain on the bridge!")
    assert "We are in " in skill.said[-1]
    assert skill.pages == ["SYSTEM_ImageFrame"] and skill.gui["image"].startswith("data:image/svg+xml;base64,")
    assert skill.can_converse() and skill._music["style"] == "funk"


def test_a_turn(skill):
    skill.handle_play(say("play star patrol"))
    assert turn(skill, "shields 400")
    assert skill.said[-1].startswith("Shields at 400.")
    assert skill._load_game()["shields"] == 400


def test_quit_saves_and_play_comes_back(skill):
    skill.handle_play(say("play star patrol"))
    turn(skill, "shields 300")
    turn(skill, "stop playing")
    assert skill.game is None and skill.said[-1] == "The log is saved. Say play Star Patrol to return to the bridge."
    shared = [m for m in sent(skill, "ovos.sync.set") if m.data["key"] == "game"][-1]
    assert shared.data["value"]["shields"] == 300                               # for your other devices
    skill.handle_play(say("play star patrol"))
    assert skill.said[-1].startswith("Welcome back to the bridge") and skill.game.g["shields"] == 300
    turn(skill, "start over")
    assert skill.game.g["shields"] == 0


def test_lost_starts_over_next_time(skill):
    skill.handle_play(say("play star patrol"))
    g = skill.game.g
    g["date"] = g["end"] - 0.1
    sx, sy = g["ship"]
    turn(skill, "fly left 1 sector" if sx % 8 else "fly right 1 sector")
    assert skill.said[-1].endswith("Say play Star Patrol to try again.") or skill.game is not None
    if skill.game is None:
        assert skill._load_game() is None


def test_red_alert_music(skill):
    skill.handle_play(say("play star patrol"))
    g = skill.game.g
    sx, sy = g["ship"]
    qx, qy = sx // 8, sy // 8
    spot = next(f"{x},{y}" for x in range(qx * 8, qx * 8 + 8) for y in range(qy * 8, qy * 8 + 8)
                if skill.game.at(x, y) == "" and [x, y] != g["ship"])
    g["krakons"][spot] = 100
    skill._play_music()
    assert skill._music["style"] == "rock" and sent(skill, "ovos.jamband.background.stop")


def test_ocp_finds_star_patrol(skill):
    from ovos_utils.ocp import MediaType, PlaybackType
    found = skill.search_star_patrol("star patrol", MediaType.GAME)
    assert len(found) == 1 and found[0].uri == "starpatrol:game" and found[0].match_confidence == 100
    assert found[0].playback == PlaybackType.SKILL and found[0].media_type == MediaType.GAME
    assert skill.search_star_patrol("star patrol", MediaType.MUSIC)[0].match_confidence == 80
    assert skill.search_star_patrol("bohemian rhapsody", MediaType.GAME) == []
    assert [e.uri for e in skill.featured_star_patrol()] == ["starpatrol:game"]


def test_ocp_starts_and_is_told_when_it_is_over(skill):
    skill.bus.emit(Message(f"ovos.common_play.{skill.skill_id}.play", {"uri": "starpatrol:game"}))
    assert skill.game is not None
    turn(skill, "stop playing")
    assert skill.game is None
    assert sent(skill, "ovos.common_play.player.state")[-1].data["state"] == 0


def test_stop_stops_the_game(skill):
    """ovos-core's stop pipeline asks the skill (can_stop) and then stops it."""
    skill.handle_play(say("play star patrol"))
    answers = []
    skill.bus.on("skill.stop.pong", lambda m: answers.append(m.data["can_handle"]))
    skill.bus.emit(Message(f"{skill.skill_id}.stop.ping", {}))
    assert answers == [True]
    skill.bus.emit(Message(f"{skill.skill_id}.stop", {}))
    assert not skill.game and not skill.can_stop()
    assert "Say play" in skill.said[-1] or "Say continue" in skill.said[-1]


def test_the_game_goes_first_through_ovos_core(skill):
    """ovos-core asks the active skills first (converse): the game takes what is said,
    so "down" is the game's - not another skill's (screen brightness)."""
    skill.handle_play(say("play star patrol"))
    answers = []
    skill.bus.on("skill.converse.pong", lambda m: answers.append(("pong", m.data["can_handle"])))
    skill.bus.on("skill.converse.response", lambda m: answers.append(("response", m.data["result"])))
    skill.bus.emit(Message(f"{skill.skill_id}.converse.ping", {}))
    said = len(skill.said)
    skill.bus.emit(Message(f"{skill.skill_id}.converse.request", {"utterances": ["status"], "lang": "en-US"}))
    import time
    for _ in range(50):                       # ovos-workshop answers converse on a thread
        if ("response", True) in answers:
            break
        time.sleep(0.1)
    time.sleep(0.2)
    assert ("pong", True) in answers and ("response", True) in answers and len(skill.said) == said + 1
    assert sent(skill, "intent.service.skills.activate")
    turn(skill, "stop playing")
    assert sent(skill, "intent.service.skills.deactivate")


def test_a_standing_screen(skill):
    """Emkay's screen stands: the bridge is drawn standing."""
    import base64
    skill.handle_play(say("play star patrol"))
    assert 'viewBox="0 0 800 500"' in base64.b64decode(skill.gui["image"].split(",")[1]).decode()
    skill.bus.emit(Message("ovos.phal.sensor", {"sensor_id": "screen_orientation", "state": "portrait"}))
    assert 'viewBox="0 0 480 960"' in base64.b64decode(skill.gui["image"].split(",")[1]).decode()
    skill.settings["layout"] = "landscape"
    skill._show()
    assert 'viewBox="0 0 800 500"' in base64.b64decode(skill.gui["image"].split(",")[1]).decode()


def test_the_control_panel_page(skill):
    """controlpanel.json's status block, and its buttons, over the bus."""
    import json
    from conftest import ROOT
    page = json.loads((ROOT / "controlpanel.json").read_text())
    assert page["bus"] == "ovos.starpatrol." and (ROOT / page["icon"]).exists()
    for lang in [d.name for d in (ROOT / "locale").iterdir()]:
        texts = json.loads((ROOT / "locale" / lang / "controlpanel.json").read_text())
        wanted = {v for v in json.dumps(page).split('"') if v.startswith("starpatrol.")}
        assert wanted <= set(texts), (lang, wanted - set(texts))
    answers = []
    skill.bus.on("ovos.starpatrol.status.response", lambda m: answers.append(m.data))
    skill.bus.emit(Message("ovos.starpatrol.status", {}))
    assert answers[-1] == {"saved": False, "playing": False}
    skill.bus.emit(Message("ovos.starpatrol.start", {}))
    assert skill.game is not None
    skill.bus.emit(Message("ovos.starpatrol.status", {}))
    assert answers[-1]["saved"] and answers[-1]["playing"]
    skill.bus.emit(Message("ovos.starpatrol.stop", {}))
    skill.bus.emit(Message("ovos.starpatrol.status", {}))
    assert answers[-1]["saved"] and not answers[-1]["playing"]
    skill.bus.emit(Message("ovos.starpatrol.reset", {}))
    skill.bus.emit(Message("ovos.starpatrol.status", {}))
    assert answers[-1] == {"saved": False, "playing": False}


def test_background_music_is_low_and_steady(skill):
    """The band plays under the game: quiet, and not turned down while Emkay speaks."""
    played = []
    skill._band = lambda data: played.append(data)
    skill._music = None
    skill.handle_play(say("play star patrol"))
    import time
    for _ in range(20):
        if played:
            break
        time.sleep(0.05)
    assert played and played[-1]["steady"] is True and played[-1]["volume"] <= 0.15


def test_show_the_rules(skill):
    """Like the board games: the rules as a page of their own, read aloud - the next turn shows the bridge again."""
    skill.handle_play(say("play star patrol"))
    days = skill.game.g.get("days")
    turn(skill, "show the rules")
    assert skill.said[-1].startswith("You command the starship Emkay")
    assert skill.game.g.get("days") == days                   # reading the rules costs no time
    turn(skill, "status")
    assert not skill.said[-1].startswith("You command the starship Emkay")
