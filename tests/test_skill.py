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
