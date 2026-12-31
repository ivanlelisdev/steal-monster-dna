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
		variants = {},
		trails = {},
		trail = 0,
		slow = false,
		daily = 0,
		rebirths = 0,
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
	-- Older saves recorded species only. Backfill exact pairs from owned pets.
	for _,pet in d.pets do
		d.variants[pet.id .. ":" .. pet.mutation] = true
	end
	d.tutorial = 0
	if not old then
		d.rookie = 1
		d.firstHunt = true
	end
	-- Old profiles stored only the level. Replay the original rounded price curve once.
	if d.luckLevel then
		for i = 0, math.min(d.luckLevel, 330) - 1 do
			d.money += math.round(5000 * 1.08 ^ i)
		end
		d.luckLevel = nil
	end
	-- Old specimens had a species attached before cloning.
	for _, list in {d.dna, d.jobs} do
		for _, sample in list do sample.species = nil end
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
function E.escape(d, zone, value, rarity, closeCall)
	local sample = { uid = uid(d), zone = zone, closeCall = closeCall or nil }
	if rarity then
		sample.rarity, sample.luck, sample.clover = rarity, value, true
	else
		sample.percent = value
	end
	if d.firstHunt and zone == 1 and rarity then
		sample.rarity = math.max(3, rarity)
		sample.rookie = true
		d.firstHunt = nil
		if d.rookie == 6 then d.rookie = 9 end
	end
	table.insert(d.dna, sample)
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
local function add(d, id, mutation, size, stage, send, source, rarity, candidates)
	local p = {
		uid = uid(d),
		id = id,
		stage = stage,
		rarity = rarity,
		mutation = mutation,
		size = size,
		locked = false,
		favorite = false,
		equipped = active(d) < d.slots,
	}
	table.insert(d.pets, p)
	local key = tostring(id)
	local pair = id .. ":" .. mutation
	local first = not d.variants[pair]
	d.variants[pair] = true
	if source ~= "starter" then send("reveal", p, first, source, candidates) end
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
	send("toast", C.zones[zone].name .. " complete! +$" .. C.num(bonus))
end
function E.roll(zone, percent, level, exclude, candidates, seen)
	local weights, total = C.cloneWeights(percent, zone)
	if exclude then
		-- First Grasslands clone guarantees a new species, Rare+ or Epic+.
		local floor = percent >= C.levels[4] and 4 or 3
		for i,w in weights do
			if i < floor or i == exclude then
				total -= w
				weights[i] = 0
			end
		end
	end
	-- Honor previously queued clones under their original paid odds.
	if level ~= nil then
		total = 0
		for i, w in C.weights do
			weights[i] = w * (1 + (percent - 25) / 200) ^ (i - 1) * (i >= 5 and 1 + level / 10 or 1)
			total += weights[i]
		end
	end
	if seen then
		local remaining = 0
		for i, w in weights do
			if not seen[tostring((zone-1)*6+i)] then remaining += w end
		end
		-- Keep the original pool if every eligible species is already discovered.
		if remaining > 0 then
			total = remaining
			for i in weights do
				if seen[tostring((zone-1)*6+i)] then weights[i] = 0 end
			end
		end
	end
	if candidates then
		for i,w in weights do
			if w>0 then table.insert(candidates,(zone-1)*6+i) end
		end
	end
	local roll = math.random() * total
	for i, w in weights do
		roll -= w
		if w > 0 and roll <= 0 then
			return (zone - 1) * 6 + i
		end
	end
	return zone * 6
end
function E.tick(d, now, send, finishOnly)
	local changed = false
	-- Resolve overdue tubes by finish time, breaking ties by insertion order.
	while #d.jobs > 0 do
		local first = 1
		for i, job in d.jobs do
			if job.finish < d.jobs[first].finish then first = i end
		end
		if d.jobs[first].finish > now then break end
		local j = table.remove(d.jobs, first)
		local seen = d.rookieClones == 1 and d.seen
		local guarantee = d.rookieClones == 2 and not d.rookieMutated
		local storm = d.event == "Mutation Storm" and 2 or 1
		local candidates = {}
		local id, m = nil, 1
		if j.rarity then
			local rank = math.clamp(j.rarity - j.zone + 1, 1, #C.levels)
			id = E.roll(j.zone, C.levels[rank], nil, j.exclude, candidates, seen)
			m = C.rollVariant(j.luck, math.random(), not j.clover, storm, guarantee)
		else
			-- Existing bottled DNA and queued jobs keep their legacy odds.
			if math.random() < C.reward(j.zone, j.percent) * storm or guarantee then
				m = 2 + math.floor(math.random() ^ 3 * 9)
			end
			id = E.roll(j.zone, j.percent, j.luckLevel, nil, candidates, seen)
		end
		local c = C.creatures[id]
		local size = math.random(math.round(c.minSize * 100), math.round(c.maxSize * 100)) / 100
		add(d, id, m, size, 1, send, "clone", j.rarity, candidates)
		if d.rookieClones and d.rookieClones < 3 then
			d.rookieClones += 1
			if m ~= 1 then d.rookieMutated = true end
		end
		if d.tutorial == 5 then
			d.tutorial = 0
		end
		changed = true
	end
	d.rate = E.rate(d)
	if not finishOnly then d.money += d.rate end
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
			send("toast", n .. " discoveries! +$" .. C.num(n * 500))
		end
	end
	return changed
end
local function pay(d, price)
	if not price then
		return "Already at maximum"
	end
	if d.money < price then
		return "Need $" .. C.num(math.ceil(price - d.money)) .. " more"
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
			if C.petRarity(p) ~= C.petRarity(a) or p.id ~= a.id or p.stage ~= a.stage or p.mutation ~= a.mutation then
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
		send("toast", "Sold for $" .. C.num(amount))
	elseif result then
		local inherited = C.mutations[a.mutation].mult > C.mutations[b.mutation].mult and a or b
		add(d, result, inherited.mutation, 1, 1, send)
	else
		add(d, a.id, a.mutation, a.size, a.stage + 1, send, nil, a.rarity)
	end
end
function E.action(d, cmd, arg, now, send)
	if cmd == "Graphics" or cmd == "Environment" then
		if arg ~= 1 and arg ~= 2 and arg ~= 3 then return "Invalid quality" end
		d[cmd] = arg
		return
	end
	if cmd == "starter" or cmd == "skipStarter" then
		if d.rookie ~= 1 or (arg ~= 1 and arg ~= 3 and arg ~= 4) then return "Choose a starter" end
		d.starter = arg
		d.rookieClones = 0
		d.daily = math.floor(now / 86400)
		d.dailyStep = 1
		d.money += C.daily
		d.rookie = if cmd == "starter" then 4 else 0
		add(d, arg, 1, 1, 1, send, "starter", 1)
		return
	elseif cmd == "skipGuide" and d.rookie and d.rookie > 1 then
		d.rookie = 0
		return
	elseif cmd == "collection" and d.rookie == 10 then
		d.rookie = 0
		d.graduated = true
		return
	end
	if d.rookie and d.rookie > 0 and not (
		(d.rookie == 4 and cmd == "treadmill") or (d.rookie == 9 and cmd == "clone")
	) then return "Follow the highlighted step or skip training" end
	if cmd == "slow" then
		d.slow = not d.slow
	elseif cmd == "clone" or cmd == "instant" then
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
		if d.rookie == 9 and not sample.rookie then return "Select your first specimen" end
		if cmd == "instant" then
			if sample.rookie or (d.credits or 0) < 1 then return "No instant clone credit" end
			d.credits -= 1
		end
		local instant = sample.rookie or cmd == "instant"
		table.remove(d.dna, i)
		table.insert(
			d.jobs,
			{
				zone = sample.zone,
				percent = sample.percent,
				rarity = sample.rarity, luck = sample.luck, clover = sample.clover,
				exclude = sample.rookie and d.starter or nil,
				finish = instant and now or now + (d.passes["5"] and C.duration / 2 or C.duration) / (sample.closeCall and 1.1 or 1),
			}
		)
		if instant then
			if d.rookie == 9 then d.rookie = 10 end
			E.tick(d, now, send, true)
		elseif d.tutorial > 0 then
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
		if d.rookie == 4 then d.rookie = if C.speed(d) >= C.zones[1].recommendedSpeed then 6 else 5 end
		send("toast", cmd .. " upgraded!")
	else
		return "Unknown action"
	end
end
return E
