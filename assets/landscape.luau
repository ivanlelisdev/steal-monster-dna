-- Offline island migration. Preserve gameplay collision and station footprints.
local rb = require("@lune/roblox")
local v, cf = rb.Vector3.new, rb.CFrame.new
local colors = { "83BD32", "F3BA62", "B6DCF5", "543442", "503958" }
local walls = { "AD562B", "CF642A", "486790", "332539", "463359" }
local trim = { "90C533", "FFA950", "D8F4FF", "6B3433", "703279" }
return function(island)
	for i, color in colors do
		local zone = island["Zone" .. i]
		local function strip(group, market)
			for _, p in group:GetChildren() do
				local pos = p.CFrame.Position
				if p.CanCollide and p.Size.X >= 139 and pos.Y < 0 then
					p.Color = rb.Color3.fromHex(color)
				elseif
					market
					and (
						math.abs(pos.X) > 175
						or (pos.Z > 6 and pos.Z < 29 and pos.Y > 0.04)
						or (pos.Z > 49 and pos.Y > 0.04)
					)
				then
					continue
				elseif p.CanCollide then
					p.Transparency = 1
					p.CastShadow = false
				else
					p:Destroy()
				end
			end
		end
		strip(zone, false)
		if i == 1 then
			strip(island.Market, true)
		end
		-- Independent silhouette layer remains available even with zero editable memory.
		local count = 0
		local function shape(x, y, z, w, h, d, hex, kind, angle)
			local p = rb.Instance.new("Part")
			count += 1
			p.Name = "Vista" .. i .. "_" .. count
			p.Anchored = true
			p.CanCollide = false
			p.CanTouch = false
			p.CanQuery = false
			p.Color = rb.Color3.fromHex(hex)
			p.Material = if kind == "light" then rb.Enum.Material.Neon else rb.Enum.Material.SmoothPlastic
			if kind == "round" then
				p.Shape = rb.Enum.PartType.Cylinder
			end
			p.Size = v(w, h, d)
			p.CFrame = cf(x, y, z) * rb.CFrame.Angles(0, 0, angle or 0)
			p.Parent = zone
		end
		if i == 1 then
			shape(0, 0.05, 35, 400, 0.1, 11, "AE5341")
			for _, z in { 29, 41 } do
				shape(0, 0.09, z, 400, 0.18, 1, "FFD89F")
			end
		end
		for _, side in { -1, 1 } do
			for j = 0, 7 do
				local z = -(i - 1) * 120 - j * 15 - 7.5
				local h = 12 + (i * 7 + j * 3 + side) % 8
				local x = (86 + j % 3) * side
				shape(x, h / 2 - 1, z, 33, h + 2, 15, walls[i])
				shape(x, h + 0.45, z, 33.6, 0.9, 15, trim[i])
				if i == 1 then
					local hero = j == 1
					local r = if hero then 3.4 else 1
					local tx = if hero then 99 * side else x
					shape(tx, h + 5 * r, z, 3.5 * r, 12 * r, 3.5 * r, "693623")
					for k = -1, 1 do
						shape(tx + k * 5 * r, h + 12 * r, z, 2 * r, 12 * r, 2 * r, "713622", nil, -k * 0.88)
						shape(
							tx + k * 7 * r,
							h + (15 - 2 * math.abs(k)) * r,
							z,
							6 * r,
							16 * r,
							16 * r,
							if k == 0 then "D91F21" elseif j % 2 == 1 then "FA4921" else "FFA812",
							"round",
							math.pi / 2
						)
					end
				elseif i == 2 then
					for k = 1, 3 do
						shape(
							x,
							h + k * 5 - 2,
							z,
							5,
							23 - k * 3,
							19 - k * 2,
							if k == 2 then "EA863B" else "FCB953",
							"round",
							math.pi / 2
						)
					end
				elseif i == 3 then
					for k = 1, 5 do
						shape(x, h + k * 5, z, 6, 25 - 4 * k, 25 - 4 * k, "24486B", "round", math.pi / 2)
						shape(x, h + k * 5 + 2, z, 3, 26 - 4 * k, 26 - 4 * k, "E1F6FF", "round", math.pi / 2)
					end
				elseif i == 4 then
					shape(x, h + 6, z, 14, 26, 13, "291D31", nil, 0.25 * side)
					shape(x - side * 16.6, h / 2, z, 1, h, 1.6, "FF550C", "light")
				else
					shape(x, h + 4, z, 24, 15, 15, "27243F", "round", math.pi / 2)
					shape(x, h + 15, z, 1.5, 16, 16, "ABFF16", "round", math.pi / 2)
					shape(x - side * 11, h + 3, z, 3, 12, 3, "321840")
					shape(x - side * 11, h + 9, z, 4, 11, 11, "D62AE2", "round", math.pi / 2)
				end
			end
		end
		if i == 5 then
			shape(0, 15, -612, 170, 34, 20, "312542")
		end
	end
end
