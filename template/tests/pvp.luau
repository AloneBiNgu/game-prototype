-- Run with studio.py pvp, in Edit. Starts two simulated people, keeps nothing. Add your own fight where marked.
local state, server = game.ReplicatedStorage, game:GetService("ServerScriptService")
local probe = Instance.new("RemoteEvent")
probe.Name, probe.Parent = "Probe", state
local client = Instance.new("Script")
client.RunContext = Enum.RunContext.Client
client.Source = [==[
local probe, errors = game.ReplicatedStorage:WaitForChild("Probe"), {}
game:GetService("ScriptContext").Error:Connect(function(message) table.insert(errors, message) end)
probe.OnClientEvent:Connect(function(action)
	if action == "Leave" then game:GetService("StudioTestService"):LeaveTest()
	elseif action == "Report" then probe:FireServer("Report", errors) end
end)
probe:FireServer("Ready")
]==]
client.Parent = probe
local runner = Instance.new("Script")
runner.Name = "PvpTest"
runner.Source = [==[
local state, players, service = game.ReplicatedStorage, game.Players, game:GetService("StudioTestService")
local probe, ready, reports, checks, errors = state.Probe, {}, {}, {}, {}
game:GetService("ScriptContext").Error:Connect(function(message) table.insert(errors, message) end)
probe.OnServerEvent:Connect(function(p, what, value) if what == "Ready" then ready[p] = true else reports[p] = value end end)
local function waitFor(name, test, limit)
	local stop = os.clock() + (limit or 5)
	while not test() do
		assert(os.clock() < stop, "never happened: " .. name)
		task.wait()
	end
	table.insert(checks, name)
end
local function phase(name) return function() return state:GetAttribute("Phase") == name end end
local function joined(count) return function() local all = players:GetPlayers() return #all == count and ready[all[count]] end end
local function nextRound()
	state:SetAttribute("TimeLeft", math.min(state:GetAttribute("TimeLeft"), 0.5))
	waitFor("results", phase("Results"), 10)
	waitFor("next round", phase("Playing"), 30)
end
local function clean(p)
	reports[p] = nil
	probe:FireClient(p, "Report")
	waitFor("report", function() return reports[p] end)
	assert(#reports[p] == 0, p.Name .. " client error: " .. table.concat(reports[p], " / "))
end
local function alive(p)
	local body = p.Character and p.Character:FindFirstChildOfClass("Humanoid")
	return body and body.Health > 0
end
local function test()
	waitFor("first person", joined(1), 90)
	local a = players:GetPlayers()[1]
	waitFor("alone in a round", phase("Playing"), 30)
	service:AddPlayers(1)
	waitFor("second person joins mid-round", joined(2), 90)
	local b = players:GetPlayers()[2]
	nextRound()
	waitFor("both are in the round", function() return alive(a) and alive(b) end)

	-- Your game: put them face to face, let one use the main verb, assert that the other is affected.

	clean(a)
	clean(b)
	probe:FireClient(b, "Leave")
	waitFor("one leaves mid-round", function() return #players:GetPlayers() == 1 end, 20)
	nextRound()
	waitFor("the other plays on", function() return alive(a) end)
	clean(a)
	assert(#errors == 0, "server error: " .. table.concat(errors, " / "))
end
local ok, err = pcall(test)
service:EndTest((if ok then "PASS " else "FAIL " .. tostring(err) .. " | after: ") .. table.concat(checks, ", "))
]==]
runner.Parent = server
local ok, result = pcall(function() return game:GetService("StudioTestService"):ExecuteMultiplayerTestAsync(1, "Pvp") end)
runner:Destroy()
probe:Destroy()
assert(ok, result)
return result
