local Shared = game.ReplicatedStorage.Shared
local Config = require(Shared.Config)
local Layout = require(Shared.Layout)
local Models = require(Shared.Models)
local World = {}
local labs = {}
local open
local v, cf, rgb = Vector3.new, CFrame.new, Color3.fromRGB
local ink, snow, aqua, lime, plum, gold =
	rgb(26, 40, 78), rgb(241, 251, 255), rgb(31, 225, 255), rgb(138, 249, 58), rgb(165, 94, 255), rgb(255, 198, 37)
local glow = Enum.Material.Neon
local map = Instance.new("Folder")
map.Name = "Helix Island"

local function block(parent, pos, size, color, material, solid)
	local p = Instance.new("Part")
	p.Anchored = true
	p.Size = size
	p.Position = pos
	p.Color = color
	p.Material = material or Enum.Material.SmoothPlastic
	p.TopSurface = material == Enum.Material.Plastic and Enum.SurfaceType.Studs or Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	p.CanCollide = solid == true
	p.CanTouch = false
	p.CastShadow = material ~= glow
	p.Parent = parent
	return p
end

local function sign(p, title, side)
	local gui = Instance.new("SurfaceGui")
	gui.Face = side or Enum.NormalId.Back
	gui.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud
	gui.PixelsPerStud = 32
	gui.LightInfluence = 0
	gui.Parent = p
	local text = Instance.new("TextLabel")
	text.BackgroundTransparency = 1
	text.Size = UDim2.fromScale(0.92, 0.8)
	text.Position = UDim2.fromScale(0.04, 0.1)
	text.TextScaled = true
	text.TextColor3 = snow
	text.TextStrokeTransparency = 0
	text.TextStrokeColor3 = ink
	text.Font = Enum.Font.FredokaOne
	text.Text = title
	text.Parent = gui
	return text
end

local function interact(p, label, menu, owner)
	local prompt = Instance.new("ProximityPrompt")
	prompt.ActionText = label
	prompt.ObjectText = owner and owner.DisplayName .. "'s Lab" or "Helix Plaza"
	prompt.RequiresLineOfSight = false
	prompt.MaxActivationDistance = 8
	prompt.Parent = p
	prompt.Triggered:Connect(function(player)
		local root = player.Character and player.Character:FindFirstChild("HumanoidRootPart")
		if (not owner or owner == player) and root and (root.Position - p.Position).Magnitude <= 11 then
			open(player, menu)
		end
	end)
end

local function prop(parent, pos, id, scale, yaw, mutation)
	local model = Models.make(id, mutation or 1)
	model:ScaleTo(scale)
	model:PivotTo(cf(pos) * CFrame.Angles(0, yaw, 0))
	model.Parent = parent
	return model
end

local terrain = {
	{ rgb(99, 214, 53), rgb(64, 192, 50), rgb(198, 130, 70) },
	{ rgb(255, 203, 105), rgb(244, 158, 76), rgb(189, 91, 56) },
	{ rgb(222, 250, 255), rgb(133, 220, 251), rgb(83, 142, 222) },
	{ rgb(85, 63, 89), rgb(245, 74, 27), rgb(55, 41, 73) },
	{ rgb(103, 128, 76), rgb(168, 246, 33), rgb(71, 63, 98) },
}

local grass = rgb(145, 220, 48)
local clay = rgb(199, 133, 74)
local wood = rgb(155, 79, 41)
local darkWood = rgb(85, 51, 47)
local function landscape()
	Layout.build(map, terrain, function(i, side, j, p, rng)
		local _, trim, rock = table.unpack(terrain[i])
		if i == 2 and j == 3 then
			for k = 1, 5 do
				block(
					map,
					p + v(-side * 4, k * 2 - 1, 0),
					v(24 - k * 4, 2, 24 - k * 4),
					trim,
					Enum.Material.Plastic,
					true
				)
			end
		elseif i == 4 and j % 2 == 0 then
			block(map, p + v(side * 7, 12, 0), v(1, 24, 3), trim, glow)
			block(map, p + v(2 * side, 0.1, 0), v(13, 0.25, 6), trim, glow)
			prop(map, p + v(-side * 7, 0, 2), 44, 1.35, side)
		else
			prop(map, p, 40 + i, rng:NextNumber(1.35, 2.65), rng:NextNumber(-1, 1))
			for k = 1, 3 do
				local size = rng:NextNumber(1, 3)
				block(
					map,
					p + v(-side * (4 + k * 2), size / 2, k * 1.6),
					v(size, size, size * 1.25),
					k == 1 and rock or trim,
					Enum.Material.Plastic
				)
			end
		end
	end)
	for i in Layout.centers do
		local zone = Config.zones[i]
		local z = -(i - 1) * Layout.span
		if i > 1 then
			block(map, v(0, 0.06, z), v(Layout.width - 8, 0.08, 1), zone.color)
		end
		for side = -1, 1, 2 do
			local p = v(side * 44, 0, z - 6)
			for dx = -1, 1, 2 do
				block(map, p + v(7 * dx, 3, 0), v(1, 6, 1), darkWood)
			end
			block(map, p + v(0, 6, 0), v(20, 5.5, 1), zone.color)
			local face = block(map, p + v(0, 6, 0.55), v(19, 4.6, 0.3), ink)
			sign(face, string.upper(zone.name) .. (i == 1 and "" or "  •  $" .. zone.price))
			sign(
				block(map, p + v(0, 6, -0.55), v(19, 4.6, 0.3), ink),
				i == 1 and "SAFE ZONE" or "LAB   •   " .. math.abs(z) .. " studs",
				Enum.NormalId.Front
			)
		end
	end
	block(map, v(0, 0.085, 0), v(Layout.width, 0.12, 0.65), rgb(255, 71, 95), glow)
	local paint = block(map, v(0, 0.08, 6), v(6, 0.1, 34), grass)
	paint.Orientation = v(0, 90, 0)
	sign(paint, "SAFE ZONE", Enum.NormalId.Top)
end

local function station(pos, menu, name, color, index)
	block(map, pos + v(0, 0.1, 1), v(16, 0.2, 13), snow, Enum.Material.Plastic)
	local shop = menu == "Sell" or menu == "Trails"
	if shop then
		for side = -1, 1, 2 do
			block(map, pos + v(5 * side, 3, 0), v(1, 6, 1), wood, nil, true)
		end
		for j = -3, 3 do
			local c = j % 2 == 0 and snow or color
			block(map, pos + v(j * 1.9, 6, 1), v(1.91, 0.6, 8), c, Enum.Material.Plastic).Orientation = v(18, 0, 0)
			block(map, pos + v(j * 1.9, 4.65, 4.8), v(1.9, 0.8, 0.5), c)
		end
		block(map, pos + v(0, 1.25, 3), v(12, 2.5, 2), wood, nil, true)
		block(map, pos + v(0, 2.6, 3), v(13, 0.45, 2.4), color)
	else
		block(map, pos + v(0, 3.4, 0), v(10, 6.5, 5), ink, nil, true)
		for side = -1, 1, 2 do
			block(map, pos + v(5 * side, 3, 0), v(2, 6, 6), color, Enum.Material.Plastic)
			block(map, pos + v(5 * side, 3, 3), v(0.55, 4, 0.2), snow, glow)
		end
		local icon = block(map, pos + v(0, 3.6, 3), v(2.5, 2.5, 2.5), color, Enum.Material.Plastic)
		icon:SetAttribute("Offset", index)
		icon:AddTag("PrizeCube")
	end
	local board = block(map, pos + v(0, 8, 0), v(13, 2.8, 1), ink)
	sign(board, name).TextColor3 = color
	sign(board, name, Enum.NormalId.Front).TextColor3 = color
	local pad = block(map, pos + v(0, 0.22, 6), v(9, 0.2, 4), color, glow)
	interact(pad, name, menu)
end
local function lawn(parent, center, nx, nz, size, color)
	block(parent, center - v(0, 2, 0), v(nx * size, 4, nz * size), color, Enum.Material.Plastic, true)
	for x = 1, nx do
		for z = 1 + x % 2, nz, 2 do
			block(
				parent,
				center + v((x - (nx + 1) / 2) * size, 0.01, (z - (nz + 1) / 2) * size),
				v(size, 0.05, size),
				color:Lerp(snow, 0.085),
				Enum.Material.Plastic
			)
		end
	end
end
local function lamp(parent, p)
	block(parent, p + v(0, 4, 0), v(0.65, 8, 0.65), ink)
	block(parent, p + v(0, 8, 0), v(1.9, 0.5, 1.9), ink)
	block(parent, p + v(0, 9.4, 0), v(1.5, 2.4, 1.5), rgb(255, 221, 124), glow)
	block(parent, p + v(0, 10.8, 0), v(2.1, 0.5, 2.1), ink)
	block(parent, p + v(0, 11.4, 0), v(1.2, 0.8, 1.2), ink)
end
local function fence(parent, origin, axis, count)
	local alongX = axis.X ~= 0
	for k = 0, count do
		local p = origin + axis * k * 8
		block(parent, p + v(0, 1.55, 0), v(0.9, 3.1, 0.9), darkWood)
		if k == count then
			break
		end
		for _, height in { 0.55, 2.55 } do
			block(parent, p + axis * 4 + v(0, height, 0), alongX and v(8, 0.5, 0.45) or v(0.45, 0.5, 8), wood)
		end
		local brace =
			block(parent, p + axis * 4 + v(0, 1.55, 0), alongX and v(8.2, 0.5, 0.42) or v(0.42, 0.5, 8.2), wood)
		brace.Orientation = alongX and v(0, 0, 14) or v(-14, 0, 0)
	end
end
local plots = {}
local rows = 0
local rear
local function row()
	local z = 60 + rows * 80
	for _, x in { 0, -56, 56, -112, 112 } do
		local pos = v(x, 0, z + 28)
		table.insert(plots, pos)
		local yard = Instance.new("Model")
		yard.Name = "Paddock " .. #plots
		lawn(yard, pos + v(0, 0.12, 0), 6, 6, 8, rgb(159, 231, 50))
		fence(yard, pos + v(-24, 0, 24), v(1, 0, 0), 6)
		for side = -1, 1, 2 do
			fence(yard, pos + v(side * 24, 0, -24), v(0, 0, 1), 6)
			fence(yard, pos + v(side * 8, 0, -24), v(side, 0, 0), 2)
			local planter = pos + v(side * 21, 0, 20)
			prop(yard, planter, 41, 1.35, x)
			for k = 1, 3 do
				block(yard, planter + v(-side * k, 0.6, -3), v(1.5, 1.2, 2), rgb(56, 169, 58), Enum.Material.Plastic)
				block(yard, planter + v(-side * k, 1.5, -3), v(0.8, 0.65, 0.8), k == 2 and gold or snow)
			end
		end
		yard.Parent = map
	end
	lawn(map, v(0, 0, z + 40), 30, 8, 10, grass)
	for side = -1, 1, 2 do
		block(map, v(side * 148, 11, z + 40), v(4, 22, 80), clay, Enum.Material.Plastic, true)
		block(map, v(side * 148, 22, z + 40), v(4, 1, 80), grass, Enum.Material.Plastic)
	end
	if rear then
		rear:Destroy()
	end
	rear = Instance.new("Model")
	rear.Name = "Orchard"
	for j = -7, 7 do
		local x = j * 20
		block(rear, v(x, 10, z + 78), v(20, 20, 4), clay, Enum.Material.Plastic, true)
		block(rear, v(x, 20, z + 78), v(20, 1, 4), grass, Enum.Material.Plastic)
		if j % 2 == 0 then
			prop(rear, v(x, 0, z + 72), 41, 3.2, j)
		end
	end
	rear.Parent = map
	rows += 1
end
function World.build(callback)
	open = callback
	local lighting = game:GetService("Lighting")
	lighting.ClockTime = 14
	lighting.Brightness = 2
	lighting.OutdoorAmbient = rgb(140, 153, 185)
	lighting.GlobalShadows = true
	lawn(map, v(0, 0, 30), 30, 6, 10, grass)
	landscape()
	for side = -1, 1, 2 do
		block(map, v(side * 110, 12, 0), v(80, 24, 4), clay, Enum.Material.Plastic, true)
		block(map, v(side * 110, 24, 0), v(80, 1, 4), grass, Enum.Material.Plastic)
		block(map, v(side * 148, 11, 30), v(4, 22, 60), clay, Enum.Material.Plastic, true)
		block(map, v(side * 148, 22, 30), v(4, 1, 60), grass, Enum.Material.Plastic)
		for j = 1, 3 do
			prop(map, v(side * 139, 0, j * 16), 41, 2.3, j)
		end
		for j = 0, 2 do
			lamp(map, v(side * (39 + j * 37), 0, 32))
		end
	end
	for i, entry in
		{
			{ "Sell", "SELL", rgb(255, 103, 63) },
			{ "Fusion", "FUSION", aqua },
			{ "Hybrid", "HYBRIDS", plum },
			{ "Index", "INDEX", lime },
			{ "Trails", "TRAILS", gold },
			{ "Daily", "DAILY", lime },
			{ "Events", "EVENTS", plum },
			{ "Leaders", "RANKS", aqua },
		}
	do
		local side = i <= 4 and -1 or 1
		station(v(side * (48 + 22 * ((i - 1) % 4)), 0, 12), entry[1], entry[2], entry[3], i)
	end
	row()
	map.Parent = workspace
end

local function treadmill(lab, tier)
	if lab.machine then
		lab.machine:Destroy()
	end
	local machine = Instance.new("Model")
	machine.Name = "Sprint " .. tier
	lab.machine = machine
	local anchor = lab.belt
	machine:SetAttribute("Start", anchor + v(0, 1.1, -5.1))
	local color = ({ aqua, lime, gold, plum, rgb(255, 94, 62), rgb(255, 95, 197), rgb(77, 90, 255), snow })[tier]
	block(machine, anchor + v(0, 0.55, 0), v(8, 1, 11), ink, nil, true)
	for n = 0, 5 do
		local dash = block(machine, anchor + v(0, 1.1, 1.7 * n - 4.25), v(6, 0.1, 0.42), color)
		dash:SetAttribute("Step", n)
		dash:AddTag("BeltMark")
	end
	for side = -1, 1, 2 do
		block(machine, anchor + v(side * 3.6, 1, 0), v(0.8, 1, 11), color)
		block(machine, anchor + v(side * 3.6, 2, -4), v(0.8, 4, 1), ink)
		block(machine, anchor + v(side * 3.6, 4, -1), v(0.8, 0.6, 7), color)
		for n = 1, tier do
			block(machine, anchor + v(side * 4.1, 1, n - 4.5), v(0.35, 1.6, 0.6), color, glow)
		end
	end
	local panel = block(machine, anchor + v(0, 5.2, -4.8), v(8, 2, 0.8), ink)
	sign(panel, "RUN  " .. tier .. "   +" .. Config.treadmill[tier].gain)
	interact(panel, "Upgrade", "Train", lab.player)
	machine.Parent = lab.model
	lab.tier = tier
end

function World.base(player, index)
	local r = math.floor((index - 1) / 5)
	while r >= rows do
		row()
	end
	local pos = plots[index]
	local model = Instance.new("Model")
	model.Name = player.Name .. "'s Lab"
	local lab = { model = model, player = player, pos = pos, belt = pos + v(-16, 0, -17), pets = {}, tanks = {} }
	labs[player] = lab
	for side = -1, 1, 2 do
		lamp(model, pos + v(side * 8, 0, -24))
		block(model, pos + v(side * 16, 0.19, -18), v(15, 0.15, 14), snow, Enum.Material.Plastic)
	end
	for j = 1, 5 do
		block(model, pos + v(math.sin(j * 2), 0.2, -12 - j * 3.5), v(6, 0.1, 3), snow, Enum.Material.Plastic).Orientation =
			v(0, (-1) ^ j * 10, 0)
	end
	local plate = block(model, pos + v(0, 12.8, -24), v(18, 2.8, 0.8), ink)
	sign(plate, player.DisplayName .. " • DNA LAB", Enum.NormalId.Front)
	sign(plate, "MONSTER RUN")
	local terminal = block(model, pos + v(15, 4.8, -24.5), v(11, 3, 0.7), ink)
	lab.income = sign(terminal, "", Enum.NormalId.Front)
	lab.income.TextColor3 = lime
	sign(terminal, "UPGRADE LAB").TextColor3 = gold
	interact(terminal, "Upgrade lab", "Base", player)
	-- A back wall with a double helix and two specimen tanks frames the pasture.
	local hub = pos + v(0, 0, 21)
	block(model, hub + v(0, 4, 0), v(16, 8, 3), ink)
	for side = -1, 1, 2 do
		local p = hub + v(side * 7, 0, 0)
		block(model, p + v(0, 5, 0), v(3, 10, 5), snow, Enum.Material.Plastic)
		block(model, p + v(0, 5, -2.55), v(1, 7, 0.3), aqua, glow)
		prop(model, hub + v(side * 12, 0, 0), 46, 2.1, 0)
	end
	for j = 1, 9 do
		local offset = math.cos(j * 0.78) * 3.7
		local p = hub + v(0, j * 0.78, -1.8)
		block(model, p, v(math.abs(offset) * 2 + 0.2, 0.22, 0.35), snow)
		for side = -1, 1, 2 do
			block(model, p + v(side * offset, 0, -0.3), v(0.8, 0.8, 0.8), side == 1 and aqua or lime, glow)
		end
	end
	model.Parent = map
	return World.spawn(player)
end

function World.spawn(player)
	return labs[player].pos + v(0, 4, -14)
end

function World.belt(player)
	return labs[player].belt + v(0, 4.2, 0)
end

function World.training(player)
	local root = player.Character and player.Character:FindFirstChild("HumanoidRootPart")
	if not root or not labs[player] then
		return false
	end
	local delta = root.Position - labs[player].belt
	return math.abs(delta.X) < 4 and math.abs(delta.Z) < 5.5 and delta.Y > 1 and delta.Y < 6
end

function World.update(player, data)
	local lab = labs[player]
	if not lab then
		return
	end
	if lab.tier ~= data.tier then
		treadmill(lab, data.tier)
	end
	for i = 1, data.chambers do
		if not lab.tanks[i] then
			local pos = lab.pos + v(20 - (i - 1) * 5.5, 0.5, -16)
			local vial = prop(lab.model, pos, 46, 1.15, 0)
			vial.Base.PrimaryPart.Transparency = 0.48
			local sample = block(lab.model, pos + v(0, 1, 0), v(1, 1, 1), lime, glow)
			sample:SetAttribute("Origin", pos + v(0, 2.5, 0))
			sample:AddTag("Sample")
			local panel = block(lab.model, pos + v(0, 6, 0), v(5.8, 1.6, 1), ink)
			local label = sign(panel, "CLONE")
			local pad = block(lab.model, pos + v(0, 0.3, 0), v(5, 0.5, 5), aqua, glow)
			interact(pad, "Clone DNA", "Clone", player)
			lab.tanks[i] = { label = label, pad = pad, sample = sample }
		end
		local tank, job = lab.tanks[i], data.jobs[i]
		tank.pad.Color = job and lime or aqua
		tank.sample.Transparency = job and 0 or 1
		if job then
			tank.sample.Color = Config.zones[job.zone].color
			tank.sample.Size = Vector3.one * (1.1 - 0.8 * math.clamp((job.finish - os.time()) / Config.duration, 0, 1))
		end
		tank.label.Text = job and math.max(0, job.finish - os.time()) .. "s" or "CLONE"
	end
	local count = 0
	for _, pet in data.pets do
		if not pet.equipped then
			continue
		end
		count += 1

		local old = lab.pets[count]
		if
			old
			and old.uid == pet.uid
			and old.stage == pet.stage
			and old.mutation == pet.mutation
			and old.id == pet.id
		then
			continue
		end
		if old then
			old.model:Destroy()
		end
		local home = lab.pos + v(-16.5 + 11 * ((count - 1) % 4), 0.18, -4 + 13 * math.floor((count - 1) / 4))
		local model = prop(lab.model, home, pet.id, (1.1 + 0.18 * pet.stage) * (pet.size or 1), 0, pet.mutation)
		local title = Instance.new("BillboardGui")
		title.Size = UDim2.fromScale(7, 1.8)
		title.StudsOffsetWorldSpace = v(0, model:GetExtentsSize().Y + 1, 0)
		title.MaxDistance = 65
		title.Parent = model.PrimaryPart
		local text = Instance.new("TextLabel")
		text.Size = UDim2.fromScale(1, 1)
		text.BackgroundTransparency = 1
		text.Font = Enum.Font.FredokaOne
		text.TextScaled = true
		text.TextColor3 = lime
		text.TextStrokeTransparency = 0
		text.Text = Config.creatures[pet.id].name .. "\n$" .. Config.income(pet) .. "/s"
		text.Parent = title
		model:SetAttribute("Home", home)
		model:SetAttribute("Phase", count * 2.4)
		model:AddTag("LabPet")
		lab.pets[count] = { model = model, uid = pet.uid, id = pet.id, stage = pet.stage, mutation = pet.mutation }
	end
	for i = #lab.pets, count + 1, -1 do
		lab.pets[i].model:Destroy()
		lab.pets[i] = nil
	end
	lab.income.Text = "$" .. data.rate .. "/s   •   " .. count .. "/" .. data.slots
end

function World.remove(player)
	if labs[player] then
		labs[player].model:Destroy()
		labs[player] = nil
	end
end

return World
