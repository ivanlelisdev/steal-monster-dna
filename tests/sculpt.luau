-- Run in the Studio client during Play.
local M = require(game.ReplicatedStorage.Shared.Models)
local failed = {}
for i = 1, 40 do
	local m = M.make(i, 1)
	m:ScaleTo(2)
	m:PivotTo(CFrame.new(0, 30, -42))
	m.Parent = workspace
	local skin = m:WaitForChild("Sculpt", 2)
	if skin then
		assert(skin.Head:IsA("MeshPart"))
		if i == 1 then
			assert(#skin:GetChildren() == 7)
			for _, pose in { "idle", "walk", "run", "attack", "extract", "sleep", "celebrate", "idle" } do
				for frame = 0, 60 do
					local t = frame / 30
					local base = CFrame.new(t, 30, -42) * CFrame.Angles(0, t, 0)
					M.animate(m, pose, t, base)
					local body = skin.Body
					for _, part in skin:GetChildren() do
						local rest = part:GetAttribute("Rest").Position - body:GetAttribute("Rest").Position
						local delta = part:GetPivot().Position - body:GetPivot().Position
						assert(
							(delta - base:VectorToWorldSpace(rest * m:GetScale())).Magnitude < 0.001,
							pose .. part.Name
						)
					end
				end
			end
		end
		for _, pose in { "idle", "walk", "run", "extract" } do
			M.animate(m, pose, 0.61)
			assert((skin.Head:GetPivot().Position - m:GetPivot().Position).Magnitude < 10)
		end
	else
		table.insert(failed, i)
	end
	m:Destroy()
end
assert(#failed == 0, "Missing meshes " .. table.concat(failed, ","))
return "40 client models passed"
