-- Studio client during Play. Exercise shared resources and check hinge drift through turns.
local M = require(game.ReplicatedStorage.Shared.Models)
local rigs = {}
for i = 1, 6 do
	local m = M.make(14, i)
	m:ScaleTo(i * 0.4)
	m.Parent = workspace
	local s = assert(m:WaitForChild("Sculpt", 5))
	assert(#s:GetChildren() == 9 and s.Head.TextureContent ~= Content.none)
	table.insert(rigs, m)
	assert(s.Head.MeshContent.Object == rigs[1].Sculpt.Head.MeshContent.Object)
	local hinge = s.Jaw:GetAttribute("Rest").Position - s.Head:GetAttribute("Rest").Position
	for _, pose in { "idle", "walk", "run", "idle", "run", "extract", "celebrate" } do
		for f = 0, 25 do
			local t = f / 30
			local base = CFrame.new(t, 100, 0) * CFrame.Angles(0, t, 0)
			M.animate(m, pose, t, base)
			local relative = s.Head:GetPivot():ToObjectSpace(s.Jaw:GetPivot())
			assert((relative.Position - hinge * m:GetScale()).Magnitude < 0.001)
			if f == 25 then
				local expected = if pose == "run" then -0.59 else 0
				assert(math.abs(relative:ToOrientation() - expected) < 0.001)
				local height = s.Throat.MeshSize.Y - 0.4 * math.sin(expected)
				assert(math.abs(s.Throat.Size.Y / m:GetScale() - height) < 0.001)
			end
		end
	end
end
for _, m in rigs do m:Destroy() end
return "6 wolves passed"
