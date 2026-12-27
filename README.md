# <img src='https://raw.githubusercontent.com/emkay-voice/ovos-skill-star-patrol/main/icon.png' card_color='#1E3A8A' width='50' height='50' style='vertical-align:bottom'/> Star Patrol

**Command the starship Emkay by voice.** The Krakons have come into the galaxy, and you are the
captain: hunt them down, quadrant by quadrant, with shields, lasers and torpedoes – before time
runs out. A voice game after the classic space game from 1971 that many of us first played on
old home and school computers, with the bridge's control panel glowing on the screen and the jam band
playing. Made for [Emkay](https://emkay.ai), works on any OpenVoiceOS.

<img src='https://raw.githubusercontent.com/emkay-voice/ovos-skill-star-patrol/main/screenshot.png' alt='Star Patrol on a lying screen' height='300'/> <img src='https://raw.githubusercontent.com/emkay-voice/ovos-skill-star-patrol/main/screenshot-portrait.png' alt='Star Patrol on a standing screen' height='300'/>

## Examples

```
"play Star Patrol"                  "start Star Patrol over"
"shields 500"   "shields full"      "lasers 300"
"torpedo"       "torpedo course 3"  "torpedo course 2.5"
"fly up"        "fly left 3 sectors"   "course 7 warp 1"   "course 2.5 warp 0.5"
"scan"   "long range scan"   "computer"   "nearest base"   "status"   "help"   "show the rules"
"stop playing"

"spil Star Patrol", "skjold 500", "torpedo kurs 3", "flyv op", "kurs 2,5 warp 1",
"langtræk scanner", "nærmeste base", "stop spillet"                     (Danish)
```

While you play, everything you say goes to the game first – before any other skill – until you
say *stop* or *stop playing* (the game is saved), or a few minutes pass in silence.

## How it plays

- The galaxy is 8 × 8 quadrants, and each quadrant is 8 × 8 sectors. In it are 12 Krakon ships,
  3 starbases and stars. The game starts in a quiet quadrant, and you have 40 days.
- **Fly** with a course and a warp factor. Course 1 is right, 3 up, 5 left and 7 down, and every
  number in between: 2 is up to the right, 2.5 is half way between that and up. Warp 1 is one
  quadrant, warp 0.5 half of one; or say how many sectors. Or just say *fly up*. A star in the
  way stops you in front of it. A jump to the next quadrant takes a day.
- In a new quadrant the Emkay tells you what is there, and where: *"A Krakon at course 6.5,
  4 sectors away."*
- **Shields** take energy from the ship, and you can set them as you like: *shields 600*. When
  there are Krakons in the quadrant, they fire back every time you fire, and when you fly away.
  The shields take the hits. If they give out, the Emkay is lost.
- **Torpedoes** (10 of them) destroy the first thing they hit: a Krakon – or your own starbase.
  A star in the way swallows the torpedo. *Torpedo* without a course: the computer aims at the nearest Krakon it has
  a clear shot at.
- **Lasers** use energy, shared among all the Krakons in the quadrant. They hit harder close up.
- **Long range scan** shows the quadrants around you. **Computer** gives you the course to the
  nearest Krakons you know of, and **nearest base** the course to a starbase.
- Next to a starbase you **dock**: energy and torpedoes are filled up, and the Krakons cannot
  hit you there.
- Destroy every Krakon and you have won. If time runs out or the energy is gone, you have lost.

The Krakons, the Emkay and the rest are our own. The game owes its idea to the old public domain
BASIC game, but is a new game: the code, the texts, the ships and the pictures are made for it.

## "Play ..." and OCP

OpenVoiceOS lets its media player (OCP) answer every *play ...*. So Star Patrol is a common play
skill too: when OCP searches for "Star Patrol", the skill answers with the game
(`MediaType.GAME`), and OCP hands it over. When the game ends, OCP is told, so *pause*, *next* and
*play* are the music's again. Without OCP, the skill's own *play* intent does the same.

## Saved as you go

After every order the game is saved – on the device, and with My Emkay for your other devices too.
*Stop playing*, and *play Star Patrol* takes you back to the bridge. *Start Star Patrol over*
starts a new galaxy.

## Pictures and music

The bridge's control panel is drawn after every order. On the left is the viewscreen with the
quadrant: the Emkay with its shields glowing around it, the Krakon ships with their energy, the
stars and the starbases. When there is a red alert, target lines run to the Krakons. On the right
are the condition lamp, the energy and shield gauges, the torpedoes, and the galaxy map with the
quadrants you have seen. Everything is in deep space blue with glowing orange and violet, cyan
gauges and rounded panels. It is one plain SVG, so it shows on every screen, the Mark II's too.

On a standing screen – Emkay on a phone – the bridge stands too: the alarm on top, the viewscreen
in the full width, the gauges under it, and the galaxy map at the bottom. Emkay's browser tells the
skill which way the screen stands, and when you turn the phone, the picture turns with it.

The [jam band](https://github.com/emkay-voice/ovos-skill-jamband) plays cool funk while you cruise,
rock on red alert, bossa nova when you are docked, and a march when the galaxy is safe.

## Settings

In the control panel (*Star Patrol*, under Everyday): the game on now or the saved one, start it on the device, start over, stop, and change the settings below.

Your move is heard without the wake word,
however long you think – the listener's hybrid mode, through [ovos-patient-listening](https://github.com/emkay-voice/ovos-patient-listening). After a quiet while it says "take your time", then "are you
still there?", and then the game waits, saved, for the wake word.

## Without the control panel

The settings are in `~/.config/mycroft/skills/ovos-skill-star-patrol.emkay-voice/settings.json`:

| Setting | Default | What it does |
|---|---|---|
| `pictures` | `true` | Show pictures on the screen |
| `music` | `true` | Background music from the [jam band](https://github.com/emkay-voice/ovos-skill-jamband) |
| `music_volume` | `20` | How loud the music is, 5–100 |
| `layout` | `"auto"` | `"auto"` (as the screen stands), `"portrait"` or `"landscape"` |
| `listen_during_music` | `true` | Hear you without the wake word while the music plays. Turn it off on a device that hears its own music as words |
| `answer_seconds` | `60` | How long it waits for your move before it says "take your time" |
| `break_seconds` | `600` | After "I need a break": how long it listens for "ready" before it wants the wake word |
| `calm` | not set | `true` gives half as long again to answer. Not set, it follows the learner in [ovos-teacher-core](https://github.com/emkay-voice/ovos-teacher-core), if you have it |

For example, no music and more time to think:

```json
{
  "music": false,
  "answer_seconds": 120
}
```

OpenVoiceOS makes the file the first time the skill runs: add your lines inside its `{ }` and keep
the rest. Changes work from the next game.

## For developers

The game (`engine.py`) is plain Python with no OVOS in it:
`Game(new_game(), words).handle("torpedo course 3")`. The game is a small dict that is saved as
JSON. The words of each language are in `locale/<lang>/starpatrol.json`. `tools/bot.py` is a bot
captain that plays by voice; the tests use it to show that every language understands its
commands and can be won.

## Languages

Catalan, Danish, Dutch, English, French, Galician, German, Italian, Norwegian (bokmål), Portuguese
(Brazil and Portugal), Spanish, Swedish and Basque. Everything except English and Danish is machine
translated and only loosely read through by a native Dane – corrections are very welcome.

## Category

**Entertainment**

## Tags

#game #space #strategy #classic #emkay

## Questions and ideas

Ask, share an idea or show what you made in [Store & Skills](https://github.com/orgs/emkay-voice/discussions/categories/store-skills) in Emkay's discussions – reading needs no account. Something that doesn't work goes in this repo's [issues](https://github.com/emkay-voice/ovos-skill-star-patrol/issues).

## License

Apache-2.0. Made by [emkay-voice](https://github.com/emkay-voice), maintained by Andreas Lorensen.
