local Jaw = {}
local mouths = {}

function Jaw.bind(part, mesh, vertices, center, target)
	local points = {}
	for index, id in vertices do
		local i = index * 6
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
