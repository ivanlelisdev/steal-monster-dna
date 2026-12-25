local Color = if game then Color3 else require("@lune/roblox").Color3
local C = {
	daily = 500,
	roundTime = 4,
	chaseDelay = 0.95,
	range = 18,
	duration = 8,
	maxPets = 120,
	maxDNA = 30,
	offlineCap = 8 * 3600,
	offlineShare = 0.25,
	autosave = 60,
	lease = 180,
	eventPeriod = 480,
	eventDuration = 150,
	events = { "Golden Rush", "Sleeping Giants", "Mutation Storm" },
	slots = { [4] = 750, [5] = 3500, [6] = 18000, [7] = 95000, [8] = 550000 },
	chambers = { [2] = 5000, [3] = 80000 },
	passes = {
		{ name = "Extra slot", id = 0 },
		{ name = "Bonus chamber", id = 0 },
		{ name = "VIP", id = 0 },
		{ name = "Rainbow trail", id = 0 },
		{ name = "Fast cloning", id = 0 },
	},
	recipes = {
		{ a = 2, b = 8, result = 36 },
		{ a = 22, b = 26, result = 37 },
		{ a = 14, b = 4, result = 38 },
		{ a = 17, b = 22, result = 39 },
		{ a = 5, b = 22, result = 40 },
	},
	zones = {},
	creatures = {},
	treadmill = {},
	weights = { 62, 23, 10, 3.8, 1, 0.2 },
	levels = { 25, 50, 75, 100, 150, 200 },
}
local function palette(names, colors, mults)
	local result = {}
	for i, name in names do
		result[i] = { name = name, color = Color.fromHex(colors[i]), mult = mults and mults[i] or 1 }
	end
	return result
end
C.rarities = palette(
	{ "Normal", "Uncommon", "Rare", "Epic", "Legendary", "Mythic", "Cosmic", "Secret", "Divine", "Celestial" },
	{ "ABB4C7", "54ED75", "43B5FF", "BB65FF", "FFCA36", "FF455E", "6746EC", "28243B", "FFF5BD", "76FFFF" }
)
C.mutations = palette(
	{ "Normal", "Golden", "Frozen", "Toxic", "Magma", "Crystal", "Rainbow", "Galaxy", "Void", "Glitched" },
	{ "FFFFFF", "FFCE26", "80EEFF", "95FF36", "FF5328", "CB93FF", "FF78B6", "6950EC", "35255B", "38FFCA" },
	{ 1, 1.5, 2, 2.5, 3, 4, 5, 6, 8, 10 }
)
C.stages = {
	{ name = "Normal", mult = 1 },
	{ name = "Big", mult = 4 },
	{ name = "Huge", mult = 16 },
	{ name = "Titan", mult = 64 },
	{ name = "Colossal", mult = 256 },
}
C.trails = palette(
	{ "White", "Green", "Blue", "Lightning", "Flame", "Golden", "Toxic", "Rainbow", "Galaxy", "Void" },
	{ "F6FBFF", "55F788", "29BAFF", "FFE966", "FF5A22", "FFBE24", "B3FF00", "FF78CB", "795FFF", "422B6A" },
	{ 1.05, 1.08, 1.11, 1.15, 1.2, 1.25, 1.3, 1.36, 1.42, 1.5 }
)
for i, p in { 150, 600, 1800, 5000, 14000, 40000, 100000, 320000, 950000, 3000000 } do
	C.trails[i].price = p
end
for i, p in { 0, 300, 1200, 4800, 18000, 68000, 256000, 1000000 } do
	C.treadmill[i] = { price = p, gain = ({ 2, 3, 4, 6, 8, 12, 16, 24 })[i] }
end
for i, name in { "Grasslands", "Desert", "Frozen Tundra", "Volcano", "Radioactive Wasteland" } do
	C.zones[i] = {
		name = name,
		color = Color.fromHex(({ "7FDE4F", "FFC85E", "82EFFF", "FF6945", "BCFF43" })[i]),
		speed = ({ 16, 32, 54, 80, 125 })[i],
	}
end
for id, name in
	{
		"Spriglet",
		"Moss Kong",
		"Clovercap",
		"Skybeak",
		"Bramblehorn",
		"Sunmane",
		"Dune Pup",
		"Sandpinch",
		"Cactuskip",
		"Emberwing",
		"Relic Ram",
		"Pharaoh Rex",
		"Snowcub",
		"Glacier Wolf",
		"Flurry Puff",
		"Aurora Owl",
		"Tuskberg",
		"Icefang",
		"Ashling",
		"Coalclaw",
		"Cinder Imp",
		"Pyro Drake",
		"Basalt Bull",
		"Blaze Rex",
		"Oozelet",
		"Toxin Shark",
		"Spore Orb",
		"Neon Bat",
		"Scrap Rhino",
		"Gamma Rex",
		"Giant Gorilla",
		"Sand Colossus",
		"Frost Titan",
		"Magma Dragon",
		"Toxic Behemoth",
		"Venom Kong",
		"Abyss Drake",
		"Skyfang",
		"Frostwing",
		"Thornclaw",
	}
do
	local z = if id <= 30 then math.ceil(id / 6) else (id - 1) % 5 + 1
	local rank = (id - 1) % 6 + 1
	local income = ({ 5, 10, 18, 35, 70, 160 })[rank] * 4 ^ (z - 1)
	C.creatures[id] = {
		name = name,
		zone = z,
		rarity = if id > 35 then 10 elseif id > 30 then z + 4 else rank + z - 1,
		income = income,
		minSize = 0.85,
		maxSize = 1.2,
	}
end
for _, r in C.recipes do
	local a, b = C.creatures[r.a], C.creatures[r.b]
	local c = C.creatures[r.result]
	c.zone = math.max(a.zone, b.zone)
	c.income = (a.income + b.income) * 5
end
function C.indexBonus(zone)
	return 5000 * 4 ^ (zone - 1)
end
function C.income(p)
	return math.floor(
		C.creatures[p.id].income * C.stages[p.stage].mult * C.mutations[p.mutation].mult * (p.size or 1) + 0.5
	)
end
function C.sell(p)
	return 15 * C.income(p)
end
function C.speed(d)
	return if d.slow then 16 else math.min(140, d.speed) * (C.trails[d.trail] and C.trails[d.trail].mult or 1)
end
-- Match part of the runner's advantage so upgrades still buy escape distance.
function C.chaseSpeed(zone, percent, runnerSpeed, t)
	local base = C.zones[zone].speed
	local speed = (base + 0.45 * math.max(0, runnerSpeed - base)) * (0.8 + percent / 250)
	if zone == 2 and t % 2 < 0.45 then
		speed *= 1.4
	elseif zone == 3 then
		speed *= math.min(1.16, 0.75 + 0.14 * t)
	elseif zone == 4 and t > 1.8 then
		speed *= 1.2
	elseif zone == 5 then
		speed *= 1 + 0.26 * math.sin(6 * t)
	end
	return speed
end
-- Rows correspond to C.levels, columns to the six species in each biome.
local odds = {
	{65, 25, 8, 1.7, 0.25, 0.05},
	{45, 35, 15, 4, 0.9, 0.1},
	{25, 35, 27, 10, 2.5, 0.5},
	{0, 0, 60, 34, 5.5, 0.5},
	{0, 0, 35, 48, 15, 2},
	{0, 0, 15, 50, 30, 5},
}
local topScale = {1, 0.6, 0.3, 0.1, 0.02}
function C.cloneWeights(percent, zone)
	local i = 2
	while i < #odds and percent > C.levels[i] do i += 1 end
	local lo, hi = C.levels[i-1], C.levels[i]
	local t = math.clamp((percent - lo) / (hi - lo), 0, 1)
	local result = {}
	for rank, a in odds[i-1] do
		result[rank] = a + (odds[i][rank] - a) * t
	end
	-- Shift the rarer biome's excess top-tier probability into rank four.
	local top = result[6] * topScale[zone]
	result[4] += result[6] - top
	result[6] = top
	return result, 100
end

function C.needle(zone, round, elapsed)
	local phase = math.max(0, elapsed) * (0.72 + 0.07 * (zone - 1) + 0.23 * round)
	return 1 - math.abs(phase % 2 - 1)
end

function C.strike(quality, round, position)
	local perfect = position >= 0.90 + 0.02 * round
	if round == 0 then
		return perfect and 100 or 25 + math.floor(position / 0.9 * 75), perfect
	end
	if position < 0.35 then return math.max(25, quality - 10), false end
	local gain = perfect and 50 or math.floor(10 + 39 * (position - 0.35) / (0.55 + 0.02 * round))
	return math.min(200, quality + gain), perfect
end

function C.rebirthCost(count)
	return 1000000 * (count + 1) ^ 2
end
function C.reward(zone, percent)
	return 0.01 + percent * 0.0015 + zone * 0.01
end
return C
