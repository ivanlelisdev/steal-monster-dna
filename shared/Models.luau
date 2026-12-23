local Recipes = require(script.Parent:WaitForChild("Parts"))
local Config = require(script.Parent:WaitForChild("Config"))
local Models = {}

function Models.make(id, mutation)
	local model = Instance.new("Model")
	model.Name = "Specimen" .. id
	mutation = mutation or 1
	local groups = {}
	for i, p in Recipes[id] do
		local group = groups[p[1]]
		if not group then
			group = Instance.new("Model")
			group.Name = p[1]
			group.Parent = model
			groups[p[1]] = group
		end
		local part = Instance.new("Part")
		part.Name = p[1] .. i
		part.Size = Vector3.new(p[6], p[7], p[8])
		part.CFrame = CFrame.new(p[3], p[4], p[5]) * CFrame.Angles(math.rad(p[10]), 0, math.rad(p[9]))
		part.Anchored = true
		part.CanQuery, part.CanTouch, part.CanCollide = false, false, false
		part.CastShadow = part.Size.Magnitude > 1.8
		part.Material = Enum.Material.SmoothPlastic
		local color = Color3.fromHex(p[2])
		if mutation > 1 and p[2] ~= "201a39" and p[2] ~= "fffcf1" then
			local tint = Config.mutations[mutation].color
			if mutation == 7 then
				tint = Color3.fromHSV((p[4] * 0.22) % 1, 0.85, 1)
			end
			color = color:Lerp(tint, 0.66)
			if p[5] > -1 and p[4] > 3 then
				part.Material = Enum.Material.Neon
			end
		end
		part.Color = color
		part.Parent = group
		if not group.PrimaryPart then
			group.PrimaryPart = part
			group:SetAttribute("Rest", part.CFrame)
		end
	end
	local root = Instance.new("Part")
	root.Name, root.Transparency, root.Size = "Root", 1, Vector3.one * 0.1
	root.Anchored = true
	root.CanCollide, root.CanTouch, root.CanQuery = false, false, false
	root.Parent = model
	model.PrimaryPart = root
	if id <= 40 then
		local head = groups.Head.PrimaryPart.Position
		local function socket(name, parent, offset)
			local attachment = Instance.new("Attachment")
			attachment.Name = name
			attachment.Position = offset
			attachment.Parent = parent
		end
		local skull = groups.Head.PrimaryPart
		socket("Head", root, head)
		socket("Horns", skull, Vector3.new(0, 1.1, 0))
		socket("Accessories", skull, Vector3.new(0, 0, -1.25))
		socket("Back", root, Vector3.new(0, 2, 1))
		socket("Tail", root, Vector3.new(0, 1.6, 1.4))
		for sign, name in { [-1] = "Left", [1] = "Right" } do
			socket(name .. "Wing", root, Vector3.new(1.3 * sign, 2.5, 0.6))
			socket(name .. "Arm", root, Vector3.new(1.2 * sign, 2, 0))
		end
	end
	model:SetAttribute("DNA", id)
	return model
end

function Models.animate(model, pose, t)
	local base, scale = model:GetPivot(), model:GetScale()
	local step = pose == "run" and 12 or pose == "walk" and 6 or 0
	local wave = math.sin(t * step)
	local lift = 0.07 * math.sin(t * 3) + 0.18 * math.abs(wave)
	if pose == "celebrate" then
		lift = math.abs(math.sin(t * 6))
	end
	local pitch = pose == "sleep" and -0.32 or pose == "attack" and -0.2 - 0.23 * math.sin(t * 12) or 0
	local shake = pose == "extract" and 0.14 * math.sin(t * 22) or 0
	for _, group in model:GetChildren() do
		local rest = group:GetAttribute("Rest")
		if not rest or not group.PrimaryPart then
			continue
		end
		local name = group.Name
		local side = name == "Left" and -1 or name == "Right" and 1 or 0
		local swing = side * wave
		local flap = name == "WingLeft" and -1 or name == "WingRight" and 1 or 0
		local bob = side == 0 and lift or math.max(0, swing * 0.32)
		local angle = name == "Head" and pitch + 0.05 * math.sin(t * 3) or swing * 0.24
		local roll = flap * 0.32 * math.sin(t * 8) + shake
		local yaw = name == "Tail" and 0.28 * math.sin(t * 4) or 0
		group:PivotTo(
			base
				* CFrame.new((rest.Position + Vector3.new(0, bob, swing * 0.35)) * scale)
				* CFrame.Angles(angle, yaw, roll)
				* rest.Rotation
		)
	end
end

return Models
