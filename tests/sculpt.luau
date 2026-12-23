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
