local Models = require(game.ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Models"))
local tags = game:GetService("CollectionService")
local poses = { Idle = "idle", Run = "run", Sleep = "sleep", Reaction = "extract", Attack = "attack" }
local function near(camera, point, radius)
	return (camera - point).Magnitude < radius
end

while task.wait(1 / 20) do
	local camera = workspace.CurrentCamera
	if not camera then
		continue
	end
	local eye = camera.CFrame.Position
	local t = os.clock()
	for _, sample in tags:GetTagged("Sample") do
		local origin = sample:GetAttribute("Origin")
		if origin and sample.Transparency < 1 and near(eye, origin, 65) then
			sample.CFrame = CFrame.new(origin + Vector3.new(0, math.sin(t * 3) * 0.5, 0))
				* CFrame.Angles(0, t * 2, math.pi / 4)
		end
	end
	for _, model in tags:GetTagged("Guardian") do
		if near(eye, model:GetPivot().Position, 150) then
			Models.animate(model, poses[model:GetAttribute("Pose")] or "idle", t)
		end
	end
	for _, model in tags:GetTagged("LabPet") do
		local home = model:GetAttribute("Home")
		if not home or not near(eye, home, 75) then
			continue
		end
		local phase = t * 0.52 + model:GetAttribute("Phase")
		local x, z = math.sin(phase), math.cos(phase)
		local pos = home + Vector3.new(x * 2.8, 0, z * 1.55)
		model:PivotTo(CFrame.lookAt(pos, pos + Vector3.new(z * 2.8, 0, -x * 1.55)))
		Models.animate(model, "walk", t)
	end
	for _, dash in tags:GetTagged("BeltMark") do
		if near(eye, dash.Position, 65) then
			dash.CFrame = CFrame.new(
				dash.Parent:GetAttribute("Start") + Vector3.new(0, 0, (dash:GetAttribute("Step") * 1.7 + t * 8) % 10.2)
			)
		end
	end
	for _, cube in tags:GetTagged("PrizeCube") do
		if near(eye, cube.Position, 110) then
			cube.Orientation = Vector3.new(0, t * 55 + cube:GetAttribute("Offset") * 40, 45)
		end
	end
end
