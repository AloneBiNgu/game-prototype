-- @Server the match starts by itself
local game_ = game.ReplicatedStorage
for _ = 1, 100 do
    if game_:GetAttribute("Phase") == "Playing" then break end
    task.wait(0.2)
end
assert(game_:GetAttribute("Phase") == "Playing", "stuck in " .. tostring(game_:GetAttribute("Phase")))
return "round " .. game_:GetAttribute("Round")

-- @Server time runs out, someone is named, the next round starts
local state = game.ReplicatedStorage
local function reach(phase, seconds)
    local stop = os.clock() + seconds
    while state:GetAttribute("Phase") ~= phase do
        assert(os.clock() < stop, `wanted {phase}, stuck in {state:GetAttribute("Phase")} at {state:GetAttribute("TimeLeft")} s`)
        task.wait(0.1)
    end
end
reach("Playing", 30)
local round = state:GetAttribute("Round")
state:SetAttribute("TimeLeft", 1)
reach("Results", 10)
local result = state:GetAttribute("Result")
assert(result and result ~= "", "Results without a result")
reach("Playing", 30)
assert(state:GetAttribute("Round") == round + 1, "round did not advance")
return result

-- @Client the player is alive in the new round
local player = game.Players.LocalPlayer
local character = player.Character or player.CharacterAdded:Wait()
assert(character:WaitForChild("Humanoid", 5).Health > 0, "dead at round start")
return character:GetPivot().Position
