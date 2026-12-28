local Recipes = require(script.Parent:WaitForChild("Parts"))
local Config = require(script.Parent:WaitForChild("Config"))
local Models = {}
local sculpt = game:GetService("RunService"):IsClient() and require(script.Parent:WaitForChild("Sculpt"))
local gorillaJaw = sculpt and require(script.Parent:WaitForChild("GorillaJaw"))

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
		if p[11] == "Ball" then
			local mesh = Instance.new("SpecialMesh")
			mesh.MeshType = Enum.MeshType.Sphere
			mesh.Parent = part
		elseif p[11] then
			part.Shape = Enum.PartType[p[11]]
		end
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
			if p[5] > -1 and p[4] > 3 and part.Size.Magnitude < 1.6 then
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
	model:SetAttribute("Mutation", mutation)
	if sculpt and id <= 40 then
		task.defer(sculpt, model)
	end
	return model
end

-- The artist's rest pose is mid-bound. Unwind the forelegs around the
-- shoulders for stance, then rotate diagonal pairs without translating joints.
local function spriglet(skin, base, scale, pose, t, stride)
	local breath = math.sin(t * 2.5)
	local bounce = pose == "celebrate" and math.abs(math.sin(t * 6)) * 0.55 or 0
	-- Follow the leading toe as the flat sole rolls onto its tip.
	local arc = pose == "run" and 0.51 or 0.34
	local tilt = math.abs(stride) * arc
	local lift = 0.34 * tilt - 0.41 * tilt ^ 2
	local root = base * CFrame.new(0, (bounce + lift) * scale, 0)
	local nod = pose == "sleep" and -0.18 or pose == "attack" and -0.16 * (1 + math.sin(t * 12)) or 0
	for _, part in skin:GetChildren() do
		local pivot = root * CFrame.new(part:GetAttribute("Rest").Position * scale)
		local name = part.Name
		if name == "Head" then
			local shake = pose == "extract" and 0.07 * math.sin(t * 22) or 0
			pivot *= CFrame.Angles(nod + 0.045 * breath, 0.1 * math.sin(t * 1.35), shake + 0.03 * breath)
		elseif name == "Tail" then
			pivot *= CFrame.Angles(0.08 * breath, 0.24 * math.sin(t * 4), 0)
		elseif name == "Body" then
			pivot *= CFrame.Angles(0.025 * breath, 0, 0)
		else
			local left = name:match("Left$") ~= nil
			local rear = name:match("^Rear") ~= nil
			local stance = rear and 0.17 or left and -0.96 or -0.66
			local swing = (left == rear and 1 or -1) * stride
			local angle = stance + swing * arc
			if not rear and pose == "celebrate" then
				angle = stance * (1 - bounce / 0.55)
			end
			pivot *= CFrame.Angles(angle, 0, 0)
		end
		part:PivotTo(pivot)
	end
end

-- GiantGorillaHero, frames 10–20 at 30 fps. Sample by time even on distant rigs.
local opening = { 0, 0.035, 0.128, 0.262, 0.419, 0.583, 0.736, 0.86, 0.943, 0.987, 1 }
local function roarFrame(skin, pose, t)
	local start = skin:GetAttribute("RoarStart")
	if pose ~= "run" then
		if start then skin:SetAttribute("RoarStart", nil) end
		return 0
	end
	if not start then
		start = t
		skin:SetAttribute("RoarStart", t)
	end
	return math.max(0, (t - start) * 30)
end

local function gorillaRoar(frame)
	frame = math.min(frame, #opening - 1)
	local i = math.min(math.floor(frame) + 1, #opening - 1)
	return opening[i] + (opening[i + 1] - opening[i]) * (frame - i + 1)
end

-- Sand Colossus and Frost Titan share Blender keyframes 10, 18, 23 and 39.
local function ease(u)
	return u * u * (3 - 2 * u)
end

local function colossusBite(frame)
	if frame < 8 then return 35 * ease(frame / 8) end
	if frame < 13 then return 35 - 4 * ease((frame - 8) / 5) end
	return 31 + 3 * ease(math.min(1, (frame - 13) / 16))
end

-- The long forearms reach forward at rest. Swing forward from the
-- shoulder and back from the opposite hip, keeping the planted pair down.
local function bracedStride(skin, base, scale, pose, t, step, weight)
	local mouth = skin:FindFirstChild("Mouth")
	local jaw = skin:FindFirstChild("Jaw")
	local tongue = jaw and skin:FindFirstChild("Tongue")
	local frame = (mouth or jaw) and roarFrame(skin, pose, t) or 0
	local gap = mouth and gorillaRoar(frame) or 0
	local extension = jaw and ease(math.min(1, frame / 8)) or 0
	local stride = math.sin(t * step * 0.73) * weight
	if mouth and pose == "run" then stride *= gap end
	if jaw and pose == "run" then stride *= extension end
	local breath = math.sin(t * 2)
	local reaction = pose == "extract" and math.sin(18 * t) or 0
	local roar = not mouth and pose == "attack" and (1 + math.sin(9 * t)) * 0.5 or 0
	local cheer = pose == "celebrate" and math.sin(4 * t) ^ 2 or 0
	if pose == "slam" then
		-- Entrance weight is progress to contact. Both fists plant together.
		roar = 2.5 * (1 - weight^4)
		weight = 1
	end
	local nod = pose == "sleep" and -0.19 or 0.035 * breath + 0.16 * roar + 0.12 * cheer + 0.06 * gap
	local look = (0.13 - 0.092 * weight) * math.sin(t * 1.25)
	local chest = CFrame.new(skin.Body:GetAttribute("Rest").Position * scale)
	local torso = base * chest * CFrame.Angles(0.021 * breath, 0, 0.026 * reaction) * chest:Inverse()
	for _, part in skin:GetChildren() do
		if part == mouth or part == jaw or part == tongue then continue end
		local rest = CFrame.new(part:GetAttribute("Rest").Position * scale)
		local name = part.Name
		if name == "Head" then
			local skull = torso * rest * CFrame.Angles(nod, look, 0.056 * reaction)
			part:PivotTo(skull)
			if mouth then
				mouth:PivotTo(skull)
				gorillaJaw.open(mouth, gap)
			elseif jaw then
				local offset = jaw:GetAttribute("Rest").Position * scale - rest.Position
				local hinge = skull * CFrame.new(offset) * CFrame.Angles(-math.rad(colossusBite(frame)), 0, 0)
				jaw:PivotTo(hinge)
				if tongue then
					-- The tongue stays extended in jaw space while the beard settles.
					tongue:PivotTo(hinge * CFrame.new(0, 0, -0.1481 * scale * extension))
				end
			end
		elseif name == "Body" or name == "Back" then
			part:PivotTo(torso * rest)
		elseif name == "Tail" and mouth then
			-- Venom Kong's arch tips forward around Blender's mirrored X axis.
			local tilt = 0.055 * ease(math.min(frame / 10, 1)) - 0.02 * ease(math.clamp((frame - 10) / 25, 0, 1))
			part:PivotTo(torso * rest * CFrame.Angles(-tilt, 0, 0))
		elseif name == "Tail" then
			part:PivotTo(torso * rest * CFrame.Angles(0.055 * breath, 0.21 * math.sin(t * 3), 0))
		else
			local arm = not name:match("^Rear")
			local side = name:match("Left$") and 1 or -1
			local lift = math.max(0, stride * side * (arm and 1 or -1))
			if mouth or jaw then lift *= lift end
			if jaw and not arm then
				-- Toes straddle the hip, so lift the sole outwards before sweeping it.
				local sweep = math.cos(t * step * 0.73) * 0.22 * lift
				part:PivotTo(base * rest * CFrame.Angles(0, sweep, side * 0.19 * lift))
				continue
			end
			local reach = lift * (pose == "run" and 0.32 or 0.18)
			local angle = arm and (reach + 0.28 * roar + 0.45 * cheer) or -reach
			part:PivotTo(base * rest * CFrame.Angles(angle, 0, 0))
		end
	end
end

local function flurry(skin, base, scale, pose, t, weight)
	local sleep = pose == "sleep"
	local drift = math.sin(t * 2.8)
	local lift = (sleep and 0.035 or 0.11) * drift
	if pose == "celebrate" then
		lift += 0.38 * math.sin(t * 4) ^ 2
	end
	local pitch = sleep and -0.14 or pose == "attack" and -0.18 or 0.04 * drift
	local roll = pose == "extract" and 0.07 * math.sin(t * 22) or 0.045 * math.sin(t * 2)
	local center = skin.Head:GetAttribute("Rest").Position * scale
	local body = base * CFrame.new(center + Vector3.yAxis * lift * scale)
		* CFrame.Angles(pitch, 0.1 * math.sin(t * 1.25), roll)
	skin.Head:PivotTo(body)
	local flap = sleep and 0.04 * drift or (0.16 + weight * 0.16) * math.sin(t * 8)
	for _, wing in {skin.WingLeft, skin.WingRight} do
		local offset = wing:GetAttribute("Rest").Position * scale - center
		wing:PivotTo(body * CFrame.new(offset) * CFrame.Angles(0, 0, math.sign(offset.X) * flap))
	end
	skin.Orbit:PivotTo(body * CFrame.Angles(0, 0.24 * math.sin(t * 1.7), 0))
end

-- AbyssDrake.blend jaw keys at 10, 20, 27 and 36 (30 fps).
local function abyssBite(frame)
	if frame < 10 then return 38 * ease(frame / 10) end
	if frame < 17 then return 38 - 2 * ease((frame - 10) / 7) end
	return 36 + 2 * ease(math.min(1, (frame - 17) / 9))
end

-- Apply the skull transform to the hinge before adding the local bite.
local function hingedHead(skin, base, scale, pose, t, breath, degrees)
	local running = pose == "run"
	local head = skin.Head:GetAttribute("Rest").Position
	local jaw = skin.Jaw:GetAttribute("Rest").Position
	local nod = if running then 0.04 elseif pose == "sleep" then -0.12 else 0
	local skull = base * CFrame.new(head * scale)
		* CFrame.Angles(nod + breath * 0.035, math.sin(t * 1.4) * 0.055, 0)
	skin.Head:PivotTo(skull)
	local frame = roarFrame(skin, pose, t)
	local angle = math.rad(if type(degrees) == "number" then degrees * ease(math.min(frame / 12, 1)) else degrees(frame))
	skin.Jaw:PivotTo(skull * CFrame.new((jaw - head) * scale) * CFrame.Angles(-angle, 0, 0))
	return angle
end

local function lowStride(skin, base, scale, pose, t, step, weight, degrees)
	local breath = math.sin(t * 1.85)
	local angle = hingedHead(skin, base, scale, pose, t, breath, degrees)
	local jaw = skin.Jaw:GetPivot()
	local hinge = skin.Jaw:GetAttribute("Rest").Position
	local phase = step * t * 0.61
	local swing = math.sin(phase)
	for _, part in skin:GetChildren() do
		local name = part.Name
		if name == "Head" or name == "Jaw" then continue end
		local rest = part:GetAttribute("Rest").Position
		local joint = base * CFrame.new(rest * scale)
		if name == "Throat" then
			local head = skin.Head
			joint = head:GetPivot() * CFrame.new((rest - head:GetAttribute("Rest").Position) * scale)
			local size = part.MeshSize * scale
			local height = size.Y * (1 + math.deg(angle) * 0.24 / (43 * 0.51))
			if math.abs(part.Size.Y - height) > 0.00001 then part.Size = Vector3.new(size.X, height, size.Z) end
		elseif name == "Tail" then
			joint *= CFrame.Angles(0, 0.05 * math.sin(t * 2.6), 0)
		elseif name == "Venom" or name == "DripLeft" or name == "DripRight" then
			local anchor = jaw:PointToWorldSpace((rest - hinge) * scale)
			joint = CFrame.new(anchor) * base.Rotation
		elseif name ~= "Body" and name ~= "Back" then
			-- Alternate diagonal groups. Roll out from each hip for clearance
			-- before swinging forward, without translating the shoulder socket.
			local side = math.sign(rest.X)
			local pair = if name:match("^MidFront") or name:match("^Rear") then -side else side
			local lift = math.max(0, swing * pair) ^ 2 * weight
			local sweep = -0.21 * math.cos(phase) * pair * lift
			joint *= CFrame.Angles(0, side * sweep, side * 0.16 * lift)
		end
		part:PivotTo(joint)
	end
end

local function dragon(skin, base, scale, pose, t, step, weight)
	local stride = math.sin(t * step * 0.72) * weight
	local breath = math.sin(t * 2.1)
	hingedHead(skin, base, scale, pose, t, breath, 43)
	for _, part in skin:GetChildren() do
		if part == skin.Head or part == skin.Jaw then continue end
		local rest = part:GetAttribute("Rest").Position
		local joint = base * CFrame.new(rest * scale)
		local name = part.Name
		if name == "Body" then
			joint *= CFrame.Angles(0.012 * breath, 0, 0)
		elseif name == "Tail" then
			joint *= CFrame.Angles(0, 0.078 * math.sin(t * 2.6), 0)
		elseif name:match("^Wing") then
			local flap = if pose == "dive" then 0.26 * math.sin(weight * math.pi) - 0.09 * math.sin(weight * 2 * math.pi)
				else 0.036 * breath + 0.09 * stride
			joint *= CFrame.Angles(0, 0, math.sign(rest.X) * flap)
		else
			local rear = name:match("^Rear") ~= nil
			local side = if name:match("Left$") then 1 else -1
			local lift = math.max(0, stride * side * (if rear then -1 else 1))
			-- Rear toes straddle the hip. Roll the leg outward to clear the heel.
			local roll = if rear then math.sign(rest.X) * lift * 0.16 else 0
			joint *= CFrame.Angles(lift * (if rear then 0.11 else 0.29), 0, roll)
		end
		part:PivotTo(joint)
	end
end

function Models.animate(model, pose, t, origin, walkWeight)
	if sculpt then
		sculpt(model)
	end
	local skin = model:FindFirstChild("Sculpt")
	local base, scale = origin or model:GetPivot(), model:GetScale()
	local step = pose == "run" and 12 or pose == "walk" and 6 or 0
	local weight = walkWeight or (pose == "idle" and 0 or 1)
	local wave = math.sin(t * step) * weight
	if skin and model:GetAttribute("DNA") == 35 and skin:FindFirstChild("Jaw") then
		return lowStride(skin, base, scale, pose, t, step, weight, 35)
	elseif skin and model:GetAttribute("DNA") == 37 and skin:FindFirstChild("Jaw") then
		return lowStride(skin, base, scale, pose, t, step, weight, abyssBite)
	elseif skin and model:GetAttribute("DNA") == 34 and skin:FindFirstChild("Jaw") then
		-- Keep the enlarged guardian's forefeet near the server catch radius.
		if model:GetAttribute("Zone") == 4 then
			base *= CFrame.new(0, 0, scale * 0.89)
		end
		return dragon(skin, base, scale, pose, t, step, weight)
	elseif skin and model:GetAttribute("DNA") == 1 then
		return spriglet(skin, base, scale, pose, t, wave)
	elseif skin and model:GetAttribute("DNA") == 15 then
		return flurry(skin, base, scale, pose, t, weight)
	elseif skin and (model:GetAttribute("DNA") == 36 or model:GetAttribute("DNA") == 31 or model:GetAttribute("DNA") == 32 or model:GetAttribute("DNA") == 33 or model:GetAttribute("DNA") == 6 or model:GetAttribute("DNA") == 11) then
		return bracedStride(skin, base, scale, pose, t, step, weight)
	end
	local breath = math.sin(t * 2.5)
	local look = math.sin(t * 1.35)
	local lift = 0.115 * breath + 0.18 * math.abs(wave)
	if pose == "celebrate" then
		lift = math.abs(math.sin(t * 6))
	end
	local pitch = pose == "sleep" and -0.32 or pose == "attack" and -0.2 - 0.23 * math.sin(t * 12) or 0
	local shake = pose == "extract" and 0.14 * math.sin(t * 22) or 0
	for _, group in (skin or model):GetChildren() do
		local rest = group:GetAttribute("Rest")
		if not rest or (not skin and not group.PrimaryPart) then
			continue
		end
		local name = group.Name
		local side = name:match("Left$") and -1 or name:match("Right$") and 1 or 0
		if name:match("^Rear") or name:match("^Arm") then
			side = -side
		end
		local swing = side * wave
		local flap = name == "WingLeft" and -1 or name == "WingRight" and 1 or 0
		local bob = (side == 0 or flap ~= 0) and lift or math.max(0, swing * 0.45)
		local head = name == "Head" or name == "Twin"
		local angle = head and pitch + 0.11 * math.sin(t * 2.5 + 0.6) or swing * 0.24
		local flapWeight = step == 0 and 0 or weight
		local roll = flap * ((1 - flapWeight) * 0.17 * breath + flapWeight * 0.34 * math.sin(t * 8)) + shake
		local yaw = name == "Tail" and 0.38 * math.sin(t * 3) or 0
		if head then
			yaw = (name == "Twin" and -1 or 1) * look * (0.42 - 0.33 * weight)
			roll += 0.06 * breath
		elseif name == "Body" then
			roll += 0.045 * look
		elseif name:match("^Arm") then
			angle += (1 - flapWeight) * breath * 0.09
		end
		group:PivotTo(
			base
				* CFrame.new((rest.Position + Vector3.new(0, bob, swing * 0.35)) * scale)
				* CFrame.Angles(angle, yaw, roll)
				* rest.Rotation
		)
	end
end

return Models
