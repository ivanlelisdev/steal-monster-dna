-- Offline only. Compare outward-facing rectangles in world space, including rotated trim.
local V = require("@lune/roblox").Vector3
local axes = { V.new(1, 0, 0), V.new(0, 1, 0), V.new(0, 0, 1) }
local function separated(a, b, d, u)
	return math.abs(d:Dot(u))
		>= math.abs(a.u:Dot(u)) + math.abs(a.v:Dot(u)) + math.abs(b.u:Dot(u)) + math.abs(b.v:Dot(u)) - 0.002
end
local function overlaps(a, b)
	local d = b.c - a.c
	return math.abs(d:Dot(a.n)) < 0.012
		and a.n:Dot(b.n) > 0.9999999
		and not separated(a, b, d, a.u.Unit)
		and not separated(a, b, d, a.v.Unit)
		and not separated(a, b, d, b.u.Unit)
		and not separated(a, b, d, b.v.Unit)
end
return function(scene, fix)
	local buckets = {}
	local count = 0
	local parts = {}
	for _, p in scene:GetDescendants() do
		if p.ClassName == "Part" and p.Shape.Name == "Block" then
			table.insert(parts, p)
		end
	end
	-- Process solid and broad surfaces first so trim takes the adjustment.
	table.sort(parts, function(a, b)
		if a.CanCollide ~= b.CanCollide then
			return a.CanCollide
		end
		if a.Size.Magnitude ~= b.Size.Magnitude then
			return a.Size.Magnitude > b.Size.Magnitude
		end
		return a.Name < b.Name
	end)
	for _, p in parts do
		local cf = p.CFrame
		local dirs = { cf.RightVector, cf.UpVector, -cf.LookVector }
		local half = { p.Size.X / 2, p.Size.Y / 2, p.Size.Z / 2 }
		local faces = {}
		for i = 1, 3 do
			local j, k = i % 3 + 1, (i + 1) % 3 + 1
			local function conflicts()
				table.clear(faces)
				for sign = -1, 1, 2 do
					local n = dirs[i] * sign
					local c = cf.Position + n * half[i]
					local f = { n = n, c = c, u = dirs[j] * half[j], v = dirs[k] * half[k], part = p }
					local key =
						string.format("%d,%d,%d", math.round(n.X * 100), math.round(n.Y * 100), math.round(n.Z * 100))
					local planes = buckets[key] or {}
					buckets[key] = planes
					local bin = math.floor(c:Dot(n) * 10)
					for offset = -1, 1 do
						local list = planes[bin + offset]
						if list then
							for _, other in list do
								if
									(c - other.c).Magnitude
										< f.u.Magnitude + f.v.Magnitude + other.u.Magnitude + other.v.Magnitude
									and overlaps(f, other)
								then
									return other.part
								end
							end
						end
					end
					planes[bin] = planes[bin] or {}
					f.list = planes[bin]
					table.insert(faces, f)
				end
			end
			local other = conflicts()
			if other then
				count += 1
				if not fix then
					if count < 12 then
						print("Overlap", p.Name, other.Name, i)
					end
				else
					local initial = half[i]
					for _, shift in { -0.025, -0.05, -0.075, 0.025, 0.05, 0.075, 0.1 } do
						if initial + shift > 0.015 then
							half[i] = initial + shift
							if not conflicts() then
								break
							end
						end
					end
					p.Size = p.Size + axes[i] * (2 * (half[i] - initial))
				end
			end
			for _, f in faces do
				table.insert(f.list, f)
			end
		end
	end
	return count
end
