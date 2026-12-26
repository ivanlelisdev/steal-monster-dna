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
