# /// script
# requires-python = ">=3.11"
# dependencies = ["mcp<2"]
# ///
"""Build a prototype with Rojo and drive it in a local Roblox Studio, on Windows or macOS. Never publishes.

  check           say what this computer still needs. Works in any folder
Run the rest from the game folder (the one with default.project.json):
  open            compile every script, build the next build/<name>-N.rbxl, open it in Studio
  test [FILE]     fresh Play, run each "-- @Server title" / "-- @Client title" block (default tests/loop.luau)
  shot OUT.png [SECONDS] [KEYS]   fresh Play, wait for Phase "Playing", hold KEYS (W,D,...) for SECONDS, save the player's view
  film OUT.mp4 [FILE]   fresh Play, record while the blocks of FILE run (default tests/film.luau), print when each began.
                  Films may also use "-- @Keys +W 800 Space 300 -W": + holds a key, - lets go, a bare name taps, a number waits in ms
                  A line "-- @Cut" starts a new file, because Studio stops recording at 30 seconds
  pvp [FILE]      run FILE (default tests/pvp.luau) in Edit: it starts two simulated players itself and returns PASS or FAIL
  close           close the build this script opened
Start it with: uv run studio.py ACTION   (uv brings Python and the mcp package)
Without uv: Python 3.11+ and: pip install "mcp<2"
"""
import asyncio
import base64
import json
import os
import re
import shutil
import subprocess
import sys
import time
from contextlib import asynccontextmanager
from datetime import timedelta
from pathlib import Path

if sys.version_info < (3, 11):
    raise SystemExit("Python 3.11 or newer is needed, or start this with: uv run")
try:
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client
except ModuleNotFoundError:
    raise SystemExit('Missing Python package. Start this with "uv run", or run: pip install "mcp<2"')

sys.stdout.reconfigure(encoding="utf8")
MAC = sys.platform == "darwin"
TOOLS = {"rojo": "rokit add --global rojo-rbx/rojo", "lune": "rokit add --global lune-org/lune"}
MCP_OFF = "In Studio open Assistant, then its settings, MCP Servers, and turn on the Studio MCP server."
game = Path.cwd()
name = None
BUSY = "This build is in Play: a player, or a test that was interrupted. Press Stop in Studio first, or End Session in a simulated window if it was pvp."
COMPILE = """
local fs, luau = require("@lune/fs"), require("@lune/luau")
local bad = 0
local function walk(dir)
    for _, entry in fs.readDir(dir) do
        local path = dir .. "/" .. entry
        if fs.isDir(path) then walk(path)
        elseif path:match("%.luau$") then
            local ok, err = pcall(luau.compile, fs.readFile(path))
            if not ok then bad += 1 print(path, err) end
        end
    end
end
walk("src")
assert(bad == 0, bad .. " files do not compile")
"""


MARK = f"== run {os.getpid()} {time.time()}"


def number(path):
    return int(re.search(r"-(\d+)\.rbxl$", str(path))[1])


def builds():
    return sorted((p for p in (game / "build").glob(f"{name}-*.rbxl") if re.search(r"-\d+\.rbxl$", p.name)), key=number)


def read_blocks(file):
    text = Path(file).read_text("utf8")
    blocks = re.findall(r"^-- @(Server|Client|Keys|Cut)(.*)\n((?:(?!-- @).*\n?)*)", text, re.M)
    marks = re.findall(r"^\s*--\s*@", text, re.M)
    assert blocks and len(blocks) == len(marks), 'Every "-- @" line must start a block: -- @Server title or -- @Client title, and in films also -- @Keys or -- @Cut'
    return blocks


def key_step(word):
    if word.isdigit():
        return {"action": "wait", "wait_time_ms": int(word)}
    return {"action": {"+": "keyDown", "-": "keyUp"}.get(word[0], "keyPress"), "key_code": word.lstrip("+-")}


def studio_folder():
    """Where Studio's own programs live on this computer."""
    if MAC:
        places = [root / "Applications/RobloxStudio.app/Contents/MacOS" for root in (Path("/"), Path.home())]
    elif sys.platform == "win32":
        import winreg

        places = sorted((Path(os.environ["LOCALAPPDATA"]) / "Roblox/Versions").glob("*"), key=os.path.getmtime, reverse=True)
        try:  # Studio notes where it runs from, which also covers unusual installs
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Roblox\RobloxStudio") as key:
                places.insert(0, Path(winreg.QueryValueEx(key, "ContentFolder")[0]).parent)
        except OSError:
            pass
    else:
        raise SystemExit("Roblox Studio only exists for Windows and macOS.")
    for place in places:
        if (place / ("StudioMCP" if MAC else "StudioMCP.exe")).exists():
            return place
    raise SystemExit("Roblox Studio with its MCP server was not found. Install or update it from https://create.roblox.com and open it once.")


def launch(file):
    if MAC:  # -n: a window of our own, whatever the user already has open
        subprocess.run(["open", "-n", "-a", str(studio_folder().parents[1]), str(file)], check=True)
    else:
        subprocess.Popen([studio_folder() / "RobloxStudioBeta.exe", str(file)], creationflags=subprocess.DETACHED_PROCESS)


def video_in(answer):
    """video_capture answers with JSON that names the files it wrote."""
    found = re.findall(r'"([^"]+\.mp4)"', answer)
    assert found, "Studio recorded nothing. Is the disk full? It said: " + answer[:500]
    return json.loads(f'"{found[0]}"')


@asynccontextmanager
async def mcp():
    quiet = open(os.devnull, "w")  # the server logs a harmless warning per connection
    async with stdio_client(StdioServerParameters(command=str(studio_folder() / ("StudioMCP" if MAC else "StudioMCP.exe"))), quiet) as io, ClientSession(*io, read_timeout_seconds=timedelta(minutes=6)) as client:
        await client.initialize()

        async def call(tool, **args):
            result = await client.call_tool(tool, args)
            text = "\n".join(c.text for c in result.content if c.type == "text")
            if result.isError:
                raise RuntimeError(text)
            images = [c.data for c in result.content if c.type == "image"]
            return images[0] if images else text

        yield call


async def find(call, file, seconds):
    """The Studio showing this exact build. Other windows belong to the user."""
    every = []
    for _ in range(seconds):
        every = json.loads(await call("list_roblox_studios"))["studios"]
        mine = [s for s in every if s.get("file") == file]
        assert len(mine) < 2, f"Two Studio windows show {file}. Close one."
        if mine:
            return mine[0]
        await asyncio.sleep(1)
    raise SystemExit(f"{file} is not open in Studio. Open now: {[s.get('file') or s.get('name') for s in every]}\n"
                     f"No window at all: open {game / 'build' / file} by hand. Window is there: {MCP_OFF} Running open again only opens another window.")


@asynccontextmanager
async def play(call, studio):
    assert studio["mode"] == "Edit", BUSY

    async def on(tool, **args):
        return await call(tool, studio_id=studio["id"], **args)

    # Studio keeps the log of earlier runs, so mark where this one starts.
    await on("execute_luau", datamodel_type="Edit", code=f'print("{MARK}")')
    await on("start_stop_play", is_start=True)
    try:
        for _ in range(60):
            try:
                ready = await on("execute_luau", datamodel_type="Client",
                                 code="local p = game.Players.LocalPlayer return tostring(game:IsLoaded() and p.Character ~= nil)")
                if "true" in ready:
                    break
            except RuntimeError:
                pass  # the client DataModel does not exist yet
            await asyncio.sleep(1)
        else:
            raise SystemExit("No character after 60 s:\n" + (await on("get_console_output"))[-3000:])
        yield on
    finally:
        await on("start_stop_play", is_start=False)


async def close(call, then_open=None):
    """Close our previous build. With then_open, load that file in the same window. True when done."""
    names = {b.name for b in builds()}
    for _ in range(8):  # open windows take a few seconds to register
        every = json.loads(await call("list_roblox_studios"))["studios"]
        mine = [s for s in every if s.get("file") in names]
        assert len(mine) < 2, f"Several builds of {name} are open. Close all but one."
        if mine:
            break
        await asyncio.sleep(1)
    else:
        return False
    assert mine[0]["mode"] == "Edit", BUSY
    others = {s["id"] for s in every} - {mine[0]["id"]}
    # A playtest marks the place unsaved and closing would wait on a prompt. Saving into the
    # old numbered build skips it and keeps anything the user changed by hand.
    await call("save_place", studio_id=mine[0]["id"])
    await call("close_place", studio_id=mine[0]["id"])
    if not then_open:
        return True
    # The window returns to the start page under a new id, or Studio quits. Seen both.
    for _ in range(8):
        await asyncio.sleep(1)
        for s in json.loads(await call("list_roblox_studios"))["studios"]:
            if s["id"] not in others and not s.get("file"):
                try:
                    await call("open_place", studio_id=s["id"], file_path=str(then_open))
                    return True
                except RuntimeError:
                    pass
    return False


async def doctor():
    bad = 0

    def say(ok, what, fix):
        nonlocal bad
        bad += not ok
        print("ok     " if ok else "MISSING", what, "" if ok else "-> " + fix)

    for tool, fix in TOOLS.items():
        say(shutil.which(tool), tool, f"{fix}   (rokit: https://github.com/rojo-rbx/rokit, then open a new terminal)")
    try:
        say(True, f"Roblox Studio in {studio_folder()}", "")
    except SystemExit as error:
        say(False, "Roblox Studio", str(error))
    else:
        async with mcp() as call:
            for _ in range(8):  # open windows take a few seconds to register
                windows = json.loads(await call("list_roblox_studios"))["studios"]
                if windows:
                    break
                await asyncio.sleep(1)
        say(windows, "Studio answers over MCP", "Open Studio and sign in. " + MCP_OFF)
    if bad:
        raise SystemExit("NOT READY")


async def main(action, *args):
    global name
    if action == "check":
        return await doctor()
    if not (game / "default.project.json").exists():
        raise SystemExit("Run this in the folder with default.project.json")
    name = json.loads((game / "default.project.json").read_text("utf8"))["name"]
    assert name != "Prototype", "Give this game its own name in default.project.json. Studio windows are matched by it."
    if action == "open":
        for tool, fix in TOOLS.items():
            assert shutil.which(tool), f"{tool} is not installed. Run: {fix}"
        check = game / "build/compile.luau"
        check.parent.mkdir(exist_ok=True)
        check.write_text(COMPILE, "utf8")
        if subprocess.run(["lune", "run", str(check)], cwd=game).returncode:
            raise SystemExit("Fix the scripts above first")
        file = game / "build" / f"{name}-{number(builds()[-1]) + 1 if builds() else 1}.rbxl"
        subprocess.run(["rojo", "build", "-o", str(file)], check=True, cwd=game)
        async with mcp() as call:
            if not await close(call, file):
                launch(file)
            await find(call, file.name, 240)
        print("Opened", file)
        return
    async with mcp() as call:
        if action == "close":
            print("Closed" if await close(call) else "Nothing to close")
            return
        assert builds(), "Run open first"
        sources = [game / "default.project.json", *(p for p in (game / "src").rglob("*") if p.is_file())]
        assert builds()[-1].stat().st_mtime >= max(s.stat().st_mtime for s in sources), "src changed since the last build. Run open first"
        studio = await find(call, builds()[-1].name, 20)
        if action == "test":
            blocks = read_blocks(args[0] if args else "tests/loop.luau")
            failed = False
            async with play(call, studio) as on:
                for side, title, code in blocks:
                    try:
                        print(f"ok   {side}{title} ->", await on("execute_luau", datamodel_type=side, code=code), flush=True)
                    except RuntimeError as error:
                        failed = True
                        print(f"FAIL {side}{title} ->", str(error)[-1500:], flush=True)
                        break
                console = (await on("get_console_output")).rsplit(MARK, 1)[-1].splitlines()
            errors = [i for i, line in enumerate(console) if "Stack Begin" in line or "Infinite yield" in line]
            for i in errors[:5]:
                print("console:", *console[max(0, i - 1):i + 3], sep="\n  ")
            if failed or errors:
                raise SystemExit("NOT PASSED")
        elif action == "pvp":
            assert studio["mode"] == "Edit", BUSY
            answer = await call("execute_luau", studio_id=studio["id"], datamodel_type="Edit", code=Path(args[0] if args else "tests/pvp.luau").read_text("utf8"))
            print(answer)
            if "PASS" not in answer:
                raise SystemExit("NOT PASSED")
        elif action == "film":
            blocks = read_blocks(args[1] if args[1:] else "tests/film.luau")

            def keep(answer, out):
                Path(out).resolve().parent.mkdir(parents=True, exist_ok=True)
                shutil.move(video_in(answer), out)
                print("Saved", out)

            parts = 1
            async with play(call, studio) as on:
                await on("video_capture", datamodel_type="Client", is_start=True)
                start = time.time()
                try:
                    for side, title, code in blocks:
                        print(f"{time.time() - start:6.2f} s  {side}{title}", flush=True)
                        if side == "Cut":  # a new file before Studio stops at 30 s
                            answer = await on("video_capture", datamodel_type="Client", is_start=False)
                            keep(answer, Path(args[0]).with_stem(f"{Path(args[0]).stem}-{parts}"))
                            parts += 1
                            await on("video_capture", datamodel_type="Client", is_start=True)
                        elif side == "Keys":
                            await on("user_keyboard_input", datamodel_type="Client", actions=[key_step(word) for word in title.split()])
                        else:
                            answer = await on("execute_luau", datamodel_type=side, code=code)
                            if answer.strip() not in ("", "nil"):
                                print("        ", answer)
                    print(f"{time.time() - start:6.2f} s  end")
                finally:
                    last = await on("video_capture", datamodel_type="Client", is_start=False)
            keep(last, args[0])
        elif action == "shot":
            out, seconds, keys = args[0], float(args[1]) if args[1:] else 2, args[2].split(",") if args[2:] else []
            Path(out).resolve().parent.mkdir(parents=True, exist_ok=True)
            async with play(call, studio) as on:
                await on("execute_luau", datamodel_type="Server", code="""
                    local stop = os.clock() + 30
                    while game.ReplicatedStorage:GetAttribute("Phase") ~= "Playing" do
                        assert(os.clock() < stop, "Phase never became Playing")
                        task.wait(0.1)
                    end""")
                for key in keys:
                    await on("user_keyboard_input", datamodel_type="Client", actions=[{"action": "keyDown", "key_code": key}])
                await asyncio.sleep(seconds)
                image = await on("screen_capture", datamodel_type="Client", capture_id="ScreenCapture_1")
                for key in keys:
                    await on("user_keyboard_input", datamodel_type="Client", actions=[{"action": "keyUp", "key_code": key}])
            Path(out).write_bytes(base64.b64decode(image))
            print("Saved", out)
        else:
            raise SystemExit(__doc__)


if len(sys.argv) < 2:
    raise SystemExit(__doc__)
try:
    asyncio.run(main(*sys.argv[1:]))
except BaseExceptionGroup as group:
    while isinstance(group, BaseExceptionGroup):
        group = group.exceptions[0]
    if isinstance(group, (SystemExit, AssertionError, RuntimeError)):
        raise SystemExit(str(group)) from None
    raise group
