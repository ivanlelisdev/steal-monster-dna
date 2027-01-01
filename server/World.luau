local Shared = game.ReplicatedStorage.Shared
local Config = require(Shared.Config)
local Layout = require(Shared.Layout)
local Base = require(Shared.BaseLayout)
local Models = require(Shared.Models)
local beltContact = require(Shared.BeltContact)
local World = {}
local labs = {}
local open
local v, cf, rgb = Vector3.new, CFrame.new, Color3.fromRGB
local ink, snow, aqua, lime, plum, gold =
	rgb(26, 40, 78), rgb(241, 251, 255), rgb(31, 225, 255), rgb(138, 249, 58), rgb(165, 94, 255), rgb(255, 198, 37)
local glow = Enum.Material.Neon
local map = workspace:WaitForChild("Island")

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
	prompt.ObjectText = owner and owner.DisplayName .. "'s Lab" or "Mutopia"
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

local function landscape()
	for _, side in { -1, 1 } do
		local board = block(map, v(side * 23, 4, 24), v(14, 4, 0.7), ink)
		for _, face in { Enum.NormalId.Front, Enum.NormalId.Back } do
			sign(board, "Mutopia", face).TextColor3 = gold
		end
		for _, dx in { -6, 6 } do
			block(map, v(side * 23 + dx, 1.2, 24), v(0.7, 2.4, 0.7), ink)
		end
	end
	for i, center in Layout.centers do
		local zone = Config.zones[i]
		local z = -(i - 1) * Layout.span
		for side = -1, 1, 2 do
			local p = v(side * 35, 0, z - 3)
			for dx = -1, 1, 2 do
				block(map, p + v(6 * dx, 3, 0), v(1, 6, 1), ink)
				block(map, p + v(6 * dx, 8, 0), v(1.5, 1.5, 1.5), zone.color).Orientation = v(0, 0, 45)
			end
			block(map, p + v(0, 5.5, 0), v(16, 4.5, 1.12), zone.color)
			local face = block(map, p + v(0, 5.5, 0.55), v(15, 3.8, 0.3), ink)
			sign(face, string.upper(zone.name))
			sign(
				block(map, p + v(0, 5.5, -0.55), v(15, 3.8, 0.3), ink),
				i == 1 and "SAFE ZONE" or "LAB   •   " .. math.abs(z) .. " studs",
				Enum.NormalId.Front
			)
		end
	end
	block(map, v(0, 0.085, 0), v(Layout.width, 0.12, 0.65), rgb(255, 71, 95), glow)
	local paint = block(map, v(0, 0.08, 6), v(6, 0.1, 34), rgb(128, 217, 67))
	paint.Orientation = v(0, 90, 0)
	sign(paint, "SAFE ZONE", Enum.NormalId.Top)
end

local titleHeight = { Sell = 20.7, Fusion = 22.6, Hybrid = 20.8, Trails = 21.5, Leaders = 17.4 }
local function station(pos, menu, name, color)
	local wall = block(map, pos + v(0, 4, 0), v(14, 8, 8), ink, nil, true)
	if titleHeight[menu] then
		wall.Size = if menu == "Leaders" then v(19, 8, 3) else v(18, 8, 9)
		map[menu]:SetAttribute("StationOrigin", pos)
	end
	wall.Transparency = 1
	local pad = block(map, pos + v(0, 1, 9), v(1, 1, 1), color)
	pad.Transparency = 1
	interact(pad, name, menu)
	local board = Instance.new("BillboardGui")
	board.Size = UDim2.fromScale(16, 3.5)
	board.StudsOffsetWorldSpace = v(0, (titleHeight[menu] or 24) - 4, 0)
	board.MaxDistance = 115
	board.Parent = wall
	local title = Instance.new("TextLabel")
	title.Size = UDim2.fromScale(1, 1)
	title.BackgroundTransparency = 1
	title.TextScaled = true
	title.TextColor3 = color
	title.Text = name
	title.Font = Enum.Font.FredokaOne
	title.Parent = board
	local outline = Instance.new("UIStroke")
	outline.Color = ink
	outline.Thickness = 2.5
	outline.Parent = title
end
local function leaderboard()
	local panel = block(map, v(70, 9.45, 13.26), v(17.5, 8.1, 0.05), ink)
	panel.Name = "LiveRankings"
	panel.Transparency = 1
	panel.CanQuery = false
	local face = Instance.new("SurfaceGui")
	face.Name = "ServerRanks"
	face.Face = Enum.NormalId.Back
	face.CanvasSize = Vector2.new(920, 470)
	face.LightInfluence = 0
	face.Parent = panel
	local function cell(i, x, width, color)
		local text = Instance.new("TextLabel")
		text.BackgroundTransparency = 1
		text.Position = UDim2.fromOffset(x, 12 + (i - 1) * 89)
		text.Size = UDim2.fromOffset(width, 80)
		text.Font = Enum.Font.FredokaOne
		text.TextColor3 = color
		text.TextScaled = true
		text.TextXAlignment = Enum.TextXAlignment.Left
		text.Text = ""
		text.Parent = face
		return text
	end
	local rows = {}
	for i = 1, 5 do
		cell(i, 32, 108, if i <= 3 then gold else snow).Text = "#" .. i
		rows[i] = { cell(i, 169, 430, snow), cell(i, 626, 260, rgb(88, 255, 159)) }
		rows[i][2].TextXAlignment = Enum.TextXAlignment.Right
	end
	task.spawn(function()
		while panel.Parent do
			local ranks = {}
			for _, player in game.Players:GetPlayers() do
				local stats = player:FindFirstChild("leaderstats")
				local money = stats and stats:FindFirstChild("Money")
				if money then
					table.insert(ranks, { player.Name, money.Value })
				end
			end
			table.sort(ranks, function(a, b)
				return a[2] > b[2]
			end)
			for i, row in rows do
				local entry = ranks[i]
				row[1].Text = entry and entry[1] or "—"
				row[2].Text = entry and "$" .. Config.num(entry[2]) or ""
			end
			task.wait(2)
		end
	end)
end

local rows, rowDepth = 1, 100
local fences = {}
local function addPens(r)
	for _, x in { 0, -76, 76, -152, 152 } do
		local anchor = block(map, v(x, 0, 100 + rowDepth * r), v(1, 1, 1), ink)
		anchor.Name, anchor.Transparency, anchor.CanQuery = "Habitat", 1, false
		anchor:SetAttribute("Slots", 3)
		table.insert(fences, anchor)
		anchor:AddTag("HabitatFence")
	end
end
local function row()
	local extra = map.Paddocks:Clone()
	extra.Name = "Paddocks" .. (rows + 1)
	extra:PivotTo(extra:GetPivot() + v(0, 0, rowDepth * rows))
	map.Orchard:PivotTo(map.Orchard:GetPivot() + v(0, 0, rowDepth))
	extra.Parent = map
	addPens(rows)
	rows += 1
end
function World.build(callback)
	open = callback
	addPens(0)
	landscape()
	leaderboard()
	for i, entry in
		{
			{ "Sell", "SELL", gold },
			{ "Fusion", "FUSION", aqua },
			{ "Hybrid", "HYBRIDS", plum },
			{ "Index", "INDEX", lime },
			{ "Trails", "TRAILS", gold },
			{ "Leaders", "LEADERBOARD", gold },
			{ "Events", "EVENTS", plum },
		}
	do
		local side = i <= 4 and -1 or 1
		station(v(side * (48 + 22 * ((i - 1) % 4)), 0, 12), entry[1], entry[2], entry[3])
	end
end

local buildTreadmill = require(script.Parent.Treadmill)
local function treadmill(lab, tier)
	if lab.machine then
		lab.machine:Destroy()
	end
	local machine
	machine = buildTreadmill(lab.belt, tier, function(player)
		if player ~= lab.player or machine ~= lab.machine then return end
		local root = player.Character and player.Character:FindFirstChild("HumanoidRootPart")
		if root and (root.Position - machine.Upgrade.Position).Magnitude <= 16 then
			open(player, "treadmill", tier)
		end
	end)
	lab.player:SetAttribute("LabUpgrade", machine.Upgrade.Position)
	lab.machine = machine
	machine.Parent = lab.model
	lab.tier = tier
end

local function upgradeBoard(lab, command, offset, yaw)
	local panel = block(lab.model, lab.pos + offset, v(10, 5, 0.6), ink)
	panel.Name = command .. "Board"
	panel.CFrame *= CFrame.Angles(0, math.rad(yaw), 0)
	local title = sign(panel, "")
	title.Size, title.Position = UDim2.fromScale(.94, .29), UDim2.fromScale(.03, .04)
	title.TextColor3 = gold
	local capacity = title:Clone()
	capacity.Position, capacity.TextColor3 = UDim2.fromScale(.03, .33), snow
	capacity.Parent = title.Parent
	local button = block(lab.model, panel.Position, v(9.3, 1.55, .25), lime)
	button.Name = command .. "Upgrade"
	button.CFrame = panel.CFrame * cf(0, -1.47, .4)
	local label = sign(button, "")
	local click = Instance.new("ClickDetector", button)
	local level
	click.MouseClick:Connect(function(player)
		if player ~= lab.player or labs[player] ~= lab or click.MaxActivationDistance == 0 then return end
		local root = player.Character and player.Character:FindFirstChild("HumanoidRootPart")
		if root and (root.Position - button.Position).Magnitude <= 18 then
			open(player, command, level)
		end
	end)
	return panel, function(current, heading, change, cost)
		level = current
		title.Text, capacity.Text = heading, change
		label.Text = cost and "Upgrade  $" .. Config.num(cost) or "MAX"
		button.Color = cost and rgb(61, 194, 44) or gold
		click.MaxActivationDistance = cost and 18 or 0
	end
end

function World.base(player, index)
	local r = math.floor((index - 1) / 5)
	while r >= rows do
		row()
	end
	local pos = fences[index].Position
	local model = Instance.new("Model")
	model.Name = player.Name .. "'s Lab"
	local lab = { model = model, player = player, pos = pos, belt = pos + v(-21, 0, -17), pets = {}, tanks = {} }
	labs[player] = lab
	lab.fence = fences[index]
	lab.fence:SetAttribute("OwnerId", player.UserId)
	local plate = block(model, pos + v(0, 12.8, -24), v(18, 2.8, 0.8), ink)
	sign(plate, player.DisplayName .. " • DNA LAB", Enum.NormalId.Front)
	sign(plate, player.DisplayName .. " • DNA LAB")
	local terminal
	terminal, lab.pen = upgradeBoard(lab, "slot", if Base.enabled then v(-14, 10, -24.5) else v(14, 10, -24.5), 0)
	local _, tubes = upgradeBoard(lab, "chamber", if Base.enabled then v(31, 7, -9) else v(31, 6.8, -10), -60)
	lab.tubes = tubes
	lab.income = sign(terminal, "", Enum.NormalId.Front)
	lab.income.TextColor3 = lime
	model.Parent = map
	return World.spawn(player)
end

function World.spawn(player)
	return labs[player].pos + v(0, 4, -14)
end

function World.belt(player)
	return labs[player].belt + v(0, 4.2, 0)
end

function World.training(player, footprintOnly)
	local root = player.Character and player.Character:FindFirstChild("HumanoidRootPart")
	if not root or not labs[player] then
		return false
	end
	return beltContact(root.Position, World.belt(player), footprintOnly)
end

function World.update(player, data)
	local lab = labs[player]
	if not lab then
		return
	end
	if Base.enabled and (lab.slots ~= data.slots or lab.chambers ~= data.chambers) then
		lab.plan = Base.layout(data.slots, data.chambers)
		lab.fence:SetAttribute("Chambers", data.chambers)
		if lab.bounds then lab.bounds:Destroy() end
		lab.bounds = Instance.new("Folder")
		lab.bounds.Name = "Boundaries"
		local function collider(x, y, z, width, height, depth)
			local part = block(lab.bounds, lab.pos + v(x,y,z), v(width,height,depth), ink, nil, true)
			part.Transparency = 1
		end
		local p = lab.plan
		for _,side in {-1,1} do
			collider(side*32,1.5,(p.rear-24)/2,1,3,p.rear+24)
			collider(side*(32+p.gate)/2,1.5,-24,32-p.gate,3,1)
			collider(side*p.gate,3,-24,3,6,3)
		end
		collider(0,1.5,p.rear,64,3,1)
		collider(20,.8,-16,5+7*data.chambers,1.6,8)
		for j=1,3 do collider(20,j*.22,-22+j*.6,4,j*.44,.64) end
		for _,x in p.tubes do collider(x,5,-16,5.4,8,5.4) end
		lab.bounds.Parent = lab.model
		for _,tank in lab.tanks do tank.folder:Destroy() end
		table.clear(lab.tanks)
	end
	if lab.slots ~= data.slots then
		lab.slots = data.slots
		lab.pen(data.slots, Config.penInfo(data.slots))
		lab.fence:SetAttribute("Slots", data.slots)
	end
	if lab.chambers ~= data.chambers then
		local n = data.chambers
		lab.chambers = n
		local cost = Config.chambers[n + 1]
		lab.tubes(n, "CLONING LVL " .. n, "Tubes  " .. n .. (cost and " > " .. (n + 1) or ""), cost)
	end
	if lab.tier ~= data.tier then
		treadmill(lab, data.tier)
	end
	for i = 1, data.chambers do
		if not lab.tanks[i] then
			if Base.enabled then
				local folder = Instance.new("Folder")
				folder.Name = "Chamber"..i
				local pos = lab.pos + v(lab.plan.tubes[i], 0, -16)
				local panel = block(folder, pos + v(0,11.7,0), v(5.8,1.6,1), ink)
				local pad = block(folder, pos + v(0,1,-5.5), v(4,.25,2), aqua)
				pad.Transparency = 1
				interact(pad,"Clone DNA","Clone",player)
				folder.Parent = lab.model
				lab.tanks[i] = {folder=folder, label=sign(panel,"CLONE"), pad=pad}
			else
				local pos = lab.pos + v(25 - (i - 1) * 7, 0.5, -16)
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
		end
		local tank, job = lab.tanks[i], data.jobs[i]
		local remaining = job and math.max(0, job.finish - workspace:GetServerTimeNow()) or 0
		tank.pad.Color = job and lime or aqua
		if Base.enabled then
			lab.fence:SetAttribute("Job"..i, job and job.finish or nil)
		else
			tank.sample.Transparency = job and 0 or 1
		end
		if job and tank.sample then
			tank.sample.Color = Config.zones[job.zone].color
			tank.sample.Size = Vector3.one * (1.1 - 0.8 * math.clamp(remaining / Config.duration, 0, 1))
		end
		tank.label.Text = job and math.ceil(remaining) .. "s" or "CLONE"
	end
	local count = 0
	for _, pet in data.pets do
		if not pet.equipped then
			continue
		end
		count += 1

		local slot = lab.plan and lab.plan.homes[count]
		local home = if slot then lab.pos + v(slot.x,.18,slot.z) else lab.pos + v(-22.5 + 15 * ((count - 1) % 4), 0.18, 18 * math.floor((count - 1) / 4))
		local old = lab.pets[count]
		if
			old
			and old.uid == pet.uid
			and old.stage == pet.stage
			and old.mutation == pet.mutation
			and old.id == pet.id
		then
			if slot then old.model:SetAttribute("Home",home) end
			continue
		end
		if old then
			old.model:Destroy()
		end
		local model = prop(lab.model, home, pet.id, (1.1 + 0.18 * pet.stage) * (pet.size or 1) * (Config.mutations[pet.mutation].scale or 1), 0, pet.mutation)
		local title = Instance.new("BillboardGui")
		local odds = Config.oddsLabel(pet)
		local rows = odds and 3 or 2
		title.Size = UDim2.fromScale(7, rows * .9)
		title.StudsOffsetWorldSpace = v(0, model:GetExtentsSize().Y + rows * .5, 0)
		title.MaxDistance = 65
		title.Parent = model.PrimaryPart
		local text = Instance.new("TextLabel")
		text.Size = UDim2.fromScale(1, 1)
		text.BackgroundTransparency = 1
		text.Font = Enum.Font.FredokaOne
		text.TextScaled = true
		text.TextColor3 = lime
		text.TextStrokeTransparency = 0
		text.Size = UDim2.fromScale(1, 1/rows)
		if odds then
			local badge = text:Clone()
			badge.Name = "BaseOdds"
			badge.Text = odds
			badge.TextColor3 = Color3.fromRGB(255,222,109)
			badge.Parent = title
			text.Position = UDim2.fromScale(0, 1/rows)
		end
		local income = text:Clone()
		income.Position = UDim2.fromScale(0, (rows-1)/rows)
		income.Text = "$" .. Config.num(Config.income(pet)) .. "/s"
		income.Parent = title
		text.Text = Config.petName(pet)
		if pet.mutation ~= 1 then
			text:SetAttribute("Mutation", pet.mutation)
			text:AddTag("MutationName")
		end
		text.Parent = title
		if data.rookie == 4 and count == 1 then model:SetAttribute("Arrival", workspace:GetServerTimeNow()) end
		model:SetAttribute("Home", home)
		model:SetAttribute("Phase", count * 2.4)
		model:AddTag("LabPet")
		lab.pets[count] = { model = model, uid = pet.uid, id = pet.id, stage = pet.stage, mutation = pet.mutation }
	end
	for i = #lab.pets, count + 1, -1 do
		lab.pets[i].model:Destroy()
		lab.pets[i] = nil
	end
	lab.income.Text = "$" .. Config.num(data.rate) .. "/s   •   " .. count .. "/" .. data.slots
end

function World.remove(player)
	if labs[player] then
		if Base.enabled then
			local anchor = labs[player].fence
			anchor:SetAttribute("OwnerId", nil)
			anchor:SetAttribute("Chambers", nil)
			for i=1,3 do anchor:SetAttribute("Job"..i,nil) end
		end
		labs[player].fence:SetAttribute("Slots", 3)
		labs[player].model:Destroy()
		labs[player] = nil
	end
end

return World
