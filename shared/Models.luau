local Recipes = require(script.Parent:WaitForChild("Parts"))
local NightParts = require(script.Parent:WaitForChild("NightParts"))
local Config = require(script.Parent:WaitForChild("Config"))
local Looks = require(script.Parent.MutationLook)
local Models = {}
local sandpinch = require(script.Parent:WaitForChild("SandpinchPose"))
local dunePup = require(script.Parent:WaitForChild("DunePupPose"))
local sculpt = game:GetService("RunService"):IsClient() and require(script.Parent:WaitForChild("Sculpt"))
local gorillaJaw = sculpt and require(script.Parent:WaitForChild("GorillaJaw"))

function Models.make(id, mutation)
	local model = Instance.new("Model")
	model.Name = "Specimen" .. id
	mutation = mutation or 1
	local paint = Looks.palette(Config.mutations[mutation])
	local groups = {}
	local recipe = NightParts[id] or Recipes[Config.creatures[id] and Config.creatures[id].fallback or id]
	for i, p in recipe do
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
		-- Keep gameplay pivots and sockets, never render the legacy rig during replication or loading.
		if Config.creatures[id] then part.Transparency = 1 end
		part.Name = p[1] .. i
		part.Size = Vector3.new(p[6], p[7], p[8])
		part.CFrame = CFrame.new(p[3], p[4], p[5]) * CFrame.Angles(math.rad(p[10]), 0, math.rad(p[9]))
		part.Anchored = true
		part.CanQuery, part.CanTouch, part.CanCollide = false, false, false
		part.CastShadow = part.Size.Magnitude > 1.8
		part.Material = Enum.Material.SmoothPlastic
		local color = Color3.fromHex(p[2])
		if paint and p[2] ~= "201a39" and p[2] ~= "fffcf1" then
			color = paint(color)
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
	if Config.creatures[id] then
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
	if sculpt and Config.creatures[id] then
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
	local full = math.deg(0.91)
	if frame < 10 then return full * ease(frame / 10) end
	if frame < 17 then return full - 2 * ease((frame - 10) / 7) end
	return full - 2 + 2 * ease(math.min(1, (frame - 17) / 9))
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

-- Keep the rostrum welded to the swimming trunk and articulate the fork in tail space.
local function swim(skin, base, scale, pose, t, step, weight)
	local drive = if step > 0 then weight else 0
	local beat = t * 3.6
	local bob = math.sin(t * 2.4)
	local body = base * CFrame.new(0, (0.56 + 0.12 * bob) * scale, 0)
		* CFrame.Angles(0.032 * bob, 0.055 * math.sin(beat), 0.035 * math.cos(beat))
	local function rest(part)
		return part:GetAttribute("Rest").Position * scale
	end
	for _, part in {skin.Body, skin.Head} do part:PivotTo(body * CFrame.new(rest(part))) end
	local hinge = rest(skin.Jaw)
	local angle = math.rad(abyssBite(roarFrame(skin, pose, t)))
	local jaw = body * CFrame.new(hinge) * CFrame.Angles(-angle, 0, 0)
	skin.Jaw:PivotTo(jaw)
	skin.Venom:PivotTo(CFrame.new(jaw:PointToWorldSpace(rest(skin.Venom) - hinge)) * base.Rotation)
	local tail = body * CFrame.new(rest(skin.Tail)) * CFrame.Angles(0, (0.09 + drive * 0.08) * math.sin(beat - 0.65), 0)
	skin.Tail:PivotTo(tail)
	skin.Fork:PivotTo(tail * CFrame.new(rest(skin.Fork) - rest(skin.Tail))
		* CFrame.Angles(0, (0.10 + drive * 0.13) * math.sin(beat - 1.45), 0))
	for _, fin in {skin.FinLeft, skin.FinRight} do
		local pos = rest(fin)
		fin:PivotTo(body * CFrame.new(pos) * CFrame.Angles(0, 0, math.sign(pos.X) * 0.095 * bob))
	end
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

local function wings(skin, torso, scale, flap)
	for _, wing in { skin.WingLeft, skin.WingRight } do
		local pivot = wing:GetAttribute("Rest").Position
		wing:PivotTo(torso * CFrame.new(pivot * scale) * CFrame.Angles(0, 0, math.sign(pivot.X) * flap))
	end
end

-- Keep each rib, membrane and marking on the same moving wing. The tail
-- and skull use the same hovering frame so the neck never separates.
local function neonBat(skin, base, scale, pose, t, step, weight)
	local flight = if step > 0 then math.clamp(weight, 0, 1) else 0
	local beat = math.sin(t * 7.4)
	local cheer = if pose == "celebrate" then 0.23 * math.sin(4 * t)^2 else 0
	local torso = base * CFrame.new(0, scale * (0.13 - 0.08 * beat + cheer), 0)
	local function place(part, pitch, yaw)
		part:PivotTo(torso * CFrame.new(part:GetAttribute("Rest").Position * scale) * CFrame.Angles(pitch, yaw, 0))
	end
	place(skin.Body, 0, 0)
	local nod = if pose == "sleep" then -0.12 elseif pose == "attack" then -0.10 * math.sin(t * 9) else 0
	place(skin.Head, nod + 0.035 * beat, 0.11 * math.sin(t * 1.6))
	place(skin.Tail, 0.09 * math.sin(7.4 * t - 0.7), 0.07 * math.sin(2 * t))
	-- A symmetric upstroke above 0.2 rad cuts through the ear tips.
	wings(skin, torso, scale, (0.18 + 0.08 * flight) * beat - (0.06 + 0.04 * flight) * beat^2)
end

local function skybeak(skin, base, scale, pose, t, step, weight)
	local flight = if step > 0 then weight else 0
	local beat = math.sin(t * 6.2)
	local lift = 0.52 - 0.13 * beat
	local torso = base * CFrame.new(0, lift * scale, 0)
	local function place(part, pitch, yaw)
		part:PivotTo(torso * CFrame.new(part:GetAttribute("Rest").Position * scale) * CFrame.Angles(pitch, yaw, 0))
	end
	place(skin.Body, 0, 0)
	hingedHead(skin, torso, scale, pose, t, beat, math.deg(0.76))
	wings(skin, torso, scale, -0.16 + (0.29 + 0.17 * flight) * beat)
	place(skin.Tail, 0.068 * math.sin(t * 6.2 - 0.8), 0.08 * math.sin(t * 2))
	local tuck = 0.07 * beat - 0.14 * flight
	place(skin.Left, tuck, 0)
	place(skin.Right, tuck, 0)
end

local function stride(skin, base, scale, pose, t, step, weight, id)
	local phase = t * step
	local gait = if step > 0 then weight else 0
	local breath = math.sin(t * 2.5)
	local lift = 0.018 * breath + 0.032 * gait * math.sin(phase)^2
	local torso = base * CFrame.new(0, lift * scale, 0)
	skin.Body:PivotTo(torso * CFrame.new(skin.Body:GetAttribute("Rest").Position * scale))
	local hybrid, pyro = id == 38, id == 22
	if pyro then
		wings(skin, torso, scale, (0.076 + 0.16 * gait) * math.sin(t * 3.8))
	elseif hybrid then
		wings(skin, torso, scale, 0.065 * breath + gait * (0.14 + 0.10 * math.sin(phase)))
	end
	local angle = hingedHead(skin, torso, scale, pose, t, breath, math.deg(if pyro then 0.855 elseif hybrid then 0.75 else 0.59))
	local lining = skin.Throat
	local offset = lining:GetAttribute("Rest").Position - skin.Head:GetAttribute("Rest").Position
	local size = lining.MeshSize * scale
	local extra = (if pyro then 0.32 elseif hybrid then 0.488 else 0.4) * scale * math.sin(angle)
	local height = size.Y + extra
	if math.abs(lining.Size.Y - height) > 0.00001 then lining.Size = Vector3.new(size.X, height, size.Z) end
	lining:PivotTo(skin.Head:GetPivot() * CFrame.new(offset * scale - Vector3.yAxis * extra * 0.5))
	skin.Tail:PivotTo(torso * CFrame.new(skin.Tail:GetAttribute("Rest").Position * scale)
		* CFrame.Angles(0.05 * breath, 0.12 * math.sin(2 * t) + 0.06 * gait * math.sin(phase), 0))
	-- Rotate diagonal pairs about the exported shoulders and hips. Compensate
	-- for the toe or heel touching first as each paw rolls over the ground.
	for i, leg in { skin.Left, skin.Right, skin.RearRight, skin.RearLeft } do
		local rest = leg:GetAttribute("Rest").Position
		local sign = if i % 2 == 1 then 1 else -1
		local angle = sign * gait * math.sin(phase) * (if pose == "run" then 0.24 else 0.145)
		local edge = if i <= 2 then (if angle > 0 then 0.046 else -0.424)
			else (if angle > 0 then 0.381 else -0.09)
		local rise = math.max(0, sign * math.cos(phase))^2 * gait * 0.125
		local roll = edge * math.sin(angle)
		if pyro then
			-- Three support points from the baked heel, pad and claw.
			local sine = math.sin(angle)
			roll = math.max((if i <= 2 then -0.291 else 0.586) * sine - 0.04541 * math.cos(angle),
				(if i <= 2 then -0.641 else 0.236) * sine, (if i <= 2 then -1.105 else -0.2282) * sine)
		elseif hybrid then
			-- Support points on the baked heel and longest digit.
			roll = math.max((if i <= 2 then 0.05672 else 0.4646) * math.sin(angle) - 0.005615 * math.cos(angle),
				(if i <= 2 then -0.72502 else -0.31738) * math.sin(angle))
		end
		local dy = rise + roll - rest.Y * (1 - math.cos(angle))
		leg:PivotTo(base * CFrame.new((rest + Vector3.yAxis * dy) * scale) * CFrame.Angles(angle, 0, 0))
	end
end

-- Front and rear sole limits relative to the Blender hip pivots, in studs.
local soles = {
	[5] = {-0.631, -0.215, 0.292, 0.708},
	[40] = {-1.587, -1.498, 0.295, 0.789},
	[17] = {-0.533, 0.618, -0.177, 0.974},
	[29] = {-1.144, -0.381, -0.157, 0.672},
	[41] = {-0.637, 0.392, -0.429, 0.601},
}
local function heavy(skin, base, scale, pose, t, step, weight, feet, id)
	local breath = math.sin(t * 2)
	hingedHead(skin, base, scale, pose, t, breath, math.deg(if id == 40 then 0.25 elseif id == 5 then 0.18 else 0.59))
	local function rest(part)
		return part:GetAttribute("Rest").Position * scale
	end
	skin.Body:PivotTo(base * CFrame.new(rest(skin.Body)))
	skin.Tail:PivotTo(base * CFrame.new(rest(skin.Tail)) * CFrame.Angles(0, 0.16 * math.sin(t * 3), 0))
	local trunk = skin:FindFirstChild("Trunk")
	if trunk then
		trunk:PivotTo(skin.Head:GetPivot() * CFrame.new(rest(trunk) - rest(skin.Head))
			* CFrame.Angles(0.055 + 0.045 * math.sin(t * 2.5), 0, 0.035 * breath))
	end
	for i, leg in {skin.Left, skin.Right, skin.RearRight, skin.RearLeft} do
		local phase = t * step * 0.77
		local sign = if i % 2 == 0 then -1 else 1
		local angle = sign * math.sin(phase) * weight * (if step == 12 then 0.29 else 0.19)
		local lift = if step > 0 then math.max(0, sign * math.cos(phase)) * weight * 0.15 else 0
		local hip = rest(leg)
		if id == 40 and i <= 2 then
			-- Sweep the long forearms around their shoulders without levering the claws through the floor.
			leg:PivotTo(base * CFrame.new(hip) * CFrame.Angles(0, angle * 0.54, sign * lift * 0.42))
			continue
		end
		local edge = feet[(if i <= 2 then 0 else 2) + (if angle < 0 then 1 else 2)]
		local rise = (lift + edge * math.sin(angle)) * scale - hip.Y * (1 - math.cos(angle))
		leg:PivotTo(base * CFrame.new(hip + Vector3.yAxis * rise) * CFrame.Angles(angle, 0, 0))
	end
end

-- Lower hull of the packed paws, as (Z from hip, sole height) pairs.
local pawContacts = {
	[18] = {
		{-0.72069, 0.00684, -0.67162, 0, -0.32738, 0, 0.14845, 0.05225},
		{-0.30811, 0.00562, -0.19727, 0, 0.07104, 0, 0.10767, 0.00073, 0.39844, 0.04321},
	},
	[42] = {
		{-0.57178, -0.00293, -0.53711, -0.0061, -0.48096, -0.01001, -0.4187, -0.01001, -0.24023, 0, 0.10742, 0.05322},
		{0.00857, -0.00293, 0.04714, -0.00586, 0.10989, -0.00952, 0.16335, -0.00952, 0.39797, 0.00098, 0.6841, 0.05103},
	},
	[44] = {
		{-1.54773, 0, -0.511842, 0},
		{0.258012, 0, 1.293901, 0},
	},
}
-- Eclipse has a fixed snarl. Only the other saber cats have a separate jaw.
local function saber(skin, base, scale, pose, t, step, weight, id)
	local hybrid = id ~= 18
	local gait = if step > 0 then math.clamp(weight, 0, 1) else 0
	local phase = step * t
	local breath = math.sin(2.5 * t)
	local torso = base * CFrame.new(0, scale * (0.012 * breath + 0.022 * gait * math.sin(phase)^2), 0)
	local function rest(part)
		return part:GetAttribute("Rest").Position
	end
	skin.Body:PivotTo(torso * CFrame.new(rest(skin.Body) * scale))
	local skull = torso * CFrame.new(rest(skin.Head) * scale)
		* CFrame.Angles(0.025 * breath + 0.035 * gait, 0.038 * math.sin(t * 1.4), 0)
	local gape = if pose == "attack" or pose == "celebrate" then 0.5 - 0.5 * math.cos(t * 5)
		elseif pose == "run" then 0.45 * gait else 0
	if id == 44 then
		skull *= CFrame.Angles(0.08 * gape, 0, 0)
	else
		skin.Jaw:PivotTo(skull * CFrame.new((rest(skin.Jaw) - rest(skin.Head)) * scale)
			* CFrame.Angles(-gape * (if hybrid then 0.782 else 0.515), 0, 0))
	end
	skin.Head:PivotTo(skull)
	skin.Tail:PivotTo(torso * CFrame.new(rest(skin.Tail) * scale)
		* CFrame.Angles(0.04 * breath, 0.105 * math.sin(2 * t) + 0.045 * gait * math.sin(phase), 0))
	if hybrid then
		wings(skin, torso, scale, 0.038 * breath + 0.085 * gait * math.sin(phase))
	end
	local arc = if pose == "run" then 0.19 else 0.13
	-- Eclipse reaches farther forward. A shallower arc keeps the rolling
	-- paws grounded without pulling the shoulders off the chest.
	if id == 44 then arc *= 0.45 end
	for i, leg in { skin.Left, skin.Right, skin.RearRight, skin.RearLeft } do
		local hip = rest(leg)
		local sign = if i % 2 == 1 then 1 else -1
		local angle = sign * gait * math.sin(phase) * arc
		local lift = math.max(0, sign * math.cos(phase))^2 * gait * 0.10
		local contacts = pawContacts[id][if i <= 2 then 1 else 2]
		local sn, cs = math.sin(angle), math.cos(angle)
		local roll = -math.huge
		for j = 1, #contacts, 2 do
			roll = math.max(roll, contacts[j] * sn - contacts[j + 1] * cs)
		end
		local dy = lift + roll - hip.Y * (1 - cs)
		leg:PivotTo(base * CFrame.new((hip + Vector3.yAxis * dy) * scale) * CFrame.Angles(angle, 0, 0))
	end
end

-- Packed heel, toe and claw contacts (Z from hip, height). Both stances are asymmetric.
local rexContacts = {
	[24] = {{-0.129983, 0, 1.237204, 0}, {-1.260823, 0, 0.106365, 0}},
	[43] = {{-1.70657, 0.011963, -1.520291, 0, -0.503445, 0}, {-0.953021, 0.011963, -0.766742, 0, 0.250104, 0}},
}

local function rex(skin, base, scale, pose, t, step, weight, id)
	local gait = if step > 0 then math.clamp(weight, 0, 1) else 0
	local swing = gait * math.sin(t * step) * (if pose == "run" then 0.143 else 0.1)
	local breath = math.sin(t * 2.5)
	local function rest(part)
		return part:GetAttribute("Rest").Position * scale
	end
	local function rise(i, angle, hip)
		local sn, cs = math.sin(angle), math.cos(angle)
		local contacts = rexContacts[id][i]
		local roll = -math.huge
		for j = 1, #contacts, 2 do
			roll = math.max(roll, contacts[j] * sn - contacts[j + 1] * cs)
		end
		local lift = math.max(0, (if i == 1 then 1 else -1) * math.cos(t * step))^2 * gait * 0.115
		return scale * (roll + lift) - hip.Y * (1 - cs)
	end
	-- Bank the whole torso between foot contacts so neither thigh leaves its socket.
	local left, right = rest(skin.Left), rest(skin.Right)
	local a, b = rise(1, swing, left), rise(2, -swing, right)
	local bank = math.asin((b - a) / (right.X - left.X))
	local torso = base * CFrame.new(0, left.Y + (a + b) / 2, 0) * CFrame.Angles(0, 0, bank) * CFrame.new(0, -left.Y, 0)
	local upright = CFrame.Angles(0, 0, -bank)
	skin.Left:PivotTo(torso * CFrame.new(left) * upright * CFrame.Angles(swing, 0, 0))
	skin.Right:PivotTo(torso * CFrame.new(right) * upright * CFrame.Angles(-swing, 0, 0))
	skin.Body:PivotTo(torso * CFrame.new(rest(skin.Body)))
	local skull = torso * CFrame.new(rest(skin.Head)) * CFrame.Angles(0.033 * breath, math.sin(t * 1.4) * 0.036, 0)
	skin.Head:PivotTo(skull)
	local gape = if pose == "attack" or pose == "celebrate" then 0.5 - 0.5 * math.cos(t * 5)
		elseif pose == "run" then 0.45 * gait else 0
	skin.Jaw:PivotTo(skull * CFrame.new(rest(skin.Jaw) - rest(skin.Head)) * CFrame.Angles(-gape * (if id == 24 then 0.833 else 0.906), 0, 0))
	skin.Tail:PivotTo(torso * CFrame.new(rest(skin.Tail)) * CFrame.Angles(0.025 * breath, 0.071 * math.sin(t * 2) - swing * 0.58, 0))
	if id == 24 then
		skin.ArmLeft:PivotTo(torso * CFrame.new(rest(skin.ArmLeft)) * CFrame.Angles(0.04 * breath - swing, 0, 0))
		skin.ArmRight:PivotTo(torso * CFrame.new(rest(skin.ArmRight)) * CFrame.Angles(0.04 * breath + swing, 0, 0))
	end
end

local function coalclaw(skin, base, scale, t, step, weight)
	local function rest(part)
		return part:GetAttribute("Rest").Position * scale
	end
	skin.Head:PivotTo(base * CFrame.new(rest(skin.Head)))
	for i, side in {"Left", "Right"} do
		local sign = if i == 1 then -1 else 1
		local arm, tip = skin["Arm"..side], skin["Pincer"..side]
		local swing = sign * math.sin(step*t) * weight
		local joint = base * CFrame.new(rest(arm)) * CFrame.Angles(0.055 + 0.045*swing, 0, 0)
		arm:PivotTo(joint)
		tip:PivotTo(joint * CFrame.new(rest(tip)-rest(arm)) * CFrame.Angles(0, sign * (0.09*math.sin(t*3)+0.12*swing), 0))
		for j = 0, 3 do
			local leg = skin[side..j]
			local phase = sign * (if j%2 == 0 then 1 else -1)
			local lift = if step > 0 then math.max(0, phase*math.cos(step*t))*weight else 0
			leg:PivotTo(base * CFrame.new(rest(leg)) * CFrame.Angles(0, sign*phase*swing*0.18, sign*lift*0.19))
		end
	end
end


local function clovercap(skin, base, scale, pose, t, step, weight)
	local cheer = pose == "celebrate"
	local wave = if cheer then math.sin(t * 8) else math.sin(t * step) * math.clamp(weight, 0, 1)
	local air = math.max(0, wave)
	local hop = air * (if cheer then 0.57 elseif step == 12 then 0.4 else 0.22)
	local root = base * CFrame.new(0, scale * hop, 0)
	local breath = 0.013 * math.sin(t * 3)
	local crouch = math.min(0, wave) * 0.032
	local chest = root * CFrame.new(0, scale * (breath + crouch), 0)
	local nod = if pose == "sleep" then -0.07 elseif pose == "attack" then -0.075 * math.sin(t * 6)^2
		else breath + air * 0.055
	local look = if pose == "extract" then math.sin(t * 17) * 0.028 else math.sin(t * 1.5) * 0.035
	-- The fingers, stem and both leaf tiers travel together, including on landing.
	local grip = root * CFrame.Angles(0, 0, -0.035 * air)
	for _, part in skin:GetChildren() do
		local rest = CFrame.new(part:GetAttribute("Rest").Position * scale)
		if part == skin.Right or part == skin.Back then
			part:PivotTo(grip * rest)
		elseif part == skin.Head then
			part:PivotTo(chest * rest * CFrame.Angles(nod, look, 0))
		elseif part == skin.Body then
			part:PivotTo(chest * rest)
		else
			part:PivotTo(root * rest * CFrame.Angles(air * (if part == skin.Left then 0.12 else -0.16), 0, 0))
		end
	end
end

-- Moss Kong v02. Each closed fist, sleeve and upper arm shares a shoulder pivot.
local function mossKong(skin, base, scale, pose, t, step, weight)
	local phase = step * t * 0.78
	local gait = if step > 0 then math.clamp(weight, 0, 1) else 0
	local breath = math.sin(2.5 * t)
	local cheer = if pose == "celebrate" then math.sin(t * 4)^2 else 0
	local strike = if pose == "attack" or pose == "slam" then math.sin(t * 5)^2 else 0
	local shake = if pose == "extract" then math.sin(t * 17) * 0.035 else 0
	local torso = base * CFrame.new(0, scale * (0.018 * breath + 0.035 * cheer), 0)
	local function rest(part)
		return part:GetAttribute("Rest").Position
	end
	skin.Body:PivotTo(torso * CFrame.new(rest(skin.Body) * scale))
	local pitch = if pose == "sleep" then -0.10 else 0.027 * breath + 0.10 * cheer - 0.065 * strike
	skin.Head:PivotTo(torso * CFrame.new(rest(skin.Head) * scale)
		* CFrame.Angles(pitch, 0.056 * math.sin(t * 1.4) + shake, 0))
	for i, limb in {skin.ArmLeft, skin.ArmRight, skin.Right, skin.Left} do
		local arm = i <= 2
		local sign = if i % 2 == 1 then 1 else -1
		local p = rest(limb)
		local angle = sign * math.sin(phase) * gait * (if arm then 0.099 else 0.15)
		local lift = math.max(0, sign * math.cos(phase))^2 * gait * 0.105
		if arm then
			angle += 0.22 * strike + 0.14 * cheer
		end
		-- Roll over the supporting edge, measured from the packed knuckles and heel.
		local sn, cs = math.sin(angle), math.cos(angle)
		local roll = if arm then math.max(-1.599013 * sn, -1.047011 * sn)
			else math.max(-0.867666 * sn, -0.368643 * sn, 0.346933 * sn - 0.005371 * cs)
		local dy = lift + roll - p.Y * (1 - cs)
		if arm and angle > 0 then dy = math.max(dy, lift - 0.12) end
		limb:PivotTo(base * CFrame.new((p + Vector3.yAxis * dy) * scale) * CFrame.Angles(angle, 0, 0))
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
	local id = model:GetAttribute("DNA")
	if skin and id == 10 and skin:FindFirstChild("FanLeft") then
		return require(script.Parent.EmberwingPose)(skin, base, scale, pose, t, step, weight)
	elseif skin and id == 7 and skin:FindFirstChild("Jaw") then
		return dunePup(skin, base, scale, pose, t, step, weight)
	elseif skin and id == 8 and skin:FindFirstChild("ClawLeft") then
		return sandpinch(skin, base, scale, pose, t, step, weight)
	elseif skin and id == 2 then
		return mossKong(skin, base, scale, pose, t, step, weight)
	elseif skin and id == 3 then
		return clovercap(skin, base, scale, pose, t, step, weight)
	elseif NightParts[id] then
		local rig = skin or model
		if not skin then
			-- A replicated fallback may arrive over several frames.
			local count = 0
			for _, group in rig:GetChildren() do
				if group:IsA("Model") and group.PrimaryPart and group:GetAttribute("Rest") then count += 1 end
			end
			if count ~= (if id == 28 then 5 else 9) then return end
		end
		if id == 28 then return neonBat(rig, base, scale, pose, t, step, weight) end
		return saber(rig, base, scale, pose, t, step, weight, id)
	elseif skin and soles[id] then
		return heavy(skin, base, scale, pose, t, step, weight, soles[id], id)
	elseif skin and rexContacts[id] and skin:FindFirstChild("Jaw") then
		return rex(skin, base, scale, pose, t, step, weight, id)
	elseif skin and (id == 18 or id == 42) and skin:FindFirstChild("Jaw") then
		return saber(skin, base, scale, pose, t, step, weight, id)
	elseif skin and id == 20 and skin:FindFirstChild("PincerLeft") then
		return coalclaw(skin, base, scale, t, step, weight)
	elseif skin and id == 26 and skin:FindFirstChild("Fork") then
		return swim(skin, base, scale, pose, t, step, weight)
	elseif skin and id == 4 and skin:FindFirstChild("Jaw") then
		return skybeak(skin, base, scale, pose, t, step, weight)
	elseif skin and (id == 14 or id == 38 or id == 22) and skin:FindFirstChild("Jaw") then
		return stride(skin, base, scale, pose, t, step, weight, id)
	elseif skin and model:GetAttribute("DNA") == 35 and skin:FindFirstChild("Jaw") then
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
