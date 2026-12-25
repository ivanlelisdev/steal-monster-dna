local Shared = game.ReplicatedStorage.Shared
local C = require(Shared.Config)
local Layout = require(Shared.Layout)
local Models = require(Shared.Models)
local E = require(script.Parent.Economy)
local Hunt = {}
local guardians = {}
local function place(g, pos, dir)
	g.pos = pos
	g.model:PivotTo(CFrame.lookAt(pos, pos + dir))
end
local function reset(g)
	g.owner = nil
	g.clock = 0
	g.model:SetAttribute("Pose", "Idle")
	place(g, Layout.centers[g.zone], Vector3.zAxis)
end
function Hunt.build()
	for i in Layout.centers do
		local model = Models.make(30 + i, 1)
		model:ScaleTo(3.4)
		model.Name = C.creatures[30 + i].name
		model:SetAttribute("Zone", i)
		local g = { model = model, zone = i }
		guardians[i] = g
		reset(g)
		model.Parent = workspace
		model:AddTag("Guardian")
	end
end
-- A closed path through spawn, with a sniff/look break every quarter turn.
function Hunt.patrol(dt)
	for zone, g in guardians do
		if g.owner then
			continue
		end
		local walk = 4 + zone * 0.25
		local cycle = walk + 2
		g.clock = (g.clock + dt) % (4 * cycle)
		local elapsed = g.clock % cycle
		local moving = elapsed < walk
		local pose = moving and "Walk" or "Idle"
		if g.model:GetAttribute("Pose") ~= pose then
			g.model:SetAttribute("Pose", pose)
		end
		local theta = (math.floor(g.clock / cycle) + math.min(elapsed / walk, 1)) * math.pi / 2
		local x, z = math.sin(theta), math.cos(theta)
		local pos = Layout.centers[zone] + Vector3.new(19 * x, 0, 13 * (z - 1))
		if (pos - g.pos).Magnitude > 0.001 then
			place(g, pos, Vector3.new(19 * z, 0, -13 * x))
		end
	end
end

function Hunt.clear(p)
	local g = p.guardian
	if not g then
		return
	end
	p.guardian = nil
	p.percent = nil
	p.siphonStart = nil
	if p.data.tutorial == 3 then
		p.data.tutorial = 2
	end
	p.send("clear")
	reset(g)
	p.dirty = true
end
function Hunt.start(p, root, now, targetZone)
	local zone = Layout.zone(root.Position)
	if targetZone ~= nil and targetZone ~= zone then return end
	local g = guardians[zone]
	if p.guardian or not g or (root.Position - g.pos).Magnitude > C.range + 1 then
		return
	end
	if g.owner then
		p.send("toast", "Guardian busy! Wait for it to return.")
		return
	end
	if #p.data.dna >= C.maxDNA then
		p.send("toast", "Clone some DNA first")
		return
	end
	g.owner = p
	p.guardian = g
	p.siphonStart = now
	g.model:SetAttribute("Pose", "Reaction")
	p.send("extract", zone, now)
end

local function chase(p, now, percent)
	local g = p.guardian
	p.percent = percent
	p.siphonStart = nil
	p.released = now
	if p.data.tutorial == 1 or p.data.tutorial == 2 then
		p.data.tutorial = 3
		p.dirty = true
	end
	g.model:SetAttribute("Pose", if p.data.event == "Sleeping Giants" then "Sleep" else "Attack")
	p.send("chase", g.zone, percent)
end
local function ragdoll(p, root)
	local character = root.Parent
	local hum = character:FindFirstChildOfClass("Humanoid")
	if not hum then
		return
	end
	local joints, parts = {}, {}
	root:SetNetworkOwner(nil)
	hum.PlatformStand = true
	hum.AutoRotate = false
	for _, motor in character:GetDescendants() do
		if
			motor:IsA("AnimationConstraint")
			and motor.Enabled
			and motor.Name ~= "Neck"
			and motor.Attachment0
			and motor.Attachment1
			and motor.Attachment0.Parent ~= root
			and motor.Attachment1.Parent ~= root
		then
			-- Upgraded avatars already have passive ball sockets.
			table.insert(joints, motor)
			motor.Enabled = false
		elseif
			motor:IsA("Motor6D")
			and motor.Name ~= "Neck"
			and motor.Part0
			and motor.Part1
			and motor.Part0 ~= root
			and motor.Part1 ~= root
			and motor.Enabled
		then
			local a, b = Instance.new("Attachment"), Instance.new("Attachment")
			a.CFrame = motor.C0
			b.CFrame = motor.C1
			a.Parent = motor.Part0
			b.Parent = motor.Part1
			local socket = Instance.new("BallSocketConstraint")
			socket.Attachment0 = a
			socket.Attachment1 = b
			socket.LimitsEnabled = true
			socket.UpperAngle = 48
			socket.Parent = motor.Part0
			table.insert(joints, motor)
			table.insert(parts, a)
			table.insert(parts, b)
			table.insert(parts, socket)
			motor.Enabled = false
		end
	end
	-- Replace sprint momentum so even a fast runner tumbles toward the plaza.
	local launch = Vector3.new(0, 59, 66)
	for _, part in character:GetChildren() do
		if part:IsA("BasePart") then
			part.AssemblyLinearVelocity = launch
			part.AssemblyAngularVelocity = Vector3.new(10, 2, 0)
		end
	end
	p.stunned = true
	p.send("impact")
	task.delay(1.35, function()
		for _, j in joints do
			if j.Parent then
				j.Enabled = true
			end
		end
		for _, v in parts do
			v:Destroy()
		end
		if hum.Parent and root.Parent and hum.Health > 0 then
			root.AssemblyAngularVelocity = Vector3.zero
			root:SetNetworkOwnershipAuto()
			hum.AutoRotate = true
			hum.PlatformStand = false
			hum:ChangeState(Enum.HumanoidStateType.GettingUp)
		end
		p.lastPos = nil
		p.budget = 12
		p.stunned = false
	end)
end
function Hunt.step(p, root, now, dt)
	local g = p.guardian
	if not g then
		return
	end
	local section = Layout.zone(root.Position)
	local zone = g.zone
	local pos = Vector3.new(root.Position.X, 0, root.Position.Z)
	local offset = pos - g.pos
	if not p.percent then
		local percent = C.samplePercent(now - p.siphonStart)
		if percent < 200 and section == zone and (root.Position - g.pos).Magnitude <= C.range + 2 then
			return
		end
		if percent < 25 then
			Hunt.clear(p)
			p.send("toast", "Stay close until 25% DNA")
			return
		end
		chase(p, now, percent)
	end
	if section <= 0 then
		if section == 0 then
			E.escape(p.data, zone, p.percent)
			p.send("toast", "Escaped! DNA secured • Open Clone")
		end
		Hunt.clear(p)
		return
	end
	local t = now - p.released
	if t > 25 + Layout.depth / 16 then
		Hunt.clear(p)
		return
	end
	if t < (p.data.event == "Sleeping Giants" and 2 or 0.65) then
		return
	end
	g.model:SetAttribute("Pose", "Run")
	local speed = C.chaseSpeed(zone, p.percent, C.speed(p.data), t)
	if offset.Magnitude <= 6 + speed * dt then
		Hunt.clear(p)
		ragdoll(p, root)
		p.send("toast", "Caught! Carried DNA lost")
		return
	end
	place(g, g.pos + offset.Unit * math.min(offset.Magnitude, speed * dt), offset.Unit)
end
return Hunt
