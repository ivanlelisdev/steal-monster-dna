-- Shared by the live footsteps and the offline Studio card capture.
local trails = require(game.ReplicatedStorage.Shared.Config).trails
local accents = { "b5e8ff", "b4ff52", "80faff", "fffdd0", "ffed42", "fff9ae", "53ff57", "ffffff", "ff7bf8", "c583ff" }
local v = Vector3.new
local FX = { length = 14 }
local function piece(parent, color)
	local p = Instance.new("Part")
	p.Anchored = true
	p.CanQuery, p.CanCollide, p.CanTouch, p.CastShadow = false, false, false, false
	p.Material = Enum.Material.Neon
	p.Color = color
	p.Parent = parent
	return p
end
function FX.new(id, parent)
	local folder = Instance.new("Folder")
	folder.Name = "Footsteps"
	folder.Parent = parent
	local main = trails[id].color
	local accent = Color3.fromHex(accents[id])
	local lines = {}
	for i = 1, FX.length do
		local tint = id == 8 and Color3.fromHSV((i - 1) / FX.length, 0.94, 1) or main
		local row = { piece(folder, tint), piece(folder, id == 8 and tint or accent) }
		if id == 10 or id == 9 then
			row[1].Material = Enum.Material.SmoothPlastic
		end
		if i % 3 == 1 then
			row[3] = piece(folder, id == 5 and Color3.fromHex("ff5314") or accent)
			if id == 7 or id == 3 then
				row[3].Shape = Enum.PartType.Ball
			end
			if id == 6 or id == 9 or id == 1 then
				row[4] = piece(folder, accent)
			end
		end
		lines[i] = row
	end
	local function draw(points)
		local last
		for i, row in lines do
			local a, b = points[i], points[i + 1]
			if not b or (b - a).Magnitude < 0.01 then
				for _, p in row do
					p.Transparency = 1
				end
				continue
			end
			local delta = b - a
			local right = Vector3.yAxis:Cross(delta)
			right = right.Magnitude > 0.01 and right.Unit or Vector3.xAxis
			local wave = math.sin(i * 0.62)
			local offset = id == 4 and ({ -0.78, -0.13, 0.58, 0.1 })[(i - 1) % 4 + 1]
				or wave * (id == 5 and 0.43 or 0.26)
			a = last or a
			b += right * offset
			last = b
			local frame = CFrame.lookAt((a + b) / 2, b)
			local w = (id == 4 and 0.78 or 1.55) * (1 - i * 0.045)
			local length = (a - b).Magnitude + 0.22
			for k, p in row do
				p.Transparency = math.max(0, (i - 10) * 0.19)
			end
			row[1].Size = v(w, 0.105, length)
			row[1].CFrame = frame
			row[2].Size = v(w * 0.32, 0.125, length)
			row[2].CFrame = frame * CFrame.new(0.16 * w * wave, 0.025, 0)
			if row[3] then
				local spark = row[3]
				local side = i % 2 == 1 and 1 or -1
				spark.CFrame = frame * CFrame.new(side * (w * 0.5 + 0.42), 0.29, 0) * CFrame.Angles(0, 0.48, 0)
				spark.Size = v(0.23, 0.19, 0.52)
				if id == 5 then
					spark.Size = v(0.39, 0.42, 1.43)
					spark.CFrame *= CFrame.Angles(0.31, side * 0.37, 0)
				elseif id == 7 or id == 3 then
					spark.Size = v(0.42, 0.42, 0.42)
				elseif row[4] then
					spark.Size = v(0.15, 0.16, 0.91)
					row[4].Size = v(0.78, 0.19, 0.14)
					row[4].CFrame = spark.CFrame
				end
			end
		end
	end
	return { folder = folder, draw = draw }
end
return FX
