local Models = require(game.ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Models"))
local mutationFX = require(game.ReplicatedStorage.Shared.MutationFX)
local tags = game:GetService("CollectionService")
local poses = { Walk = "walk", Idle = "idle", Run = "run", Sleep = "sleep", Reaction = "extract", Attack = "attack" }
local function near(camera, point, radius)
	return (camera - point).Magnitude < radius
end

local entranceFX = require(script.Parent.EntranceFX)
local delayTime = require(game.ReplicatedStorage.Shared.Config).chaseDelay
local started = setmetatable({}, { __mode = "k" })

-- Local +Z is away from the runner. Finish at the server root before pursuit.
local function entrance(zone, age, hit)
	local u = math.clamp(age / hit, 0, 1)
	local wind = math.sin(math.pi * u)
	local settle = math.clamp((age - hit) / (delayTime - hit), 0, 1)
	local recoil = math.sin(settle * math.pi * 3) * (1 - settle)^4
	local y, z, pitch, roll, yaw = 0, 0, 0, 0, 0
	if zone == 1 then
		-- Already falling on first sight. Drive both hands through the downbeat.
		y, z = 24 * (1 - u) * (1 + 0.52 * u), 5 * (1 - u)
		pitch = 0.26 * wind - 0.085 * recoil
	elseif zone == 2 then
		-- Drill out, unwind, lock square with a quarter-turn of the shoulders.
		y = -19 * math.max(1 - u * 1.8, 0)^3 + 3 * wind
		yaw, roll = -3.4 * (1 - u)^2 + 0.13 * recoil, 0.19 * wind
	elseif zone == 3 then
		-- Punch through the ice, suspend briefly, hammer straight down.
		local rise = math.min(1, u * 2.5)
		local drop = math.max(0, (u - 0.56) / 0.44)
		y = -18 + 25 * (1 - (1 - rise)^3) - 7 * drop^2
		pitch = -0.18 * wind + 0.12 * recoil
	elseif zone == 4 then
		-- Fast descending bank, brake with a wing flare before touchdown.
		y, z = 22 * (1 - u)^1.45, 24 * (1 - u)^2
		roll = 0.48 * (1 - u) - 0.12 * wind
		pitch = -0.54 * (1 - u) + 0.27 * wind - 0.09 * recoil
	else
		-- Breach in an arc then drive eight feet into the spill.
		y = -29 * math.max(1 - 2.8 * u, 0)^2 + 8 * wind
		z, roll, pitch = 10 * (1 - u), 0.22 * math.sin(2 * math.pi * u), 0.31 * wind - 0.1 * recoil
	end
	return CFrame.new(0, y - 0.65 * recoil, z) * CFrame.Angles(pitch, yaw, roll)
end

-- Center the breach under the chest and the front feet at the catch radius.
local function guardianOrigin(model)
	local pivot = model:GetPivot()
	if model:GetAttribute("DNA") == 35 then
		return pivot * CFrame.new(0, 0, model:GetScale() * 1.84)
	end
	return pivot
end

local rendered = setmetatable({}, { __mode = "k" })
game:GetService("RunService").PreRender:Connect(function(dt)
	local camera = workspace.CurrentCamera
	if not camera then
		return
	end
	local t = os.clock()
	for _, model in tags:GetTagged("LabPet") do
		local home = model:GetAttribute("Home")
		if not home or not model.PrimaryPart then continue end
		local distanceToPen = (camera.CFrame.Position - home).Magnitude
		local visible = distanceToPen < 75
		local skin = model:FindFirstChild("Sculpt")
		local finish = skin and skin:GetAttribute("Finish")
		if finish then
			mutationFX(skin, finish, t + model:GetAttribute("Phase"), visible, distanceToPen < 48)
		end
		if not visible then
			continue
		end
		local offset = model:GetAttribute("Phase")
		local clock = (t + offset * 2) % 16
		-- Integrate a half-second speed ramp at each end of the 12-second lap.
		local edge = math.clamp(math.min(clock, 12 - clock), 0, 0.5)
		local distance = if clock < 0.5 then edge ^ 2 elseif clock > 11.5 then 11.5 - edge ^ 2 else clock - 0.25
		local phase = distance * (2 * math.pi / 11.5)
		local x, z = math.sin(phase), math.cos(phase)
		local pos = home + Vector3.new(x * 2.8, 0, z * 1.55)
		local arrival = model:GetAttribute("Arrival")
		if arrival then
			local u = math.clamp((workspace:GetServerTimeNow()-arrival)/1.3,0,1)
			pos += Vector3.new(0, math.sin(math.pi*u)*2, -5*(1-u))
		end
		model:PivotTo(CFrame.lookAt(pos, pos + Vector3.new(z * 2.8, 0, -x * 1.55)))
		Models.animate(model, clock < 12 and "walk" or "idle", t + offset, nil, edge * 2)
	end
	for _, model in tags:GetTagged("Guardian") do
		local target = guardianOrigin(model)
		if not model.PrimaryPart or not near(camera.CFrame.Position, target.Position, 180) then
			rendered[model] = nil
			continue
		end
		-- Keep the chase readable even if a device runs out of editable mesh memory.
		local root = model.PrimaryPart
		local marker = root:FindFirstChild("GuardianSignal")
		if model:FindFirstChild("Sculpt") then
			if marker then marker:Destroy() end
		elseif not marker then
			marker = Instance.new("BillboardGui")
			marker.Name = "GuardianSignal"
			marker.AlwaysOnTop = true
			marker.Size = UDim2.fromOffset(192,52)
			marker.StudsOffsetWorldSpace = Vector3.new(0,4,0)
			local warning = Instance.new("TextLabel")
			warning.Size = UDim2.fromScale(1,1)
			warning.BackgroundTransparency = 1
			warning.TextColor3 = Color3.fromRGB(255,95,75)
			warning.TextStrokeTransparency = 0
			warning.Font = Enum.Font.FredokaOne
			warning.TextScaled = true
			warning.Text = "!  "..model.Name.."  !"
			warning.Parent = marker
			marker.Parent = root
		end
		local pose = poses[model:GetAttribute("Pose")] or "idle"
		local stamp = model:GetAttribute("SpawnTime")
		local age = stamp and workspace:GetServerTimeNow() - stamp
		if age and age < delayTime then
			local zone = model:GetAttribute("Zone")
			local hit = entranceFX.hit[zone]
			if not started[model] then
				started[model] = true
				entranceFX.start(zone, target, stamp, model)
			end
			local action = if zone == 1 then "slam" elseif zone == 4 then "dive" else "attack"
			Models.animate(model, action, age, target * entrance(zone, age, hit), math.clamp(age / hit, 0, 1))
			continue
		end
		local previous = rendered[model]
		if pose == "walk" and previous and (target.Position - previous.Position).Magnitude < 5 then
			target = previous:Lerp(target, 1 - math.exp(-18 * dt))
		end
		rendered[model] = target
		Models.animate(model, pose, os.clock() + (model:GetAttribute("Zone") or 0), target)
	end
end)

while task.wait(1 / 20) do
	local camera = workspace.CurrentCamera
	if not camera then
		continue
	end
	local eye = camera.CFrame.Position
	local t = os.clock()
	-- Leave headroom for the next biome. Nearby pens reload at 75 studs.
	for _, pet in tags:GetTagged("LabPet") do
		local home = pet:GetAttribute("Home")
		local skin = pet:FindFirstChild("Sculpt")
		if skin and home and not near(eye, home, 150) then
			skin:Destroy()
			pet:SetAttribute("RequestedSculpt", nil)
		end
	end
	-- Distant client meshes still need to follow their replicated chase roots.
	for _, model in tags:GetTagged("Guardian") do
		if model.PrimaryPart and model:FindFirstChild("Sculpt") and not near(eye, guardianOrigin(model).Position, 180) then
			Models.animate(model, poses[model:GetAttribute("Pose")] or "idle", t + (model:GetAttribute("Zone") or 0), guardianOrigin(model))
		end
	end
	for _, sample in tags:GetTagged("Sample") do
		local origin = sample:GetAttribute("Origin")
		if origin and sample.Transparency < 1 and near(eye, origin, 65) then
			sample.CFrame = CFrame.new(origin + Vector3.new(0, math.sin(t * 3) * 0.5, 0))
				* CFrame.Angles(0, t * 2, math.pi / 4)
		end
	end
	for _, dash in tags:GetTagged("BeltMark") do
		if dash.LocalTransparencyModifier == 0 and near(eye, dash.Position, 65) then
			local arrow = dash.Name == "Arrow"
			local spacing, length = if arrow then 2.08 else 1.7, if arrow then 8.32 else 10.2
			dash.CFrame = CFrame.new(
				dash.Parent:GetAttribute("Start") + Vector3.new(0, 0, (dash:GetAttribute("Step") * spacing + t * 8) % length)
			)
		end
	end
end
