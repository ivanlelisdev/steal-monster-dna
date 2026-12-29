-- Studio client during Play. Exercise shared resources and check hinge drift through turns.
local M = require(game.ReplicatedStorage.Shared.Models)
local rigs = {}
for _, id in { 4, 38, 22, 26 } do
	local first = #rigs + 1
	for i = 1, 3 do
		local m = M.make(id, i)
		m:ScaleTo(i * 0.4)
		m.Parent = workspace
		local s = assert(m:WaitForChild("Sculpt", 5))
		assert(#s:GetChildren() == (if id == 4 or id == 26 then 8 else 11) and s.Head.TextureContent ~= Content.none)
		table.insert(rigs, m)
		assert(s.Head.MeshContent.Object == rigs[first].Sculpt.Head.MeshContent.Object)
		local hinge = s.Jaw:GetAttribute("Rest").Position - s.Head:GetAttribute("Rest").Position
		for _, pose in { "idle", "walk", "run", "idle", "run", "extract", "celebrate" } do
			for f = 0, 26 do
				local t = f / 30
				local base = CFrame.new(t, 100, 0) * CFrame.Angles(0, t, 0)
				M.animate(m, pose, t, base)
				local relative = s.Head:GetPivot():ToObjectSpace(s.Jaw:GetPivot())
				assert((relative.Position - hinge * m:GetScale()).Magnitude < 0.001)
				if id == 26 then
					for _, pair in
						{
							{ s.Body, s.Head },
							{ s.Body, s.Tail },
							{ s.Tail, s.Fork },
							{ s.Body, s.FinLeft },
							{ s.Body, s.FinRight },
							{ s.Jaw, s.Venom },
						}
					do
						local parent, child = pair[1], pair[2]
						local offset = child:GetAttribute("Rest").Position - parent:GetAttribute("Rest").Position
						assert(
							(parent:GetPivot():PointToObjectSpace(child:GetPivot().Position) - offset * m:GetScale()).Magnitude
								< 0.001
						)
					end
				end
				if f == 26 then
					local expected = if pose == "run"
						then (if id == 4 then -0.76 elseif id == 22 then -0.855 elseif id == 26 then -0.91 else -0.75)
						else 0
					assert(math.abs(relative:ToOrientation() - expected) < 0.001)
					if id == 26 then
						continue
					end
					for _, wing in { s.WingLeft, s.WingRight } do
						local delta = wing:GetAttribute("Rest").Position - s.Body:GetAttribute("Rest").Position
						assert(
							(s.Body:GetPivot():PointToObjectSpace(wing:GetPivot().Position) - delta * m:GetScale()).Magnitude
								< 0.001
						)
					end
					if id == 4 then
						continue
					end
					local height = s.Throat.MeshSize.Y - (if id == 22 then 0.32 else 0.488) * math.sin(expected)
					assert(math.abs(s.Throat.Size.Y / m:GetScale() - height) < 0.001)
				end
			end
		end
	end
end
for _, m in rigs do
	m:Destroy()
end
return "Skybeak, Skyfang, Pyro Drake and Toxin Shark passed"
