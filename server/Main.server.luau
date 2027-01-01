local Players = game:GetService("Players")
local Market = game:GetService("MarketplaceService")
local Rep = game.ReplicatedStorage
local Action = Rep.Action
local C = require(Rep.Shared.Config)
local Layout = require(Rep.Shared.Layout)
local World = require(script.Parent.World)
local Hunt = require(script.Parent.Hunt)
local Cycle = require(Rep.Shared.FieldCycle)
local Profiles = require(script.Parent.Profiles)
local E = require(script.Parent.Economy)
local sessions, plots, waiting = {}, {}, {}
local closing = false
local pending = 0
local function rootOf(player)
	local character = player.Character
	local hum = character and character:FindFirstChildOfClass("Humanoid")
	if hum and hum.Health > 0 then
		return character:FindFirstChild("HumanoidRootPart"), hum
	end
end
local function dismount(p, jump)
	local root = p.training
	if not root then return end
	p.training = nil
	p.nextGain = nil
	p.waitingForExit = true
	if not root.Parent then return end
	root:SetAttribute("Training", nil)
	root.Anchored = false
	local hum = root.Parent:FindFirstChildOfClass("Humanoid")
	if hum then
		hum.AutoRotate = true
		hum.WalkSpeed = C.walkSpeed(C.speed(p.data))
		if jump and hum.Health > 0 then
			local power = hum.UseJumpPower and hum.JumpPower or math.sqrt(2 * workspace.Gravity * hum.JumpHeight)
			root.AssemblyLinearVelocity = Vector3.yAxis * power
		end
	end
end
local function move(p, position)
	dismount(p, false)
	p.waitingForExit = nil
	local root = rootOf(p.player)
	if not root then
		return
	end
	p.lastPos = position
	p.budget = 5
	root.AssemblyLinearVelocity = Vector3.zero
	root.CFrame = CFrame.new(position)
end
local function outfit(root, trail)
	root:SetAttribute("TrailId",trail)
end
local function sync(p)
	local d = p.data
	Hunt.personal(p)
	d.rate = E.rate(d)
	World.update(p.player, d)
	local stats = p.player.leaderstats
	stats.Money.Value = d.money
	stats.Speed.Value = C.speed(d)
	stats.Rebirths.Value = d.rebirths
	if p.ready then
		local _, day = Cycle.phase(workspace:GetServerTimeNow())
		Hunt.stock(p, day)
		local public = table.clone(d)
		public.field = nil
		public.receipts, public.podSeed, public.variants = nil, nil, nil
		p.send("state", public)
		if p.offline and p.offline > 0 then
			p.send("offline", p.offline, p.away)
			p.offline = nil
		end
	end
	p.dirty = false
end
local function grant(p, i)
	local d = p.data
	if d.passes[tostring(i)] then
		return
	end
	d.passes[tostring(i)] = true
	if i == 1 then
		if d.slots < C.maxSlots then d.slots += 1 end
	elseif i == 2 then
		d.chambers = math.min(3, d.chambers + 1)
	elseif i == 4 then
		d.trails["8"] = true
	end
	p.dirty = true
end
Market.PromptGamePassPurchaseFinished:Connect(function(player, id, ok)
	local p = sessions[player]
	if not p or not ok then
		return
	end
	for i, pass in C.passes do
		if pass.id > 0 and pass.id == id then
			grant(p, i)
		end
	end
end)
if C.instantProduct > 0 then
	Market.ProcessReceipt = function(receipt)
		local retry = Enum.ProductPurchaseDecision.NotProcessedYet
		local player = Players:GetPlayerByUserId(receipt.PlayerId)
		local p = player and sessions[player]
		if receipt.ProductId ~= C.instantProduct or not p or p.closed or p.processing then return retry end
		p.processing = true
		local d = p.data
		d.receipts = d.receipts or {}
		if not d.receipts[receipt.PurchaseId] then
			d.receipts[receipt.PurchaseId] = true
			d.credits = (d.credits or 0) + 1
		end
		local saved = Profiles.save(p, false)
		p.processing = nil
		p.pendingCredit = not saved
		if not saved then return retry end
		p.dirty = true
		return Enum.ProductPurchaseDecision.PurchaseGranted
	end
end
local function leave(player)
	local p = sessions[player]
	waiting[player] = nil
	if not p then
		return
	end
	sessions[player] = nil
	plots[p.index] = nil
	Hunt.clear(p)
	Hunt.personal(p, true)
	World.remove(player)
	pending += 1
	Profiles.save(p, true)
	pending -= 1
end
local function join(player)
	if closing or waiting[player] ~= nil or sessions[player] then
		return
	end
	waiting[player] = false
	pending += 1
	local p, offline = Profiles.open(player)
	if not p then
		player:Kick("Your lab could not load safely. Please reconnect in a few minutes.")
		pending -= 1
		return
	end
	if closing or player.Parent ~= Players then
		Profiles.save(p, true)
		pending -= 1
		return
	end
	pending -= 1
	p.player = player
	p.index = 1
	p.tokens = 12
	p.ready = waiting[player]
	p.offline = offline
	p.send = function(...)
		Action:FireClient(player, ...)
	end
	while plots[p.index] do
		p.index += 1
	end
	plots[p.index] = true
	local stats = Instance.new("Folder")
	stats.Name = "leaderstats"
	for _, name in { "Money", "Speed", "Rebirths" } do
		local v = Instance.new(name == "Rebirths" and "IntValue" or "NumberValue")
		v.Name = name
		v.Parent = stats
	end
	stats.Parent = player
	World.base(player, p.index)
	player:SetAttribute("LabSpawn", World.spawn(player))
	player:SetAttribute("LabBelt", World.belt(player))
	sessions[player] = p
	local function spawnAtLab(char)
		local root = char:WaitForChild("HumanoidRootPart", 10)
		if root and player.Character == char and sessions[player] == p then
			Hunt.clear(p)
			move(p, World.spawn(player))
			outfit(root, p.data.trail)
		end
	end
	player.CharacterAdded:Connect(spawnAtLab)
	if player.Character then
		task.spawn(spawnAtLab, player.Character)
	end
	sync(p)
	for i, pass in C.passes do
		if pass.id > 0 then
			local ok, owns = pcall(Market.UserOwnsGamePassAsync, Market, player.UserId, pass.id)
			if ok and owns then
				grant(p, i)
			end
		end
	end
end
World.build(function(player, menu, tier)
	local p = sessions[player]
	if p and p.ready and not p.guardian then
		if p.data.rookie and p.data.rookie > 0 and (menu ~= "treadmill" or p.data.rookie ~= 4) then return end
		local current = ({ treadmill = p.data.tier, slot = p.data.slots, chamber = p.data.chambers })[menu]
		if current then
			if p.stunned or tier ~= current or p.tokens < 1 or not rootOf(player) then return end
			p.tokens -= 1
			local upgrading = p.data.rookie == 4
			local err = E.action(p.data, menu, nil, os.time(), p.send)
			if upgrading and p.data.rookie == 6 and p.training then move(p, World.spawn(player)) end
			if err then
				p.send("toast", err)
			else
				p.dirty = true
			end
			return
		end
		p.send("open", menu)
	end
end)
Hunt.build()
local gate = Instance.new("Part")
gate.Name = "GrasslandsGate"
gate.Size = Vector3.new(Layout.width, 60, 1)
gate.Position = Vector3.new(0, 29, -0.5)
gate.Anchored, gate.CanTouch, gate.CastShadow = true, false, false
gate.Material = Enum.Material.SmoothPlastic
gate.Color = Color3.new(1, 1, 1)
local function setGate(closed)
	gate.CanCollide, gate.CanQuery = closed, closed
	gate.Transparency = if closed then 0.82 else 1
	gate:SetAttribute("Closed", closed)
end
setGate(Cycle.phase(workspace:GetServerTimeNow()))
gate.Parent = workspace
Action.OnServerEvent:Connect(function(player, cmd, arg)
	local p = sessions[player]
	if not p then
		if cmd == "ready" and waiting[player] ~= nil then
			waiting[player] = true
		end
		return
	end
	if type(cmd) ~= "string" or cmd == "slot" or cmd == "chamber" or cmd == "treadmill" or p.tokens < 1 or p.stunned then
		return
	end
	p.tokens -= 1
	if cmd == "ready" then
		p.ready = true
		p.stockSent = false
		p.dirty = true
		return
	end
	local root = rootOf(player)
	if not root then
		return
	end
	if cmd == "instant" and (p.processing or p.pendingCredit) then return end
	if cmd == "skipGuide" and p.data.rookie == 6 then Hunt.clear(p) end
	if cmd == "jumpOff" then
		dismount(p, true)
		return
	end
	if p.guardian and cmd ~= "Graphics" and cmd ~= "Environment" then
		return
	end
	if cmd == "studioBoost" then
		if not game:GetService("RunService"):IsStudio() then
			return
		end
		if arg == "speed" then
			p.data.slow = false
			p.data.speed += 25
		elseif arg == "money" then
			p.data.money += 10000000
		else
			return
		end
		p.dirty = true
		return
	end
	if cmd == "start" then
		Hunt.start(p, root, workspace:GetServerTimeNow(), arg)
		return
	end
	if cmd == "train" and p.data.rookie and p.data.rookie > 0 and p.data.rookie ~= 5 then return end
	if cmd == "train" and (p.training or p.waitingForExit) then return end
	if cmd == "home" or cmd == "train" then
		move(p, if cmd == "home" then World.spawn(player) else World.belt(player))
		return
	end
	local err = E.action(p.data, cmd, arg, workspace:GetServerTimeNow(), p.send)
	if err then
		p.send("toast", err)
		return
	end
	if cmd == "trail" then
		outfit(root, p.data.trail)
	end
	if cmd == "rebirth" then
		move(p, World.spawn(player))
	end
	p.dirty = true
end)
Players.PlayerRemoving:Connect(leave)
Players.PlayerAdded:Connect(join)
for _, player in Players:GetPlayers() do
	task.spawn(join, player)
end
game:BindToClose(function()
	closing = true
	for player in sessions do
		task.spawn(leave, player)
	end
	while pending > 0 do
		task.wait(0.1)
	end
end)
local function step(player, p, dt, now, tickDue)
	local root, hum = rootOf(player)
	if p.training and (p.training ~= root or not root.Anchored or not root:GetAttribute("Training")
		or not World.training(player, true)) then
		dismount(p, false)
	end
	local d = p.data
	p.tokens = math.min(12, p.tokens + dt * 8)
	if root then
		local speed = C.walkSpeed(C.speed(d))
		hum.WalkSpeed = p.training and 0 or speed
		local pos = root.Position
		local z = Layout.zone(pos)
		local delta = (pos - (p.lastPos or pos)) * Vector3.new(1, 0, 1)
		p.budget = math.min(12 + speed * 0.35, (p.budget or 10) + dt * speed * 1.22) - delta.Magnitude
		p.lastPos = pos
		if gate.CanCollide and (z > 0 or p.guardian) then
			local carrying = p.guardian and not p.guardian.node
			Hunt.clear(p)
			move(p, World.spawn(player))
			p.send("toast", carrying and "Nightfall! Carried DNA lost" or "Nightfall! Returned to base")
		elseif z < 0 or pos.Y < -12 or pos.Y > 50 or (p.budget < 0 and not p.stunned) then
			Hunt.clear(p)
			move(p, World.spawn(player))
		else
			Hunt.step(p, root, now, dt)
			if p.waitingForExit and not World.training(player, true) then
				p.waitingForExit = nil
			end
			if not p.training and not p.waitingForExit and not p.stunned and not p.guardian
				and World.training(player) and hum.Health > 0 then
				local height = root.Size.Y / 2 + (hum.HipHeight > 0 and hum.HipHeight or 2)
				move(p, World.belt(player) + Vector3.yAxis * (height - 3.15))
				p.training = root
				p.nextGain = now + 1
				root.Anchored = true
				hum.AutoRotate = false
				hum.WalkSpeed = 0
				root:SetAttribute("Training", true)
			end
		end
	else
		Hunt.clear(p)
	end
	if p.training and now >= p.nextGain then
		p.nextGain = math.max(now, p.nextGain + 1)
		local gain = C.treadmill[d.tier].gain
		local before = C.speed(d)
		d.speed += gain
		p.dirty = true
		for i = #C.zones, 1, -1 do
			local zone = C.zones[i]
			if before < zone.recommendedSpeed and C.speed(d) >= zone.recommendedSpeed then
				p.send("toast", zone.name .. " • " .. C.num(zone.recommendedSpeed) .. " Speed reached!")
				break
			end
		end
		p.send("gain", gain)
		if d.rookie == 5 and C.speed(d) >= C.zones[1].recommendedSpeed then
			d.rookie = 6
			move(p, World.spawn(player))
		end
		if d.tutorial == 1 then
			d.tutorial = 2
		end
	end
	if tickDue then
		local time = os.time()
		local elapsed = time % C.eventPeriod
		local previousEvent = d.event
		d.event = if elapsed < C.eventDuration then C.events[math.floor(time / C.eventPeriod) % #C.events + 1] else ""
		d.eventEnd = time - elapsed + (d.event == "" and C.eventPeriod or C.eventDuration)
		local hatched = E.tick(d, now, p.send)
		if hatched or previousEvent ~= d.event or not p.sentTimer then
			p.dirty = true
			p.sentTimer = true
		elseif not p.dirty then
			if #d.jobs > 0 then
				World.update(player, d)
			end
			if d.rate > 0 then
				player.leaderstats.Money.Value = d.money
				if p.ready then
					p.send("balance", d.money)
				end
			end
		end
		-- Only persistent profiles hold a DataStore lease.
		if p.last then
			if time - p.last > C.lease - 25 then
				player:Kick("Save unavailable. Reconnect to protect your lab.")
				return
			end
			if time - p.last >= C.autosave and not p.saving and time >= (p.nextSave or 0) then
				p.nextSave = time + 15
				task.spawn(Profiles.save, p, false)
			end
		end
	elseif #d.jobs > 0 then
		for _, job in d.jobs do
			if job.finish <= now then
				if E.tick(d, now, p.send, true) then p.dirty = true end
				break
			end
		end
	end
	if p.dirty then
		sync(p)
	end
end
local last = workspace:GetServerTimeNow()
local second = math.floor(last)
game:GetService("RunService").Heartbeat:Connect(function()
	local now = workspace:GetServerTimeNow()
	local closed, day = Cycle.phase(now)
	local changed = gate.CanCollide ~= closed
	if changed then setGate(closed) end
	local due = changed or now-last >= .08
	for player, p in sessions do
		if changed and closed then Hunt.stock(p, day) end
		-- Wake the normal validated step early on belt contact, without duplicating income ticks.
		if due or (not p.training and not p.waitingForExit and not p.guardian and not p.stunned and World.training(player)) then
			local elapsed = now - (p.lastStep or last)
			p.lastStep = now
			local ok, err = pcall(step, player, p, elapsed, now, due and math.floor(now) > second)
			if not ok then warn(err) end
		end
	end
	if due then
		second = math.floor(now)
		last = now
	end
end)
