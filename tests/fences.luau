-- Studio Play client. Exercise the center plot locally without spending cash.
local tags = game:GetService("CollectionService")
local result = {}
local original
local a
for _, anchor in tags:GetTagged("HabitatFence") do
	if anchor.Position.X == 0 then
		a = anchor
	end
end
assert(a and a:WaitForChild("Fence", 10))
original = a:GetAttribute("Slots")
if require(game.ReplicatedStorage.Shared.BaseLayout).enabled then
	local count = a:GetAttribute("Chambers")
	for slots = 3, 14 do
		for tubes = 1, 3 do
			a:SetAttribute("Slots",slots)
			a:SetAttribute("Chambers",tubes)
			local start = os.clock()
			assert(a:FindFirstChild("Fence"), "upgrade removed the active base")
			repeat task.wait() until (a.Fence:GetAttribute("Slots")==slots and a.Fence:GetAttribute("Chambers")==tubes) or os.clock()-start>15
			assert(a.Fence:GetAttribute("Slots")==slots and a.Fence:GetAttribute("Chambers")==tubes)
			local lenses=0
			for _,part in a.Fence:GetChildren() do
				assert(not part.CanCollide and not part.CanQuery)
				if part.Name:find("_Chamber_Glow_") then
					assert(part.TextureID == "" and part.Material == Enum.Material.Neon)
				end
				if part.Name:match("_Left_") or part.Name:match("_Right_") then
					local offset = a.CFrame:PointToObjectSpace(part.Position).X - 20
					local source = game.ReplicatedStorage.Shared.BaseV04[string.format("L%02d", slots - 2)][part.Name]
					assert(math.abs(math.abs(offset) - math.abs(source.Position.X) - (tubes - 2) * 3.5) < 0.01)
				end
				if part.Name:find("_Chamber_Lens_") then lenses+=1 end
			end
			assert(lenses==tubes)
		end
	end
	task.wait(.3)
	assert(not a:FindFirstChild("RetiringFence"))
	a:SetAttribute("Chambers",count)
	a:SetAttribute("Slots",original)
	return "36 layouts"
end
for i = 3, 8 do
	a:SetAttribute("Slots", i)
	local start = os.clock()
	repeat
		task.wait()
	until a.Fence:GetAttribute("Slots") == i or os.clock() - start > 8
	assert(a.Fence:GetAttribute("Slots") == i)
	local posts, spans = 0, 0
	for _, part in a.Fence:GetChildren() do
		assert(part:IsA("MeshPart") and not part.CanCollide and not part.CanQuery, part.Name)
		local p = part:GetPivot().Position - a.Position
		if part.Name == "PostShell" then
			posts += 1
		elseif part.Name == "SpanShell" then
			spans += 1
		end
		assert(p.Z > -23.9 or math.abs(p.X) >= 7.99)
	end
	assert(posts == 33 and spans == 32)
	table.insert(result, { i, #a.Fence:GetChildren() })
end
a:SetAttribute("Slots", original)
return result
