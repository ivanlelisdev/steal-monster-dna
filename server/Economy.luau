local C = if game then require(game.ReplicatedStorage.Shared.Config) else require("../shared/Config")
local E = {}
function E.defaults()
	return {
		version = 1,
		money = 100,
		speed = 20,
		tier = 1,
		slots = 3,
		chambers = 1,
		jobs = {},
		pets = {},
		dna = {},
		seen = {},
		trails = {},
		trail = 0,
		slow = false,
		daily = 0,
		rebirths = 0,
		luckLevel = 0,
		rate = 0,
		event = "",
		eventEnd = 0,
		completed = {},
		tutorial = 1,
		serial = 0,
		achievements = {},
		passes = {},
	}
end
function E.rate(d)
	local total = 0
	for _, p in d.pets do
		if p.equipped then
			total += C.income(p)
		end
	end
	return math.floor(
		total * (1 + d.rebirths * 0.5) * (d.event == "Golden Rush" and 2 or 1) * (d.passes["3"] and 1.25 or 1)
	)
end
function E.load(old, now)
	local d = E.defaults()
	if old then
		assert((old.version or 0) <= d.version, "Profile needs a newer server")
		for k, v in old do
			if k ~= "version" and k ~= "zone" then
				d[k] = v
			end
		end
	end
	d.event = ""
	d.eventEnd = 0
	d.rate = E.rate(d)
	local away = math.max(0, now - (d.saved or now))
	local offline = math.floor(math.min(away, C.offlineCap) * C.offlineShare * d.rate)
	d.saved = now
	d.money += offline
	return d, offline, away
end
local function uid(d)
	d.serial += 1
	return d.serial
end
function E.escape(d, zone, percent)
	table.insert(d.dna, { uid = uid(d), zone = zone, percent = percent })
	if d.tutorial > 0 then
		d.tutorial = 4
	end
end
local function find(list, key)
	for i, p in list do
		if p.uid == key then
			return p, i
		end
	end
end
local function active(d)
	local n = 0
	for _, p in d.pets do
		if p.equipped then
			n += 1
		end
	end
	return n
end
local function add(d, id, mutation, size, stage, send, source)
	local p = {
		uid = uid(d),
		id = id,
		stage = stage,
		mutation = mutation,
		size = size,
		locked = false,
		favorite = false,
		equipped = active(d) < d.slots,
	}
	table.insert(d.pets, p)
	local key = tostring(id)
	send("reveal", p, not d.seen[key], source)
	d.seen[key] = true
	local zone = C.creatures[id].zone
	if d.completed[tostring(zone)] then
		return
	end
	for i = zone * 6 - 5, zone * 6 do
		if not d.seen[tostring(i)] then
			return
		end
	end
	d.completed[tostring(zone)] = true
	local bonus = C.indexBonus(zone)
	d.money += bonus
	send("toast", C.zones[zone].name .. " complete! +$" .. bonus)
end
function E.roll(zone, percent, level)
	local weights, total = C.cloneWeights(percent, level)
	local roll = math.random() * total
	for i, w in weights do
		roll -= w
		if roll <= 0 then
			return (zone - 1) * 6 + i
		end
	end
	return zone * 6
end
function E.tick(d, now, send)
	local changed = false
	for i = #d.jobs, 1, -1 do
		local j = d.jobs[i]
		if now >= j.finish then
			table.remove(d.jobs, i)
			local m = 1
			if math.random() < C.reward(j.zone, j.percent) * (d.event == "Mutation Storm" and 2 or 1) then
				m = 2 + math.floor(math.random() ^ 3 * 9)
			end
			local id = E.roll(j.zone, j.percent, j.luckLevel)
			local c = C.creatures[id]
			add(d, id, m, math.random(math.round(c.minSize * 100), math.round(c.maxSize * 100)) / 100, 1, send, "clone")
			if d.tutorial == 5 then
				d.tutorial = 0
			end
			changed = true
		end
	end
	d.rate = E.rate(d)
	d.money += d.rate
	for i, n in { 5, 15, 30 } do
		if not d.achievements[tostring(i)] then
			local count = 0
			for _ in d.seen do
				count += 1
			end
			if count < n then
				break
			end
			d.achievements[tostring(i)] = true
			d.money += n * 500
			send("toast", n .. " discoveries! +$" .. n * 500)
		end
	end
	return changed
end
local function pay(d, price)
	if not price then
		return "Already at maximum"
	end
	if d.money < price then
		return "Need $" .. math.ceil(price - d.money) .. " more"
	end
	d.money -= price
end
local function consume(d, cmd, keys, send)
	if type(keys) ~= "table" or #keys < 1 or #keys > C.maxPets then
		return "Select creatures first"
	end
	local chosen, list = {}, {}
	for i = 1, #keys do
		local p = find(d.pets, keys[i])
		if not p or p.locked or p.favorite or chosen[p] then
			return "Select distinct, unprotected creatures"
		end
		chosen[p] = true
		table.insert(list, p)
	end
	local a, b = list[1], list[2]
	local result
	if cmd == "fusion" then
		if #list ~= 3 or a.stage >= #C.stages then
			return "Select three matching creatures"
		end
		for _, p in list do
			if p.id ~= a.id or p.stage ~= a.stage or p.mutation ~= a.mutation then
				return "Match species, mutation and stage"
			end
		end
	elseif cmd == "hybrid" then
		if #list == 2 then
			for _, r in C.recipes do
				if (a.id == r.a and b.id == r.b) or (a.id == r.b and b.id == r.a) then
					result = r.result
					break
				end
			end
		end
		if not result then
			return "Incompatible genes"
		end
	end
	for i = #d.pets, 1, -1 do
		if chosen[d.pets[i]] then
			table.remove(d.pets, i)
		end
	end
	if cmd == "sell" then
		local amount = 0
		for _, p in list do
			amount += C.sell(p)
		end
		d.money += amount
		send("toast", "Sold for $" .. amount)
	elseif result then
		add(d, result, math.max(a.mutation, b.mutation), 1, 1, send)
	else
		add(d, a.id, a.mutation, a.size, a.stage + 1, send)
	end
end
function E.action(d, cmd, arg, now, send)
	if cmd == "luck" then
		if not table.find(C.luckBundles, arg) then return "Invalid upgrade" end
		local count, price = C.luckQuote(d.luckLevel, d.money, arg)
		if d.luckLevel >= C.luckCap then return "Luck maxed" end
		if count == 0 then return "Not enough cash" end
		if arg ~= "Max" and count ~= arg then return "Exceeds level limit" end
		local err = pay(d, price)
		if err then return err end
		d.luckLevel += count
		send("toast", string.format("+%d levels  •  %.2fx Luck", count, 1 + d.luckLevel / 10))
	elseif cmd == "slow" then
		d.slow = not d.slow
	elseif cmd == "clone" then
		local sample, i = find(d.dna, arg)
		if not sample then
			return "Select DNA"
		end
		if #d.jobs >= d.chambers then
			return "Chambers busy"
		end
		if #d.pets + #d.jobs >= C.maxPets then
			return "Creature inventory full"
		end
		table.remove(d.dna, i)
		table.insert(
			d.jobs,
			{
				zone = sample.zone,
				percent = sample.percent,
				luckLevel = d.luckLevel,
				finish = now + (d.passes["5"] and C.duration / 2 or C.duration),
			}
		)
		if d.tutorial > 0 then
			d.tutorial = 5
		end
	elseif cmd == "best" or cmd == "unequip" then
		if cmd == "best" then
			table.sort(d.pets, function(a, b)
				return C.income(a) > C.income(b)
			end)
		end
		for i, p in d.pets do
			p.equipped = cmd == "best" and i <= d.slots
		end
	elseif cmd == "equip" or cmd == "lock" or cmd == "favorite" then
		local p = find(d.pets, arg)
		if not p then
			return "Select a creature"
		end
		local key = ({ equip = "equipped", lock = "locked", favorite = "favorite" })[cmd]
		if key == "equipped" and not p.equipped and active(d) >= d.slots then
			return "All slots occupied"
		end
		p[key] = not p[key]
	elseif cmd == "sell" or cmd == "fusion" or cmd == "hybrid" then
		return consume(d, cmd, arg, send)
	elseif cmd == "daily" then
		local day = math.floor(now / 86400)
		if d.daily >= day then
			return "Already claimed today"
		end
		d.dailyStep = (d.dailyStep or (d.daily > 0 and 1 or 0)) % 7 + 1
		d.daily = day
		d.money += C.daily
		send("toast", "Daily bonus +$" .. C.daily)
	elseif cmd == "rebirth" then
		local err = pay(d, C.rebirthCost(d.rebirths))
		if err then
			return err
		end
		d.rebirths += 1
		d.money = 0
		d.speed = 20
		d.tier = 1
	elseif cmd == "trail" then
		if arg ~= 0 then
			local trail = C.trails[arg]
			if not trail then
				return "Unknown trail"
			end
			if not d.trails[tostring(arg)] then
				local err = pay(d, trail.price)
				if err then
					return err
				end
				d.trails[tostring(arg)] = true
			end
		end
		d.trail = arg
	elseif cmd == "treadmill" or cmd == "slot" or cmd == "chamber" then
		local key = ({ treadmill = "tier", slot = "slots", chamber = "chambers" })[cmd]
		local nextLevel = d[key] + 1
		local item = ({ treadmill = C.treadmill, slot = C.slots, chamber = C.chambers })[cmd][nextLevel]
		local err = pay(d, if type(item) == "table" then item.price else item)
		if err then
			return err
		end
		d[key] = nextLevel
		send("toast", cmd .. " upgraded!")
	else
		return "Unknown action"
	end
end
return E
