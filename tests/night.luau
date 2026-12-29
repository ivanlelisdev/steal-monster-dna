-- Studio Play client. Check the packed models at two sizes through turns and stops.
local M = require(game.ReplicatedStorage.Shared.Models)
local frames = 0
for _, id in {28, 44} do
	local m = M.make(id, 1)
	m.Parent = workspace
	local skin = assert(m:WaitForChild("Sculpt", 12), m.Name)
	assert(#skin:GetChildren() == (if id == 28 then 5 else 9))
	local offsets = {}
	for _, part in skin:GetChildren() do
		assert(part:IsA("MeshPart") and part.TextureContent ~= Content.none)
		offsets[part] = part:GetAttribute("Rest").Position - skin.Body:GetAttribute("Rest").Position
	end
	for _, scale in {0.65, 1.5} do
		m:ScaleTo(scale)
		for _, pose in {"idle", "walk", "run", "idle", "run", "extract", "attack", "celebrate", "sleep"} do
			for i = 0, 30 do
				local t = i / 30
				local base = CFrame.new(0, 100, t) * CFrame.Angles(0, t * 3, 0)
				M.animate(m, pose, t, base)
				for part, rest in offsets do
					local delta = skin.Body:GetPivot():PointToObjectSpace(part:GetPivot().Position) / scale - rest
					if id == 44 and table.find({"Left", "Right", "RearLeft", "RearRight"}, part.Name) then
						assert(math.abs(delta.Y) < 0.21, part.Name)
						delta *= Vector3.new(1, 0, 1)
					end
					assert(delta.Magnitude < 0.001, pose .. part.Name)
				end
				frames += 1
			end
		end
		M.animate(m, "walk", 0.72, nil, 0)
		local stopped = {}
		for part in offsets do stopped[part] = part:GetPivot() end
		M.animate(m, "idle", 0.72)
		for part, cf in stopped do assert(cf:FuzzyEq(part:GetPivot(), 0.001), part.Name) end
	end
	m:Destroy()
end
return frames
