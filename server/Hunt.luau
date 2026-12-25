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
local function guardian(zone)
	local model = Models.make(30 + zone, 1)
	model:ScaleTo(3.4)
	model.Name = C.creatures[30 + zone].name
	model:SetAttribute("Zone", zone)
	return {model = model, zone = zone}
end

local function show(g)
	g.model.Parent = workspace
	g.model:AddTag("Guardian")
end

local specimens = {}
local rng = Random.new()
local titles = {
	{"Ancient Jaw", "Petrified Fang", "Titan Skull"},
	{"Wild DNA Pod", "Bloom Pod", "Primal Pod"},
	{"DNA Echo", "Mutant Mirage", "Genetic Wisp"},
}
local function populate(node, rank)
	local part = node.part
	if not rank then
		local roll = rng:NextNumber(0, 100)
		for i, threshold in {40, 67, 84, 94, 99, 100} do
			if roll <= threshold then rank = i break end
		end
	end
	local species = (node.zone - 1) * 6 + rank
	local kind = part:GetAttribute("Kind")
	repeat node.seed = rng:NextNumber() until node.seed < 1
	part:SetAttribute("Species", species)
	part:SetAttribute("Rarity", C.specimenRarity(species))
	part:SetAttribute("Title", titles[kind][rng:NextInteger(1, 3)])
	part:SetAttribute("Available", true)
end

function Hunt.build()
	for zone in Layout.centers do
		local g = guardian(zone)
		guardians[zone] = g
		reset(g)
		show(g)
		local ranks = {1, 2, 3, 4, 5, 6}
		for i = 1, 20 do
			local row = math.floor((i - 1) / 4)
			local col = (i - 1) % 4
			local part = Instance.new("Part")
			part.Name = "Specimen"
			part.Size = Vector3.new(5, 5, 5)
			part.Anchored = true
			part.Transparency = 1
			part.CanCollide, part.CanTouch, part.CastShadow = false, false, false
			local x = (col - 1.5) * 26 + rng:NextNumber(-5, 5)
			local depth = 19 + row * 21 + rng:NextNumber(-3, 3)
			part.Position = Vector3.new(x, 2.5, -(zone - 1) * Layout.span - depth)
			part:SetAttribute("Zone", zone)
			part:SetAttribute("Kind", (i + zone) % 3 + 1)
			local node = {part = part, zone = zone}
			specimens[part] = node
			-- Scatter one of each species among the weighted spawns.
			local rank
			if rng:NextInteger(1, 21 - i) <= #ranks then
				rank = table.remove(ranks, rng:NextInteger(1, #ranks))
			end
			populate(node, rank)
			part:AddTag("Specimen")
			part.Parent = workspace
		end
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
	if g.node then
		g.node.part:SetAttribute("Collecting", false)
	elseif guardians[g.zone] == g then
		reset(g)
	else
		g.model:Destroy()
	end
	if p.data.tutorial == 3 then
		p.data.tutorial = 2
	end
	p.send("clear")
	p.dirty = true
end

function Hunt.start(p, root, now, part)
	local node = specimens[part]
	if p.guardian or not node or not part:GetAttribute("Available") or Layout.zone(root.Position) ~= node.zone
		or (root.Position - part.Position).Magnitude > C.range + 1 then return end
	if part:GetAttribute("Collecting") then
		p.send("toast", "Someone is collecting this sample")
		return
	end
	if #p.data.dna >= C.maxDNA then
		p.send("toast", "Clone some DNA first")
		return
	end
	part:SetAttribute("Collecting", true)
	p.guardian = {zone = node.zone, node = node, started = now}
	p.send("extract", part, now, node.seed)
end

local function chase(p, now, elapsed)
	local node = p.guardian.node
	local part = node.part
	-- A second runner needs a separate pursuer without stealing the first chase.
	local g = guardians[node.zone]
	if g.owner then g = guardian(node.zone) end
	g.owner = p
	g.species = part:GetAttribute("Species")
	g.rarity = part:GetAttribute("Rarity")
	g.luck = C.sampleLuck(elapsed, node.seed)
	g.intensity = math.min(200, elapsed * 200 / C.siphonTime)
	g.released = now
	p.guardian = g
	local z = math.max(-node.zone * Layout.span + 5, part.Position.Z - 8)
	place(g, Vector3.new(part.Position.X, 0, z), Vector3.zAxis)
	if not g.model.Parent then show(g) end
	part:SetAttribute("Available", false)
	task.delay(12, function()
		part:SetAttribute("Collecting", false)
		populate(node)
	end)
	if p.data.tutorial == 1 or p.data.tutorial == 2 then
		p.data.tutorial = 3
		p.dirty = true
	end
	g.model:SetAttribute("Pose", if p.data.event == "Sleeping Giants" then "Sleep" else "Attack")
	p.send("chase", g.zone, g.luck)
	return g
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
	if g.node then
		local elapsed = now - g.started
		if elapsed < C.siphonTime and section == zone and (root.Position - g.node.part.Position).Magnitude <= C.range + 2 then
			return
		end
		if elapsed < 0.5 then
			Hunt.clear(p)
			p.send("toast", "Stay close for half a second")
			return
		end
		g = chase(p, now, math.min(elapsed, C.siphonTime))
	end
	local offset = pos - g.pos
	if section <= 0 then
		if section == 0 then
			E.escape(p.data, zone, g.luck, g.species, g.rarity)
			p.send("toast", "Escaped! DNA secured • Open Clone")
		end
		Hunt.clear(p)
		return
	end
	local t = now - g.released
	if t > 25 + Layout.depth / 16 then
		Hunt.clear(p)
		return
	end
	if t < (p.data.event == "Sleeping Giants" and 2 or C.chaseDelay) then
		return
	end
	g.model:SetAttribute("Pose", "Run")
	local speed = C.chaseSpeed(zone, g.intensity, C.speed(p.data), t)
	if offset.Magnitude <= 6 + speed * dt then
		Hunt.clear(p)
		ragdoll(p, root)
		p.send("toast", "Caught! Carried DNA lost")
		return
	end
	place(g, g.pos + offset.Unit * math.min(offset.Magnitude, speed * dt), offset.Unit)
end
return Hunt
