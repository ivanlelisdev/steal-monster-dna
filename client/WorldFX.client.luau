local Models = require(game.ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Models"))
local tags = game:GetService("CollectionService")
local poses = { Walk = "walk", Idle = "idle", Run = "run", Sleep = "sleep", Reaction = "extract", Attack = "attack" }
local function near(camera, point, radius)
	return (camera - point).Magnitude < radius
end

local entranceFX = require(script.Parent.EntranceFX)
local delayTime = require(game.ReplicatedStorage.Shared.Config).chaseDelay
local started = setmetatable({}, { __mode = "k" })

-- Local +Z extends away from the runner. All five land on the server pivot at 0.72s.
local function entrance(zone, age)
	local u = math.clamp(age / 0.72, 0, 1)
	local wind = math.sin(math.pi * u)
	local settle = math.clamp((age - 0.72) / (delayTime - 0.72), 0, 1)
	local recoil = math.sin(settle * math.pi * 2) * (1 - settle)^2
	local y, z, pitch, roll, yaw = 0, 0, 0, 0, 0
	if zone == 1 then
		-- Drop with fists raised, throw the weight onto the knuckles.
		y, z = 17 * (1 - u^3), 3 * (1 - u)
		pitch = 0.34 * math.sin(2 * math.pi * u) - 0.22 * recoil
	elseif zone == 2 then
		-- Twist up out of the sand, shoulders locking square.
		y, yaw = -14 * (1 - u)^2, -1.9 * (1 - u)^3
		roll = 0.15 * wind - 0.12 * recoil
	elseif zone == 3 then
		-- Break the ice, hang for a beat, then stamp down.
		y = -15 * math.max(1 - 2.4 * u, 0)^2 + 3 * wind^2
		pitch = -0.29 * wind + 0.23 * recoil
	elseif zone == 4 then
		-- Bank into a diving flare.
		y, z = 12 * (1 - u)^2, 7 * (1 - u)^2
		roll, pitch = 0.68 * wind, -0.48 * (1 - u) + 0.26 * wind - 0.14 * recoil
	else
		-- Corkscrew breach followed by a heavy belly landing.
		y = -27 * math.max(1 - 2 * u, 0) + 6 * wind
		roll, pitch = 0.32 * math.sin(2 * math.pi * u), 0.36 * wind - 0.25 * recoil
	end
	return CFrame.new(0, y - 0.9 * recoil, z) * CFrame.Angles(pitch, yaw, roll)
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
		if not home or not model.PrimaryPart or not near(camera.CFrame.Position, home, 75) then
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
		model:PivotTo(CFrame.lookAt(pos, pos + Vector3.new(z * 2.8, 0, -x * 1.55)))
		Models.animate(model, clock < 12 and "walk" or "idle", t + offset, nil, edge * 2)
	end
	for _, model in tags:GetTagged("Guardian") do
		local target = guardianOrigin(model)
		if not model.PrimaryPart or not near(camera.CFrame.Position, target.Position, 180) then
			rendered[model] = nil
			continue
		end
		local pose = poses[model:GetAttribute("Pose")] or "idle"
		local stamp = model:GetAttribute("SpawnTime")
		local age = stamp and workspace:GetServerTimeNow() - stamp
		if age and age < delayTime then
			local zone = model:GetAttribute("Zone")
			if not started[model] then
				started[model] = true
				entranceFX(zone, target, stamp)
			end
			local action = if zone == 4 and age < 0.72 then "dive" else "attack"
			Models.animate(model, action, age + 0.06, target * entrance(zone, age))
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
		if near(eye, dash.Position, 65) then
			dash.CFrame = CFrame.new(
				dash.Parent:GetAttribute("Start") + Vector3.new(0, 0, (dash:GetAttribute("Step") * 1.7 + t * 8) % 10.2)
			)
		end
	end
end
