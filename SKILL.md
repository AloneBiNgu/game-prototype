---
name: game-prototype
description: Turn a short game idea into a Roblox prototype that plays a full round, with a core loop, bots, winning, losing and clear feedback, then improve it one milestone at a time. Works on Windows and macOS. Use when someone wants to build, try or prove a new game idea ("make a playable prototype", "turn this idea into a game", "game jam", "làm game...", "biến ý tưởng này thành game"). Not for changing an existing game that has its own workflow.
---

# From a one-line idea to a playable game

The goal: someone opens the file, presses Play, understands what to do, plays a full round against bots and wants another one. Until that works, no pretty art, no extra abilities, no big map.

Keep this order. The visuals of a single spell can take hours, while the core of a clear fight can take under one, so prove the fight before paying for its art.

Talk to the user, and write the game's own text (HUD, brief), in the user's language. Plain words: they may never have made a game.

## What you need

`<skill>` below is the folder this file is in. Check the computer first, and help the user fix each MISSING line:

```
uv run "<skill>/scripts/studio.py" check
```

- Windows or macOS, with Roblox Studio signed in and its MCP server on (Assistant, settings, MCP Servers). Studio does not exist for Linux.
- [uv](https://docs.astral.sh/uv/), which brings the right Python by itself. Without it: Python 3.11 or newer, `pip install "mcp<2"`, and `python` instead of `uv run`.
- [Rokit](https://github.com/rojo-rbx/rokit), then `rokit add --global rojo-rbx/rojo` and `rokit add --global lune-org/lune`.

macOS has been checked against Studio's package but has not yet played a real session. If something there fails, read the error, fix the script and tell the user.

This was tried on one round-based arena game. For another genre (tycoon, obby, simulator) keep the milestones, and redesign the round and `tests/loop.luau`.

## Milestone 0 · Settle the idea

Write a brief, fill in every line with your own choice, then let the user correct it **once**:

- **One sentence:** who the player is, what they do, what for.
- **Every few seconds** the player does what? This is the main verb. Only one.
- **One round:** how it starts, what makes it tenser, when you win or lose, how long (60 to 120 seconds).
- **Opponent:** bots, the environment or other people. Which camera.
- **The moment to remember:** three to five steps the player sees.
- **Not doing:** what stays out of this version.
- **Look:** two or three clearly different directions that come from this idea, for the user to pick from or describe their own. For each: kind of shapes, five or six colours, light, font, and one picture or game as reference. Do not borrow the look of another game in the project unless asked. Milestone 1 uses only this palette, on simple blocks.

Ask only what would change the whole game: genre, main verb, against whom. Do not invent modes, enemies or a story the user did not mention. If nobody answers, go with what you filled in and mark it as an assumption.

Before writing code, do the sums. Does the moment happen in a normal round? Can the opponent react in time? How many seconds is distance divided by speed? Put the sums in the brief.

Save it all in the game's `BRIEF.md`.

## Milestone 1 · A full round

Copy `<skill>/template/` to `prototypes/<game-name>/` and give `name` in `default.project.json` its own value, different from any other game. Use Parts and flat colours.

- `src/shared/Rules.luau`: every number (health, speed, cooldown, duration) in one place.
- `src/server/Main.server.luau`: builds the map in code, keeps the rules and the round. The server decides hits, score, win and loss. Clients only ask.
- `src/client/Main.client.luau`: keys, camera, HUD, picture and sound.

Split a file by job once it passes about 300 lines.

**The round contract**, which tests, HUD and other agents rely on. Attributes on `ReplicatedStorage`:

| Attribute | Value |
|---|---|
| `Phase` | `Waiting` → `Countdown` → `Playing` → `Results` → `Countdown` |
| `Round` | round number, goes up on entering `Playing` |
| `TimeLeft` | seconds left. The server counts down from this very attribute, so tests can shorten it |
| `Result` | the result sentence, set before entering `Results` |

Set `TimeLeft` before `Phase`. The sample tests need: `Playing` within 20 seconds, `Results` plus `Countdown` under 30 seconds, and a player Character with a Humanoid.

Other state the HUD or tests need (health, score, cooldown) is also an attribute, on players and bots alike.

This milestone must have:

- Bots under the same rules, using the same functions as players. One person can play a whole round.
- Win, loss and draw can all be reached. The next round starts by itself.
- The smallest HUD: goal, time, result and which keys to press.
- Spawns outside obstacles, under open sky, not next to a bot. Wait for the character to load before counting it in.
- Checks on everything a client sends: type, range, cooldown, still alive.

The working loop, run in the game folder:

```
uv run "<skill>/scripts/studio.py" open             # check syntax, build a new version, open it in Studio
uv run "<skill>/scripts/studio.py" test             # run tests/loop.luau in a real Play
uv run "<skill>/scripts/studio.py" shot a.png 3 W   # wait for the round, hold W for 3 seconds, take a picture
uv run "<skill>/scripts/studio.py" film a.mp4       # record while tests/film.luau runs, under 30 seconds
uv run "<skill>/scripts/studio.py" pvp              # two simulated people, tests/pvp.luau
```

Give each command a 10 minute time limit. If `test`, `shot` or `film` is cut off, Studio may still be in Play: ask the user to press Stop. If `pvp` is cut off, ask them to press End Session in one of the simulated windows.

The code in `src/` is the original, so run `open` again after each change. Every `open` makes a new `build/<name>-N.rbxl`. Old builds stay playable. Closing one saves whatever was changed by hand in the window, but those changes do not reach the next build. To be able to go back, commit the game with git whenever a milestone is approved. This script never publishes.

Add at least three blocks of your own to `tests/loop.luau`: the main verb has an effect, the round can be won by the real rules, and lost by the real rules.

**Done when:** `test` passes and you have looked at a picture from the middle of a round. Then stop and let the user play.

## Milestone 2 · It feels good

- A key press shows at once on the player's own screen, without waiting for the server. Accept a press up to about 0.2 seconds early.
- Every hit has three things: picture, sound, and the target moving. The sound peaks exactly on the hit.
- Tension rises towards the end of the round.
- Try to break the game: lock an opponent forever, die without a chance to react, win by standing still. Put hard limits in `Rules.luau`.

Ask the player exactly three questions: How long until you knew what to do? When was it most fun? Do you want another round? If the third answer is no, fix the loop, do not add content.

## Milestone 3 and on · One thing at a time

Finish one thing completely (rule, picture, sound, bots that use it, test), then stop for the user to play and approve. Leave approved parts alone. For costly art, HUD or maps, get a sample picture approved first.

### The art milestone · Once the round is fun

Follow the look settled in `BRIEF.md`.

1. **Separate looks from rules.** The server keeps only invisible collision shapes and state attributes. The client attaches meshes, animation and effects based on those attributes. `tests/loop.luau` then survives a complete change of art.
2. **List the meshes** before modelling: name, size in studs, origin, facing, triangle limit. Split characters into head, body and legs so they can move. Model team-coloured parts in light grey and tint them in the game.
3. **Light before meshes.** Set shadows, sky, fog and water colour, and take a picture while everything is still blocks. This step alone changes the whole feeling.
4. **Model** with Blender in the background, one process. Look at renders from the real game camera and fix the weakest piece first. `mesh/pack.py` packs, `mesh/Kit.luau` copied to `src/client/Kit/init.luau` loads, with no upload to Roblox. Blender's Python needs `numpy` and `zstandard`. No Blender: build from bevelled Parts and take care of the light.
5. **A pose for every state:** stand, run, wind up, strike, get hit, win. Players must be able to read the coming attack from the pose alone.
   Drive motion with springs (target, stiffness, damping) for squash, ears, cloth and tails: states only set targets, the springs give the follow-through. On a sudden change of velocity, add the difference to the body's lean spring.
   Where the chosen look has characters with faces, give them a loose part or two for the springs to move, and eye layers (such as closed, hurt, happy) placed over the face.
   The picture may run a little behind the rules. For example, when someone falls off, the server counts it at once, while the picture can hang in the air for about 0.3 seconds before the drop. The results screen waits for such a motion to finish.
6. **Look at four moments:** round start, fight, end of round, results. Close Blender before opening Studio.

### HUD, sound and motion

- **HUD:** draw two clearly different directions over a real screenshot, each with three scenes (playing, countdown, results). The reason for each must come from this game. Build only after the user picks. Write down measurements (centre, size, colour) while drawing. Small pictures can be loaded through `EditableImage` without an upload: keep the packed pixels in a StringValue, as `mesh/Kit.luau` does for meshes, and hold on to the image object or the picture disappears.
- **Sound:** find it with the Studio MCP tool `search_asset`. `studio.py` does not offer it: if you do not have the tool, ask the user to turn on Claude Code in Studio under Assistant Settings, MCP Servers, Quick connect, and restart Claude Code. Prefer the creators `ProSoundEffects` and `APMOfficial`. Play the candidates in Play, record, measure where each gets loud, then let a person or an agent that can hear choose. Note start point, speed, volume and cut for each.
- **Film first, fix second:** record the current version and cut an enlarged contact sheet of the action, 12 pictures a second. Stills do not show effects turning the wrong way, stiff bodies or bad timing.

## When to use several agents

One agent does milestones 0 and 1: splitting that early only produces rules that disagree. Once the first round runs and the user allows several agents:

1. Write attribute names, events and timings into `BRIEF.md`. Each file has one writer. Only one agent drives Studio.
2. A brief for an agent holds: the user's words, the files it may change, the approved things it must not touch, and how to report (seen, measured, or only read in code).
3. A fresh agent only reads the code and looks for bugs. Each bug gets a concrete situation, a line and the smallest fix. Have it look at: dying, leaving, joining late, time running out during an attack, clients sending nonsense, network lag.
4. After the fixes, another fresh agent checks just what changed. Expect it to find more.

## Traps already met

- `require` in a test returns a different copy of the module than the running one, so it does not show real state. Read and set attributes instead.
- A test fails while the code looks right: suspect the test first (a bot already fighting, a target healing itself, a window without focus). Run it once more, and if it still fails, fix it.
- Overbright picture or no shadows although `LightingStyle` is set: the Rojo file lacks `Technology: Future`, so Studio switches to `Soft` and raises `Brightness`. The template has the line.
- `AutomaticSize` measures from the top left. A child in the middle (`AnchorPoint` 0.5) makes the frame narrower than its text.
- Things right in front of a character are often hidden by its body. Work it out from the camera angle first.
- `shot` and `film` cannot capture a `BillboardGui`. Name tags in a `ScreenGui`, placed with `WorldToViewportPoint`, are captured and scale with the screen.
- `TextSize` measures the whole line, not the letters: Nunito needs about 1.33 times the size in a mock-up. The limit is 100, use `UIScale` beyond that.
- The first play of a sound is about 0.4 seconds late even after `PreloadAsync`. While loading, play each one once with `Volume = 0`.
- Roblox destroys a leaving player's character before `PlayerRemoving` can keep it. If the round still needs it, build a stand-in body and copy the attributes over, then let it drop out or hand it to a bot, as the game's rules say.
- A one-person test misses joining and leaving mid-round. Run `pvp` before handing over, with your own fight added to `tests/pvp.luau`.
- An `EditableMesh` in a `ViewportFrame` is sometimes blank for a whole session, without an error. For still portraits, render pictures ahead of time.
- `EditableMesh` and `EditableImage` worked in these local builds, but published games refuse them until the owner is 13+ and ID verified and has turned on "Allow Mesh / Image APIs" in Game Settings, Security. Say so before the user plans to publish.
- Before handing over, film a whole round nobody staged. A line `-- @Cut` splits the film into several files, because Studio stops recording at 30 seconds.
- Take single pictures with `shot` when you need one. No loops of captures and key presses: they strain the computer, and one picture from the middle of a round is usually enough.
- The Studio window must be visible on screen. Minimised, pictures are black and memory keeps growing.
- Before judging FPS, also measure standing still in the same Play.
- One computer does not show network lag. For games between people, set `IncomingReplicationLag` in a two-client test before saying it works online.

## Handing over

In this order: which file to open and which keys to press, what was tested, **what was not tested**, which assumptions the user should confirm, and one question for the next milestone.
