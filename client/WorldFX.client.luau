local Models = require(game.ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Models"))
local tags = game:GetService("CollectionService")
local poses = { Walk = "walk", Idle = "idle", Run = "run", Sleep = "sleep", Reaction = "extract", Attack = "attack" }
local function near(camera, point, radius)
	return (camera - point).Magnitude < radius
end

-- Server patrol updates move the whole model. Reapply the local pose before drawing.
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
		local target = model:GetPivot()
		if not model.PrimaryPart or not near(camera.CFrame.Position, target.Position, 180) then
			rendered[model] = nil
			continue
		end
		local pose = poses[model:GetAttribute("Pose")] or "idle"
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
	-- Distant client meshes still need to follow their replicated patrol roots.
	for _, model in tags:GetTagged("Guardian") do
		if model.PrimaryPart and model:FindFirstChild("Sculpt") and not near(eye, model:GetPivot().Position, 180) then
			Models.animate(model, poses[model:GetAttribute("Pose")] or "idle", t + (model:GetAttribute("Zone") or 0))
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
