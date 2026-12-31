local Shared = game.ReplicatedStorage.Shared
local C = require(Shared.Config)
local Layout = require(Shared.Layout)
local Models = require(Shared.Models)
local E = require(script.Parent.Economy)
local Hunt = {}
local Cycle = require(Shared.FieldCycle)
local catchRadius = 6
local function place(g, pos, dir)
	g.pos = pos
	g.model:PivotTo(CFrame.lookAt(pos, pos + dir))
end
local function guardian(zone)
	local model = Models.make(30 + zone, 1)
	model:ScaleTo(if zone == 4 or zone == 5 then 6.8 else 3.4)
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
local function rollRank()
	local roll = rng:NextNumber(0, 100)
	for i, threshold in C.rankThresholds do
		if roll <= threshold then return i end
	end
	return 6
end
function Hunt.stock(p, day)
	local field = p.data.field
	if not field or field.day ~= day then
		field = {day = day, ranks = {}, names = {}, seed = rng:NextInteger(1, 1000000000)}
		for zone in Layout.centers do
			local ranks = {1, 2, 3, 4, 5, 6}
			for i = 1, Cycle.slots do
				local rank = if rng:NextInteger(1, Cycle.slots + 1 - i) <= #ranks
					then table.remove(ranks, rng:NextInteger(1, #ranks)) else rollRank()
				table.insert(field.ranks, C.specimenRarity(zone + rank - 1))
				table.insert(field.names, rng:NextInteger(1, 3))
			end
		end
		p.data.field = field
		p.dirty = true
		p.stockSent = false
	end
	if p.ready and not p.stockSent then
		p.send("stock", field.ranks, field.names, titles)
		p.stockSent = true
	end
	return field
end

function Hunt.build()
	for zone in Layout.centers do
		for i = 1, Cycle.slots do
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
			local slot = (zone - 1) * Cycle.slots + i
			part:SetAttribute("Slot", slot)
			specimens[part] = {part = part, zone = zone, slot = slot}
			part:AddTag("Specimen")
			part.Parent = workspace
		end
	end
end
function Hunt.personal(p, leaving)
	local d = p.data
	if leaving or d.rookie ~= 6 then
		if p.personal then
			specimens[p.personal] = nil
			p.personal:Destroy()
			p.personal = nil
		end
		return
	end
	if p.personal then return end
	local part = Instance.new("Part")
	part.Name = "ResearchPod"
	part.Size = Vector3.one * 5
	part.Position = Vector3.new(0, 2.5, -68)
	part.Anchored, part.Transparency = true, 1
	part.CanCollide, part.CanTouch = false, false
	part:SetAttribute("Researcher", p.player.UserId)
	part:SetAttribute("Zone", 1)
	part:SetAttribute("Kind", 2)
	part:SetAttribute("Title", "DNA Pod")
	d.podRank = d.podRank or math.max(3, C.specimenRarity(rollRank()))
	d.podSeed = d.podSeed or math.min(.999999, rng:NextNumber())
	part:SetAttribute("Rarity", d.podRank)
	part:SetAttribute("Available", true)
	specimens[part] = {part = part, zone = 1, owner = p, seed = d.podSeed}
	p.personal = part
	part:AddTag("Specimen")
	part.Parent = workspace
end

function Hunt.clear(p)
	local g = p.guardian
	if not g then
		return
	end
	p.guardian = nil
	if g.node then
		if g.node.owner then g.node.part:SetAttribute("Collecting", false) end
	else
		g.model:Destroy()
		if p.personal then p.personal:SetAttribute("Available", true) end
	end
	if p.data.tutorial == 3 then
		p.data.tutorial = 2
	end
	p.send("clear")
	p.dirty = true
end

function Hunt.start(p, root, now, part)
	local node = specimens[part]
	if node and node.owner and node.owner ~= p then return end
	if p.data.rookie and p.data.rookie > 0 and (p.data.rookie ~= 6 or part ~= p.personal) then return end
	local closed, day = Cycle.phase(now)
	if closed or p.guardian or not node or Layout.zone(root.Position) ~= node.zone
		or (root.Position - part.Position).Magnitude > C.range + 1 then return end
	if node.slot then
		local field = Hunt.stock(p, day)
		local rank = field.ranks[node.slot]
		if not rank or rank == 0 then return end
		node = {part = part, zone = node.zone, slot = node.slot, rank = rank,
			seed = Random.new(field.seed + node.slot):NextNumber()}
	elseif not part:GetAttribute("Available") or part:GetAttribute("Collecting") then
		return
	end
	if #p.data.dna >= C.maxDNA then
		p.send("toast", "Clone some DNA first")
		return
	end
	if node.owner then part:SetAttribute("Collecting", true) end
	p.guardian = {zone = node.zone, node = node, started = now}
	p.send("extract", part, now, node.seed, node.rank or part:GetAttribute("Rarity"))
end

local function chase(p, root, now, elapsed)
	local node = p.guardian.node
	local part = node.part
	local g = guardian(node.zone)
	g.rarity = node.rank or part:GetAttribute("Rarity")
	g.luck = C.sampleLuck(elapsed, node.seed, g.zone, g.rarity)
	g.intensity = math.min(200, elapsed * 200 / C.siphonTime)
	g.released = now
	if C.speed(p.data) >= C.zones[node.zone].recommendedSpeed then
		g.headStart = Vector3.new(root.Position.X, 0, root.Position.Z)
	end
	p.guardian = g
	-- Extend the actual approach line, including side and reverse approaches.
	local ground = Vector3.new(part.Position.X, 0, part.Position.Z)
	local delta = ground - root.Position * Vector3.new(1, 0, 1)
	if delta.Magnitude < 0.01 then
		delta = root.CFrame.LookVector * Vector3.new(1, 0, 1)
	end
	local forward = if delta.Magnitude > 0 then delta.Unit else -Vector3.zAxis
	if node.owner then
		forward = -Vector3.zAxis
		ground = root.Position * Vector3.new(1,0,1)
	end
	place(g, ground + forward * 16, -forward)
	g.model:SetAttribute("SpawnTime", now)
	show(g)
	if node.owner then
		part:SetAttribute("Available", false)
		part:SetAttribute("Collecting", false)
	else
		p.data.field.ranks[node.slot] = 0
		p.send("depleted", node.slot)
	end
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
	if Cycle.phase(now) then Hunt.clear(p) return end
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
		g = chase(p, root, now, math.min(elapsed, C.siphonTime))
	end
	local offset = pos - g.pos
	if section <= 0 then
		if section == 0 then
			E.escape(p.data, zone, g.luck, g.rarity, offset.Magnitude <= catchRadius + 5)
			p.send("secured", p.data.dna[#p.data.dna])
		end
		Hunt.clear(p)
		return
	end
	local t = now - g.released
	if t > 25 + Layout.depth / 16 then
		Hunt.clear(p)
		return
	end
	local hit = C.guardianHit[zone]
	if t < hit or (p.data.event == "Sleeping Giants" and t < 2) then return end
	local protected = t < C.catchGrace
	-- Allow a late start once. Stopping again cannot reset the grace period.
	if g.headStart then
		if not g.accelerating and (pos - g.headStart).Magnitude >= 2 and t <= 3.1 then
			g.accelerating = t
		end
		if g.accelerating then
			-- WalkSpeed is a target. Give a late runner time to reach the guardian's peak.
			local velocity = root.AssemblyLinearVelocity * Vector3.new(1, 0, 1)
			if t - g.accelerating >= C.catchGrace or velocity.Magnitude >= C.zones[zone].peakStuds then
				g.headStart = nil
			end
		elseif t >= 3 then
			g.headStart = nil
		end
		protected = protected or g.headStart ~= nil
	end
	g.model:SetAttribute("Pose", "Run")
	local speed = C.chaseSpeed(zone, g.intensity, C.speed(p.data), t)
	if p.personal and (p.data.retries or 0) >= 2 then speed *= 0.65 end
	-- Track moving runners during grace without entering catch range.
	if protected then
		local approach = if zone == 1 then 5 / (C.catchGrace - hit) else speed
		local step = math.min(approach * dt, offset.Magnitude - 11)
		if step > 0 then place(g, g.pos + offset.Unit * step, offset.Unit) end
		return
	end
	if offset.Magnitude <= catchRadius + speed * dt then
		Hunt.clear(p)
		if p.personal then
			p.data.retries = (p.data.retries or 0) + 1
			p.send("toast", "Try again! Your marked DNA is ready.")
			return
		end
		ragdoll(p, root)
		p.send("toast", "Caught! Carried DNA lost")
		return
	end
	place(g, g.pos + offset.Unit * math.min(offset.Magnitude, speed * dt), offset.Unit)
end
return Hunt
