local C = require("../shared/Config")
local E = require("../server/Economy")
local L = require("../shared/Layout")
assert(L.zone({ X = 184, Z = 148 }) == 0 and L.zone({ X = -184, Z = 248 }) == 0)
assert(L.zone({ X = 201, Z = 100 }) == -1)
local parts = require("../shared/Parts")
local serde = require("@lune/serde")
local now = 1800000000
math.randomseed(42)
local function send() end
local d = E.defaults()
local function doIt(cmd, arg)
	local err = E.action(d, cmd, arg, now, send)
	assert(not err, err)
end
local function reject(cmd, arg)
	local before = serde.encode("json", d)
	assert(E.action(d, cmd, arg, now, send))
	assert(serde.encode("json", d) == before, cmd .. " modified state")
end
do
	doIt("Environment", 1)
	doIt("Graphics", 2)
	reject("Environment", 0)
	reject("Graphics", 1.5)
	local restored = E.load(d, now)
	assert(restored.Environment == 1 and restored.Graphics == 2)
	local old = E.load({ money = 100, luckLevel = 5 }, now)
	assert(old.money == 29433 and old.luckLevel == nil)
	assert(E.load(old, now).money == old.money)
	reject("luck", 1)
	for zone, top in {5, 3, 1.5, 0.5, 0.1} do
		for quality = 25, 200 do
			local w = C.cloneWeights(quality, zone)
			local sum = 0
			for _, v in w do assert(v >= 0) sum += v end
			assert(math.abs(sum - 100) < 1e-8)
			if quality >= 100 then assert(w[1] == 0 and w[2] == 0) end
			if quality == 200 then assert(w[6] == top) end
		end
	end
	assert(C.samplePercent(-1) == 0 and C.samplePercent(0.499) == 24)
	for i = 0, 8 do
		assert(C.samplePercent(i / 2) == i * 25)
	end
	assert(C.samplePercent(4.5) == 200)
	for quality = 26, 200 do
		assert(C.cloneWeights(quality, 1)[6] > C.cloneWeights(quality - 1, 1)[6])
	end
end
assert(#parts == 46 and #C.creatures == 44)
assert(C.creatures[28].name == "Neon Bat" and C.creatures[28].zone == 5)
assert(C.creatures[44].hybrid and C.creatures[44].zone == 5 and C.creatures[44].name == "Eclipse")
assert(C.creatures[41].hybrid and C.creatures[41].zone == 5 and C.creatures[41].name == "Tectonus")
assert(C.creatures[18].name == "Icefang" and C.creatures[22].name == "Pyro Drake")
assert(C.creatures[42].hybrid and C.creatures[42].zone == 4 and C.creatures[42].name == "Frostbite")
assert(C.creatures[42].fallback == 18)
assert(C.creatures[24].name == "Blaze Rex" and C.creatures[43].fallback == 24)
assert(C.creatures[43].hybrid and C.creatures[43].zone == 4 and C.creatures[43].name == "Cryorex")
local Route = require("../skills/roblox-monster-route/scripts/Route")
for _, layout in { L, Route.new(2048, 2048, 5) } do
	for i, center in layout.centers do
		assert(center.X == 0 and layout.zone(center) == i)
		assert(layout.zone({ X = 0, Z = -(i - 1) * layout.span - 0.1 }) == i)
		assert(layout.zone({ X = 0, Z = -(i - 1) * layout.span + 0.1 }) == i - 1)
	end
	assert(layout.zone({ X = 0, Z = 0 }) == 0)
	assert(layout.zone({ X = layout.width / 2 + 1, Z = -5 }) == -1)
	assert(layout.zone({ X = 0, Z = -layout.depth - 1 }) == -1)
end
for i, c in C.creatures do
	assert(#parts[c.fallback or i] > 10 and C.rarities[c.rarity] and C.zones[c.zone] and C.baseIncome(i) > 0)
end
for _, level in C.levels do
	for i, center in L.centers do
		assert(L.zone(center) == i)
		for _ = 1, 100 do
			assert(C.creatures[E.roll(i, level)].zone == i)
		end
	end
end
-- Straight sprint from each guardian's home, sampled at the server cadence.
local function escapes(zone, percent, stat, startDistance)
	local speed = C.walkSpeed(stat)
	local distance = startDistance or -L.centers[zone].Z
	local gap = 16
	local hit = C.guardianHit[zone]
	assert(hit > 0 and hit < C.catchGrace)
	for t = 0.08, distance / speed, 0.08 do
		gap += speed * 0.08
		if t >= hit and t < C.catchGrace then
			local approach = if zone == 1 then 5 / (C.catchGrace - hit) else C.chaseSpeed(zone, percent, stat, t)
			gap = math.max(11, gap - approach * .08)
		elseif t >= C.catchGrace then
			if gap <= 6 then return false end
			gap -= C.chaseSpeed(zone, percent, stat, t) * 0.08
			if gap <= 6 then return false end
		end
	end
	return true
end
assert(C.walkSpeed(16) == 16 and C.walkSpeed(20) == 20)
assert(C.walkSpeed(1e18) < 300 and C.walkSpeed(1e18) > C.walkSpeed(1e10))
for zone, biome in C.zones do
	local target = biome.recommendedSpeed
	assert(target == ({ 5e3, 100e3, 5e6, 500e6, 100e9 })[zone])
	if zone == 3 then
		for _, percent in {25, 100, 200} do
			assert(not escapes(zone, percent, 1.92e6, 240))
			assert(escapes(zone, percent, target, 360))
		end
	else
		assert(math.abs(C.walkSpeed(target) * (if zone == 1 then .8 elseif zone == 2 then .97 else .95) - biome.peakStuds) < 1e-6)
		assert(C.chaseSpeed(zone, 25, target, 1) > C.chaseSpeed(zone, 25, 20, 1))
	end
	if zone > 1 then
		local previous = C.zones[zone-1].recommendedSpeed
		assert(not escapes(zone, 200, 20))
		assert(not escapes(zone, 200, previous), biome.name)
		assert(escapes(zone, 25, previous) == (zone ~= 3), biome.name)
	end
	assert(escapes(zone, 200, biome.recommendedSpeed))
	local peak = 0
	for t = C.catchGrace, 10, 0.04 do
		peak = math.max(peak, C.chaseSpeed(zone, 200, target * 2, t))
	end
	assert(peak == biome.peakStuds)
end
do
	local runner = E.defaults()
	runner.speed = 5e15
	assert(C.speed(runner) == 5e15)
	for zone = 4, 5 do assert(escapes(zone, 200, C.speed(runner))) end
	for tier = 2, #C.treadmill do
		local price = C.treadmill[tier].price
		runner.money = price * 0.99
		assert(E.action(runner, "treadmill", nil, now, send) and runner.tier == tier - 1)
		runner.money = price
		assert(not E.action(runner, "treadmill", nil, now, send))
		assert(runner.tier == tier and runner.money == 0)
	end
	assert(E.action(runner, "treadmill", nil, now, send) and runner.tier == #C.treadmill)
end
reject("zone")
doIt("daily")
reject("daily")
local daily = E.load(d, now)
for i = 1, 7 do
	assert(not E.action(daily, "daily", nil, now + i * 86400, send))
	assert(daily.dailyStep == i % 7 + 1 and daily.money == d.money + i * C.daily)
end
assert(C.treadmill[1].gain == 200 and C.treadmill[2].gain == 1000)
assert(C.treadmill[7].gain == 2.5e6 and C.treadmill[24].gain == 500e15)
assert(#C.treadmill == 24)
assert(C.treadmill[2].price == 500 and C.treadmill[24].price == 1e18)
for i = 2, #C.treadmill do
	assert(C.treadmill[i].gain > C.treadmill[i-1].gain)
	assert(C.treadmill[i].price > C.treadmill[i-1].price)
end
d.money = C.treadmill[2].price + C.trails[1].price
doIt("treadmill")
doIt("trail", 1)
local afterPurchase = d.money
doIt("trail", 0)
assert(d.trail == 0 and d.trails["1"])
doIt("trail", 1)
assert(d.money == afterPurchase and d.trail == 1)
assert(C.speed(d) > d.speed)
doIt("slow")
assert(C.speed(d) == 16)
doIt("slow")
E.escape(d, 1, 50)
doIt("clone", 1)
reject("clone", 1)
assert(not E.tick(d, now + 7, send))
local revealed
assert(E.tick(d, now + 8, function(cmd, result, fresh, source)
	if cmd == "reveal" then
		assert(source == "clone" and fresh and not revealed)
		revealed = result
	end
end))
local pet = d.pets[1]
assert(revealed == pet)
assert(d.tutorial == 0 and pet.equipped and d.rate > 0 and d.seen[tostring(pet.id)])
local cash = d.money
E.tick(d, now + 9, send)
assert(d.money == cash + d.rate)
d.saved = now
local loaded, offline, away = E.load(serde.decode("json", serde.encode("json", d)), now + 100000)
assert(away == 100000)
assert(offline == math.floor(d.rate * C.offlineCap * C.offlineShare) and loaded.pets[1].uid == pet.uid)
assert(select(2, E.load(loaded, loaded.saved)) == 0)
assert(E.load({ version = 0, money = 55 }, now).slots == 3)
assert(not pcall(E.load, { version = 2 }, now))
doIt("lock", 2)
reject("sell", { 2 })
doIt("lock", 2)
doIt("favorite", 2)
reject("sell", { 2 })
doIt("favorite", 2)
reject("sell", { 2, 2 })
for i = 3, 4 do
	local p = table.clone(pet)
	p.uid = i
	table.insert(d.pets, p)
end
d.serial = 4
reject("fusion", { 2, 2, 4 })
doIt("lock", 4)
reject("fusion", { 2, 3, 4 })
doIt("lock", 4)
doIt("fusion", { 2, 3, 4 })
assert(#d.pets == 1 and d.pets[1].stage == 2)
doIt("sell", { 5 })
reject("sell", { 5 })
for _, recipe in C.recipes do
	d = E.defaults()
	d.serial = 2
	d.pets =
		{ { id = recipe.a, uid = 1, mutation = 2, stage = 1 }, { id = recipe.b, uid = 2, mutation = 3, stage = 1 } }
	doIt("hybrid", { 2, 1 })
	assert(d.pets[1].id == recipe.result and d.pets[1].mutation == 3)
end
for parent, result in { [22] = 42, [24] = 43, [28] = 44 } do
	local d = E.defaults()
	d.serial = 3
	d.pets = {
		{ id = 18, uid = 1, mutation = 1, stage = 1 },
		{ id = parent, uid = 2, mutation = 2, stage = 1 },
		{ id = 39, uid = 3, mutation = 1, stage = 1 },
	}
	assert(not E.action(d, "hybrid", { 1, 2 }, now, send))
	local saved = E.load(serde.decode("json", serde.encode("json", d)), now)
	assert(#saved.pets == 2 and C.creatures[saved.pets[1].id].name == "Frostwing")
	assert(saved.pets[2].id == result and saved.seen[tostring(result)] and saved.pets[2].mutation == 2)
	assert(C.income(saved.pets[2]) > 0)
end
d.money = 1e16
assert(E.load({ zone = 1, money = 42 }, now).zone == nil)
for _, zone in C.zones do
	assert(zone.price == nil)
end
reject("zone")
for i = 4, C.maxSlots do
	local title, capacity, price = C.penInfo(d.slots)
	assert(title == "PEN LVL " .. (i - 3) and capacity == "Capacity  " .. (i - 1) .. " > " .. i)
	assert(price == (if i <= 8 then 2 * C.indexBonus(i - 3) else 12e12 * 2^(i-8)))
	local before = d.money
	doIt("slot")
	assert(d.slots == i and d.money == before - price)
end
local title, capacity, price = C.penInfo(C.maxSlots)
assert(title == "PEN LVL " .. (C.maxSlots-2) and capacity == "Capacity  " .. C.maxSlots and price == nil)
reject("slot")
doIt("chamber")
doIt("chamber")
reject("chamber")
doIt("unequip")
assert(E.rate(d) == 0)
doIt("best")
local before = E.rate(d)
doIt("rebirth")
assert(E.rate(d) > before and d.zone == nil and d.money == 0)
local found = {}
for i = 1, 500 do
	d = E.defaults()
	d.jobs = { { zone = 5, percent = 150, finish = now } }
	E.tick(d, now, send)
	found[d.pets[1].mutation] = true
end
for i = 1, 10 do
	assert(found[i])
end
assert(#C.rarities == 18 and #C.mutations == 49)
assert(C.sampleLuck(4, 0.999999, 1, 1) > 10000)
assert(C.rollVariant(1, 0.5) == 1)
assert(C.rollVariant(100, 0.6) == 1 and C.rollVariant(100, 0.6, true) ~= 1)
assert(C.rollVariant(100, 0.6, false, 2) ~= 1)
assert(C.sampleLuck(0, 0, 2, 5) == 10 and C.sampleLuck(0, 0, 5, 18) == 125000)
for i, threshold in {1,5,10,25,50,100,250,500,1000,5000,10000,50000,100000,1000000} do
	assert(C.luckTier(threshold) == i)
	if i > 1 then assert(C.luckTier(threshold - 0.01) == i-1) end
end
for zone in C.zones do
	for rank in C.rarities do
		local start = C.sampleLuck(0, 0.6, zone, rank)
		local mid = C.sampleLuck(2, 0.6, zone, rank)
		local finish = C.sampleLuck(4, 0.6, zone, rank)
		assert(mid > start and finish-mid > mid-start and math.abs(mid^2 / (start * finish) - 1) < 1e-8)
	end
end
assert(C.mutations[C.rollVariant(1e14, 0.5)].tier == "Astral")
for rank = 1, #C.rarities do
	local fresh = E.defaults()
	E.escape(fresh, 1, 3, rank)
	assert(fresh.dna[1].species == nil)
	assert(not E.action(fresh, "clone", fresh.dna[1].uid, now, send))
	assert(fresh.jobs[1].species == nil and fresh.jobs[1].mutation == nil)
	fresh.jobs[1].species = 30
	local saved = E.load(serde.decode("json", serde.encode("json", fresh)), now)
	E.tick(saved, now + 1, send)
	assert(saved.jobs[1].clover and saved.jobs[1].species == nil and #saved.pets == 0)
	E.tick(saved, now + 9, send)
	assert(C.creatures[saved.pets[1].id].zone == 1 and C.petRarity(saved.pets[1]) == rank)
end
local results = {}
for i = 1, 50 do
	local fresh = E.defaults()
	fresh.jobs = {{zone = 3, rarity = 5, luck = 3, finish = now}}
	E.tick(fresh, now, send)
	local pet = fresh.pets[1]
	assert(C.creatures[pet.id].zone == 3 and pet.rarity == 5 and pet.mutation)
	results[pet.id] = true
end
assert(next(results, next(results)) ~= nil)
for rank in C.rarities do
	local previous = 0
	for zone in C.zones do
		local id = (zone - 1) * 6 + 1
		local rate = C.baseIncome(id, rank)
		assert(zone == 1 or rate > previous)
		assert(rank == 1 or rate > C.baseIncome(id, rank - 1))
		previous = rate
	end
end
for id in C.creatures do
	for rank = 1, 18 do
		for stage in C.stages do
			local base = C.baseIncome(id, rank) * C.stages[stage].mult
			for mutation, variant in C.mutations do
				local pet = {id=id, rarity=rank, stage=stage, mutation=mutation}
				local rate = C.income(pet)
				assert(rate == math.round(base * variant.mult) and C.sell(pet) == 15 * rate)
			end
		end
	end
end
local ember = {id = 10, stage = 1, mutation = 1, equipped = true}
assert(C.income(ember) == 400)
ember.mutation = 2
assert(C.income(ember) == 800)
ember.rarity = 6
assert(C.income(ember) == 1200 and C.sell(ember) == 18000)
local lab = E.defaults()
lab.pets = {ember}
assert(E.rate(lab) == 1200)
assert(C.baseIncome(37) == 1.8e9)
for id, mutation in C.mutations do
	ember.mutation = id
	assert(C.income(ember) == 600 * mutation.mult)
end
for amount, display in {
	[0] = "0", [100] = "100", [999995] = "1M", [4520] = "4.52K", [1e12] = "1T",
	[1e15] = "1Qa", [1e18] = "1Qi", [9.54e21] = "9.54Sx", [1e24] = "1Sp",
	[1e33] = "1Dc", [1e63] = "1Vg", [1e93] = "1Tg", [1e123] = "1Qag",
} do
	assert(C.num(amount) == display, C.num(amount))
end
for zone, max in {8000, 160000, 8e6, 800e6, 160e9} do
	local id = 1 + (zone-1)*6
	assert(C.baseIncome(id) == ({5, 100, 5000, 500000, 100e6})[zone])
	assert(C.baseIncome(id, 18) == max)
end
local rich = E.defaults()
rich.money = 9.54e21
rich = E.load(serde.decode("json", serde.encode("json", rich)), now)
assert(C.num(rich.money) == "9.54Sx")
assert(not E.action(rich, "trail", 10, now, send))
assert(rich.money == 9.54e21 - C.trails[10].price)
do
	local bag = E.defaults()
	bag.slots = 1
	local a = { id = 1, stage = 1, mutation = 1, uid = 1, equipped = true, locked = true }
	local b = table.clone(a)
	b.uid, b.equipped = 2, false
	bag.pets = { a, b }
	local function toggle(uid)
		return E.action(bag, "equip", uid, now, send)
	end
	assert(toggle(3) and toggle(2) and a.equipped and not b.equipped)
	assert(not toggle(1) and E.rate(bag) == 0)
	assert(not toggle(2) and b.equipped and not a.equipped and E.rate(bag) > 0)
end
print("Game checks passed")
