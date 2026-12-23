local V = if game then Vector3 else require("@lune/roblox").Vector3
local Route = {}
function Route.new(width, depth, count, plazaWidth)
	assert(width >= 64 and width <= 2048 and depth <= 2048 and count >= 1 and count % 1 == 0 and depth / count >= 64)
	local span = depth / count
	local half = width / 2
	local route = { width = width, depth = depth, span = span, centers = {} }
	for i = 1, count do
		route.centers[i] = V.new(0, 0, -(i - 0.4) * span)
	end
	function route.zone(pos)
		if pos.Z >= 0 then
			return if math.abs(pos.X) <= (plazaWidth or width) / 2 then 0 else -1
		end
		if math.abs(pos.X) > half or pos.Z < -depth then
			return -1
		end
		return math.ceil(-pos.Z / span)
	end
	function route.build(parent, palettes, decorate)
		local rng = Random.new(829)
		local function part(x, y, z, w, h, d, color)
			local p = Instance.new("Part")
			p.Size = V.new(w, h, d)
			p.Position = V.new(x, y, z)
			p.Anchored = true
			p.CanTouch = false
			p.Material = Enum.Material.Plastic
			p.TopSurface = Enum.SurfaceType.Studs
			p.LeftSurface = Enum.SurfaceType.Studs
			p.RightSurface = Enum.SurfaceType.Studs
			p.BottomSurface = Enum.SurfaceType.Smooth
			p.Color = color
			p.Parent = parent
			return p
		end
		-- Bound the tile count even on a full 2048 stud footprint.
		local tile = math.max(10, math.sqrt(width * depth / 1600))
		local nx, nz = math.ceil(width / tile), math.ceil(span / tile)
		local dx, dz = width / nx, span / nz
		for i = 1, count do
			local ground, trim, rock = table.unpack(palettes[i])
			local start = -(i - 1) * span
			local alt = ground:Lerp(Color3.new(1, 1, 1), 0.065)
			part(0, -3, start - span / 2, width, 6, span, ground)
			for x = 1, nx do
				for z = 1 + (x % 2), nz, 2 do
					local tilePart = part((x - 0.5) * dx - half, 0.01, start - (z - 0.5) * dz, dx, 0.05, dz, alt)
					tilePart.CanCollide = false
					tilePart.CastShadow = false
				end
			end
			local n = math.ceil(span / 24)
			local step = span / n
			for side = -1, 1, 2 do
				for j = 1, n do
					local z = start - (j - 0.5) * step
					local x = side * (half - 2)
					part(x, 12, z, 4, 24, step, if j % 2 == 0 then rock else rock:Lerp(ground, 0.06))
					part(x, 24.5, z, 4, 1, step, trim)
					if decorate then
						decorate(i, side, j, V.new(side * (half - 11), 0, z), rng)
					end
				end
			end
		end
		part(0, 12, -depth + 1, width, 24, 2, palettes[count][3])
	end
	return route
end
return Route
