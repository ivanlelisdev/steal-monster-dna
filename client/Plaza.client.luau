-- Swap complete shops atomically. Native island geometry stays usable on devices
-- that cannot allocate EditableMesh. Interactions and scores stay server-owned.
local shared = game:GetService("ReplicatedStorage"):WaitForChild("Shared")
local packed = require(shared:WaitForChild("PackedMesh"))
local library = shared:WaitForChild("PlazaMeshes")
local island = workspace:WaitForChild("Island")
local scale = 1 / 0.28

local function install(menu)
	local fallback = island:WaitForChild(menu, 15)
	if not fallback then
		warn("Missing plaza station", menu)
		return
	end
	local origin = fallback:GetAttribute("StationOrigin")
	if not origin then
		fallback:GetAttributeChangedSignal("StationOrigin"):Wait()
		origin = fallback:GetAttribute("StationOrigin")
	end
	local model = Instance.new("Model")
	model.Name = menu .. "Station"
	local ok, message = pcall(function()
		for _, batch in require(library:WaitForChild(menu)) do
			local part = packed(batch)
			part.Parent = model
			part.Size *= scale
			part.Position = origin + part.Position * scale
			if string.sub(part.Name, 1, 5) == "Light" then
				part.Material = Enum.Material.Neon
				part.CastShadow = false
			end
		end
	end)
	if not ok then
		model:Destroy()
		warn("Keeping native plaza station", menu, message)
		return
	end
	model.Parent = island
	for _, p in fallback:GetDescendants() do
		if p:IsA("BasePart") then
			p.LocalTransparencyModifier = 1
			p.CastShadow = false
		end
	end
end

for _, menu in { "Trails", "Leaders", "Sell", "Fusion", "Hybrid" } do
	install(menu)
end
