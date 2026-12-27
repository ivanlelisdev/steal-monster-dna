local Jaw = {}
local mouths = {}

function Jaw.bind(part, target)
	-- A fixed-size copy can still move vertices without storing editable topology per guardian.
	local assets = game:GetService("AssetService")
	local center = part.Position
	local mesh = assert(assets:CreateEditableMeshAsync(part.MeshContent, { FixedSize = true }), "Mesh memory exhausted")
	local ok, copy = pcall(assets.CreateMeshPartAsync, assets, Content.fromObject(mesh))
	if not ok then
		mesh:Destroy()
		error(copy)
	end
	copy.TextureContent = part.TextureContent
	part:ApplyMesh(copy)
	copy:Destroy()
	local points = {}
	for index, id in mesh:GetVertices() do
		local i = (index - 1) * 6
		local open = Vector3.new(buffer.readi16(target, i), buffer.readi16(target, i+2), buffer.readi16(target, i+4))
		points[id] = { mesh:GetPosition(id), open / 4096 - center }
	end
	mouths[part] = { mesh = mesh, points = points, alpha = 0 }
	part.Destroying:Once(function()
		mouths[part] = nil
		mesh:Destroy()
	end)
end

function Jaw.open(part, alpha)
	local state = mouths[part]
	if not state or state.alpha == alpha then return end
	state.alpha = alpha
	for id, pair in state.points do
		state.mesh:SetPosition(id, pair[1]:Lerp(pair[2], alpha))
	end
end

return Jaw
