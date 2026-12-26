local tags = game:GetService("CollectionService")
local encoding = game:GetService("EncodingService")
local shared = game.ReplicatedStorage:WaitForChild("Shared")
local mesh = require(shared:WaitForChild("PackedMesh"))
local geometry = shared:WaitForChild("Geometry")
local cache = {}

-- Follow the perimeter from one entrance post to the other, sharing corners.
local posts, spans = {}, {}
local function run(x, z, dx, dz, count)
	for i = 0, count - 1 do
		local p = CFrame.new(x + dx * i, 0, z + dz * i) * CFrame.Angles(0, dz == 0 and 0 or math.pi / 2, 0)
		table.insert(posts, p)
		table.insert(spans, p + Vector3.new(dx / 2, 0, dz / 2))
	end
end
run(-8, -24, -8, 0, 3)
run(-32, -24, 0, 8, 9)
run(-32, 48, 8, 0, 8)
run(32, 48, 0, -8, 9)
run(32, -24, -8, 0, 3)
table.insert(posts, CFrame.new(8, 0, -24))

local function build(slots)
	local source = assert(geometry:WaitForChild("Fence" .. slots, 10))
	local packed = encoding:Base64Decode(buffer.fromstring(source.Value))
	local json = encoding:DecompressBuffer(packed, Enum.CompressionAlgorithm.Zstd)
	local parts = {}
	for _, data in game:GetService("HttpService"):JSONDecode(buffer.tostring(json)) do
		local part = mesh(data)
		if part.Name:match("Glow$") then
			part.Material = Enum.Material.Neon
			part.CastShadow = false
		end
		table.insert(parts, part)
	end
	return parts
end

-- Retain a visible boundary on clients without EditableMesh permission or budget.
local function fallback(slots)
	local colors = { "16C9B1", "23CCFF", "1A917C", "C595FF", "FF9332", "6B5FFF" }
	local parts = {}
	for _, name in { "Post", "Span" } do
		local p = Instance.new("Part")
		p.Name, p.Anchored = name, true
		p.CanCollide, p.CanTouch, p.CanQuery = false, false, false
		p.Color = Color3.fromHex(colors[slots-2])
		p.Size = if name == "Post" then Vector3.new(1.35, 3.6, 1.35) else Vector3.new(7, 0.4, 0.4)
		p.CFrame = CFrame.new(0, if name == "Post" then 1.8 else 2.5, 0)
		table.insert(parts, p)
	end
	return parts
end

local function install(anchor, slots, parts)
	local fence = Instance.new("Model")
	fence.Name = "Fence"
	fence:SetAttribute("Slots", slots)
	for _, source in parts do
		for _, offset in (source.Name:match("^Post") and posts or spans) do
			local piece = source:Clone()
			piece.CFrame = anchor.CFrame * offset * source.CFrame
			piece.Parent = fence
		end
	end
	local old = anchor:FindFirstChild("Fence")
	fence.Parent = anchor
	if old then old:Destroy() end
end

local function refresh(anchor)
	if not anchor.Parent then return end
	local slots = anchor:GetAttribute("Slots")
	if not slots then return end
	if not cache[slots] then
		-- Coalesce concurrent requests while the engine cooks the MeshParts.
		cache[slots] = {}
		local ok, parts = pcall(build, slots)
		if not ok then
			warn("Habitat mesh unavailable", slots, parts)
			parts = fallback(slots)
		end
		cache[slots] = parts
		for _, other in tags:GetTagged("HabitatFence") do
			if other:GetAttribute("Slots") == slots then install(other, slots, parts) end
		end
	elseif #cache[slots] > 0 then
		install(anchor, slots, cache[slots])
	end
end

local function watch(anchor)
	anchor:GetAttributeChangedSignal("Slots"):Connect(function() refresh(anchor) end)
	task.defer(refresh, anchor)
end
tags:GetInstanceAddedSignal("HabitatFence"):Connect(watch)
for _, anchor in tags:GetTagged("HabitatFence") do watch(anchor) end
