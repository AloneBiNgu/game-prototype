# game-prototype

[Tiếng Việt](README.vi.md)

A Claude Code skill that turns a one-line idea into a Roblox prototype you can play for a full round against bots, then improves it one milestone at a time. For Windows and macOS.

## Install

**1. The skill** (same command in PowerShell and in the macOS Terminal)

```
git clone https://github.com/AloneBiNgu/game-prototype "$HOME/.claude/skills/game-prototype"
```

**2. The tools**

- [Roblox Studio](https://create.roblox.com). Open it, sign in, then turn on its MCP server: Assistant, settings, MCP Servers.
- [uv](https://docs.astral.sh/uv/getting-started/installation/), which brings Python by itself.
- [Rokit](https://github.com/rojo-rbx/rokit), then:

```
rokit add --global rojo-rbx/rojo
rokit add --global lune-org/lune
```

**3. Check.** With Studio open, this lists what is still missing and how to fix it:

```
uv run "$HOME/.claude/skills/game-prototype/scripts/studio.py" check
```

## Use

Open Claude Code in any folder and type your idea, in your own language:

```
/game-prototype sheep ramming each other on an island that melts away
```

Claude writes a short brief for you to correct once, builds the first round from simple blocks, tests it in Studio, and stops for you to play before going on.

## What works where

| | Status |
|---|---|
| Windows | Used to build a complete game, on one computer so far |
| macOS | Paths checked against Studio's Mac package. **Not yet played on a real Mac**, reports are welcome |
| Linux | No. Roblox Studio does not exist for it |

Tried on one round-based arena game. Other genres need their own round and `tests/loop.luau`.

Blender is optional, for custom meshes. Its Python then needs `numpy` and `zstandard`.

## Inside

| File | Job |
|---|---|
| `SKILL.md` | The milestones, and the traps already met |
| `scripts/studio.py` | Builds, tests, takes pictures, films and runs two simulated players in Studio. Never publishes |
| `template/` | Rojo project and sample tests |
| `mesh/` | Brings Blender meshes into the game without uploading them |

## License

[MIT](LICENSE)
