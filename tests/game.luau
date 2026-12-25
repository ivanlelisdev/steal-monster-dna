local C = require("../shared/Config")
local E = require("../server/Economy")
local L = require("../shared/Layout")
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
	local function purchase(profile, bundle)
		local err = E.action(profile, "luck", bundle, now, send)
		assert(not err, err)
	end
	local old = E.load({ money = 5000 }, now)
	assert(old.luckLevel == 0)
	purchase(old, 1)
	assert(old.money == 0 and old.luckLevel == 1 and E.load(old, now).luckLevel == 1)
	for _, invalid in { 0, -1, 2, "100", 1.5, {}, "Max", 1 } do reject("luck", invalid) end
	for _, bundle in C.luckBundles do
		local bulk, single = E.defaults(), E.defaults()
		bulk.money, single.money = 1e9, 1e9
		purchase(bulk, 5)
		purchase(single, 5)
		purchase(bulk, bundle)
		if bundle == "Max" then
			while not E.action(single, "luck", 1, now, send) do end
			assert(single.money > 0 and single.luckLevel > 100)
		else
			for _ = 1, bundle do purchase(single, 1) end
		end
		assert(single.money == bulk.money and single.luckLevel == bulk.luckLevel)
	end
	local sample = E.defaults()
	sample.money = 1e9
	purchase(sample, 10)
	E.escape(sample, 1, 100)
	assert(not E.action(sample, "clone", sample.dna[1].uid, now, send))
	purchase(sample, 1)
	assert(sample.jobs[1].luckLevel == 10)
	local base = C.cloneWeights(100)
	local boosted = C.cloneWeights(100, 10)
	for i, weight in base do assert(boosted[i] == weight * (i >= 5 and 2 or 1)) end
end
assert(#parts == 46 and #C.creatures == 40)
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
	assert(#parts[i] > 10 and C.rarities[c.rarity] and C.zones[c.zone] and c.income > 0)
end
assert(C.percent(0.99) == 0)
for _, level in C.levels do
	assert(C.percent(level * C.hold / 150) == level)
	for i, center in L.centers do
		assert(L.zone(center) == i)
		for _ = 1, 100 do
			assert(C.creatures[E.roll(i, level)].zone == i)
		end
	end
end
-- Straight sprint from each guardian's home, sampled at the server cadence.
local function escapes(zone, percent, speed)
	local distance = -L.centers[zone].Z
	local gap = 0
	for t = 0.08, distance / speed, 0.08 do
		gap += speed * 0.08
		if t >= 0.65 then
			if gap <= 6 then return false end
			gap -= C.chaseSpeed(zone, percent, speed, t) * 0.08
			if gap <= 6 then return false end
		end
	end
	return true
end
for zone, target in {20, 44, 78, 116, 140} do
	assert(escapes(zone, 50, target), zone)
	assert(C.chaseSpeed(zone, 50, 140, 1) > C.chaseSpeed(zone, 50, 20, 1))
	if zone > 1 then assert(not escapes(zone, 50, 20)) end
end
assert(not escapes(5, 150, 140) and escapes(5, 150, 210))
reject("zone")
doIt("daily")
reject("daily")
local daily = E.load(d, now)
for i = 1, 7 do
	assert(not E.action(daily, "daily", nil, now + i * 86400, send))
	assert(daily.dailyStep == i % 7 + 1 and daily.money == d.money + i * C.daily)
end
assert(C.treadmill[1].gain == 2)
for i = 2, 8 do assert(C.treadmill[i].gain > C.treadmill[i-1].gain) end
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
d.money = 1e9
assert(E.load({ zone = 1, money = 42 }, now).zone == nil)
for _, zone in C.zones do
	assert(zone.price == nil)
end
reject("zone")
for i = 4, 8 do
	doIt("slot")
end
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
print("Game checks passed")
