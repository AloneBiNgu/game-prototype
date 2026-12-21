-- One staged moment, filmed by: studio.py film out.mp4. Stage it with @Server blocks, play it with real keys.
-- @Server wait for the round
local stop = os.clock() + 30
while game.ReplicatedStorage:GetAttribute("Phase") ~= "Playing" do
	assert(os.clock() < stop, "Phase never became Playing")
	task.wait(0.1)
end
-- @Keys 500 +W 1500 Space 500 -W 1000
