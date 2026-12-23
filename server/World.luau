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
	{ rgb(125, 215, 55), rgb(70, 162, 65), rgb(115, 83, 61) },
	{ rgb(255, 203, 105), rgb(244, 158, 76), rgb(189, 91, 56) },
	{ rgb(222, 250, 255), rgb(133, 220, 251), rgb(83, 142, 222) },
	{ rgb(85, 63, 89), rgb(245, 74, 27), rgb(55, 41, 73) },
	{ rgb(103, 128, 76), rgb(168, 246, 33), rgb(71, 63, 98) },
}

local function biome(i, center)
	local zone = Config.zones[i]
	local ground, trim, rock = table.unpack(terrain[i])
	local length = 24 - center.Z
	local origin = v(center.X, 0, 0)
	local rng = Random.new(i)
	block(map, origin + v(0, -3, -length / 2), v(56, 6, length), ground, Enum.Material.Plastic, true)
	for side = -1, 1, 2 do
		local post = origin + v(side * 18, 0, -2)
		block(map, post + v(0, 7, 0), v(3, 14, 3), ink, nil, true)
		block(map, post + v(0, 7, 1.55), v(0.7, 11, 0.25), zone.color, glow)
		for j = 1, math.ceil(length / 12) do
			local h = rng:NextInteger(6, 15)
			local cliff = origin + v(side * 26, 0, -12 * j + 6)
			block(map, cliff + v(0, h / 2, 0), v(4, h, 12), rock, Enum.Material.Plastic, true)
			block(map, cliff + v(0, h, 0), v(4.2, 1, 12), trim, Enum.Material.Plastic)
			if j % 2 == 1 then
				prop(map, cliff + v(-side * 5, 0, 0), 40 + i, rng:NextNumber(1.2, 2.4), j)
			end
		end
		for j = 1, math.floor(-center.Z / 19) do
			local pos = origin + v(side * rng:NextInteger(10, 16), 0, -16 * j)
			local h = rng:NextInteger(2, 4)
			block(map, pos + v(0, h / 2, 0), v(5, h, 4), rock, Enum.Material.Plastic, true)
			block(map, pos + v(0, h, 0), v(5.3, 0.45, 4.3), trim, i >= 4 and glow or Enum.Material.Plastic)
			block(map, pos + v(-side * 4, 0.02, -4), v(4, 0.08, 3), trim)
		end
	end
	block(map, origin + v(0, 14, -2), v(40, 5, 3), zone.color)
	local board = block(map, origin + v(0, 14, -0.45), v(38, 4.2, 0.35), ink)
	sign(
		board,
		i .. "   " .. string.upper(zone.name) .. (i == 1 and "   •   START HERE" or "   •   $" .. zone.price)
	)
	sign(block(map, origin + v(0, 14, -3.6), v(37, 4, 0.3), ink), "SAFE ZONE", Enum.NormalId.Front)
	block(map, origin + v(0, 0.05, 0), v(56, 0.12, 1), aqua, glow)
	local shrine = center + v(0, 0, -13)
	if i == 1 then
		for side = -1, 1, 2 do
			block(map, shrine + v(9 * side, 7, 0), v(3, 14, 4), rock, Enum.Material.Plastic, true)
			prop(map, shrine + v(9 * side, 14, 0), 41, 1.4, 0)
		end
		block(map, shrine + v(0, 13, 0), v(19, 3, 4), trim, Enum.Material.Plastic)
	elseif i == 2 then
		for level = 1, 7 do
			block(
				map,
				shrine + v(0, level * 2 - 1, 0),
				v(32 - level * 4, 2, 16 - level * 2),
				level == 7 and gold or ground,
				Enum.Material.Plastic,
				true
			)
		end
	elseif i == 3 then
		for j = -2, 2 do
			prop(map, shrine + v(6 * j, 0, 0), 43, 4 - math.abs(j), j)
		end
	elseif i == 4 then
		for level = 1, 6 do
			block(
				map,
				shrine + v(0, level * 3 - 1.5, 0),
				v(30 - level * 3, 3, 18 - level),
				rock,
				Enum.Material.Plastic,
				true
			)
			block(map, shrine + v(0, level * 3, 9 - level * 0.5), v(4, 4, 1.5), trim, glow)
		end
	else
		for j = -1, 1 do
			local stack = shrine + v(j * 9, 0, 0)
			block(map, stack + v(0, 8, 0), v(6, 16, 6), rock, nil, true)
			for k = 1, 3 do
				block(map, stack + v(0, 5 * k, 0), v(6.3, 1, 6.3), trim, glow)
			end
			prop(map, stack + v(0, 16, 0), 45, 1.8, 0)
		end
	end
	local endPos = origin + v(0, 0, -length + 2)
	block(map, endPos + v(0, 4, 0), v(56, 8, 4), rock, nil, true)
	-- A stepped skyline behind each guardian.
	for j = -2, 2 do
		local height = ({ 14, 26, 20, 32, 18 })[i] - math.abs(j) * 5
		local base = endPos + v(10 * j, 8, 0)
		block(map, base + v(0, height / 2, 0), v(10, height, 4), rock)
		block(map, base + v(0, height, 0), v(10, 2, 5), trim, Enum.Material.Plastic)
		if j == 0 then
			prop(map, base + v(0, height + 1, 0), 40 + i, 2.6, math.pi)
		end
	end
end

local function station(pos, menu, name, color, index)
	block(map, pos + v(0, 0.35, 0), v(12, 0.7, 9), ink, nil, true)
	block(map, pos + v(0, 0.72, 0), v(11, 0.15, 8), color, glow)
	block(map, pos + v(0, 3, 0), v(7, 5, 4), snow, nil, true)
	local screen = block(map, pos + v(0, 3, 2), v(6, 3, 0.4), ink)
	for n = -1, 1 do
		block(map, pos + v(n * 1.6, 3, 2.25), v(0.9, 1.5, 0.2), color, glow).Orientation = v(0, 0, -20)
	end
	interact(screen, name, menu)
	block(map, pos + v(0, 6, 0), v(12, 2.8, 5), color)
	sign(block(map, pos + v(0, 6, 2.6), v(11, 2.2, 0.3), ink), name)
	local icon = block(map, pos + v(0, 9, 0), v(3, 3, 3), color, Enum.Material.Plastic)
	icon.Orientation = v(0, 45, 45)
	icon:SetAttribute("Offset", index)
	icon:AddTag("PrizeCube")
end

local rows = 0
local rear
local function row()
	local z = 32 + rows * 42
	block(map, v(0, -3, z + 21), v(280, 6, 42), rgb(164, 208, 229), Enum.Material.Plastic, true)
	for x = -112, 112, 56 do
		block(map, v(x, 0.01, z + 4), v(18, 0.1, 8), snow)
	end
	for side = -1, 1, 2 do
		block(map, v(side * 139, 2, z + 21), v(2, 4, 42), ink, nil, true)
	end
	if not rear then
		rear = block(map, v(0, 2, 0), v(280, 5, 2), ink, nil, true)
	end
	rear.Position = v(0, 2, z + 41)
	rows += 1
end

function World.build(callback)
	open = callback
	local lighting = game:GetService("Lighting")
	lighting.ClockTime = 13.5
	lighting.Brightness = 2.4
	lighting.OutdoorAmbient = rgb(160, 165, 195)
	lighting.GlobalShadows = true
	block(map, v(0, -3, 16), v(280, 6, 32), rgb(164, 208, 229), Enum.Material.Plastic, true)
	for i, center in Layout.centers do
		biome(i, center)
		block(map, v(center.X, 0.01, 16), v(18, 0.1, 31), snow)
		for j = 1, 3 do
			for side = -1, 1, 2 do
				block(map, v(center.X + side * 1.6, 0.08, j * 9), v(4, 0.1, 1.3), Config.zones[i].color).Orientation =
					v(0, -side * 32, 0)
			end
		end
	end
	for i, entry in
		{
			{ "Trails", "TRAILS", aqua },
			{ "Sell", "SELL", lime },
			{ "Fusion", "FUSION", plum },
			{ "Hybrid", "HYBRIDS", gold },
			{ "Daily", "DAILY", gold },
			{ "Index", "INDEX", aqua },
			{ "Events", "EVENTS", plum },
			{ "Leaders", "RANKS", lime },
		}
	do
		station(v(-84 + 56 * ((i - 1) % 4), 0, i <= 4 and 8 or 24), entry[1], entry[2], entry[3], i)
	end
	row()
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
	local panel = block(machine, anchor + v(0, 4, -4.8), v(8, 2, 0.8), ink)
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
	local pos = v(-112 + ((index - 1) % 5) * 56, 0, 53 + 42 * r)
	local model = Instance.new("Model")
	model.Name = player.Name .. "'s Lab"
	local lab = { model = model, player = player, pos = pos, belt = pos + v(-17, 0, -7), pets = {}, tanks = {} }
	labs[player] = lab
	block(model, pos + v(0, 0.16, 0), v(51, 0.32, 34), ink, nil, true)
	block(model, pos + v(0, 0.35, 0), v(50, 0.15, 33), snow, nil, true)
	block(model, pos + v(0, 0.43, 9), v(45, 0.15, 13), rgb(120, 221, 148), Enum.Material.Plastic)
	for side = -1, 1, 2 do
		block(model, pos + v(side * 24, 1.4, 0), v(1.5, 2, 33), ink, nil, true)
		block(model, pos + v(side * 24, 2.5, 0), v(1.5, 0.25, 33), aqua, glow)
		block(model, pos + v(side * 23, 5, 15), v(3, 10, 3), snow, nil, true)
		block(model, pos + v(side * 23, 10, 15), v(3, 1, 3), aqua, glow)
	end
	block(model, pos + v(0, 2, 16), v(46, 3, 1), ink, nil, true)
	block(model, pos + v(0, 9, 16), v(46, 1, 2), aqua)
	local plate = block(model, pos + v(0, 9, 15), v(32, 4, 1), ink)
	sign(plate, player.DisplayName .. "  •  DNA LAB")
	sign(plate, player.DisplayName .. "  •  DNA LAB", Enum.NormalId.Front)
	local terminal = block(model, pos + v(0, 2, 1), v(10, 3, 1), ink, nil, true)
	lab.income = sign(terminal, "", Enum.NormalId.Front)
	interact(terminal, "Upgrade lab", "Base", player)
	model.Parent = map
	return World.spawn(player)
end

function World.spawn(player)
	return labs[player].pos + v(0, 4, -10)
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
			local pos = lab.pos + v(19 - (i - 1) * 6, 0.5, -7)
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
		local home = lab.pos + v(-15 + 10 * ((count - 1) % 4), 0.55, 6 + 6 * math.floor((count - 1) / 4))
		local model = prop(lab.model, home, pet.id, (0.58 + 0.095 * pet.stage) * (pet.size or 1), 0, pet.mutation)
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
