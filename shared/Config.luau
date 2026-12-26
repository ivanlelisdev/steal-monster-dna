local Color = if game then Color3 else require("@lune/roblox").Color3
local C = {
	daily = 500,
	siphonTime = 4,
	chaseDelay = 1.25,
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
	{ "FFFFFF", "FFCE26", "80EEFF", "95FF36", "FF5328", "CB93FF", "FF78B6", "6950EC", "35255B", "38FFCA" }
)
-- Keep the original numeric IDs for saved pets.
table.insert(C.rarities, {name = "Ethereal", color = Color.fromHex("7BFFCE")})
table.insert(C.rarities, {name = "Astral", color = Color.fromHex("B499FF")})
table.insert(C.rarities, {name = "Ancient", color = Color.fromHex("FFA545")})
table.insert(C.rarities, {name = "Primordial", color = Color.fromHex("FF5075")})
table.insert(C.rarities, {name = "Transcendent", color = Color.fromHex("FFEBA1")})
table.insert(C.rarities, {name = "Eternal", color = Color.fromHex("FFD999")})
table.insert(C.rarities, {name = "Infinity", color = Color.fromHex("F88BFF")})
table.insert(C.rarities, {name = "Singularity", color = Color.fromHex("FFF9EA")})
function C.specimenRarity(baseRank)
	if math.random() >= 0.04 then return baseRank end
	local rank = 11
	while rank < #C.rarities and math.random() < 0.5 do rank += 1 end
	return rank
end

local ids, pools = {}, {}
for id, m in C.mutations do ids[m.name] = id end
C.mutations[1].tier, C.mutations[1].mult = "Standard", 1
local function tier(name, names, colors, mult)
	local pool = {}
	table.insert(pools, pool)
	for i, variant in names do
		local id = ids[variant] or #C.mutations + 1
		local m = C.mutations[id] or {name = variant, color = Color.fromHex(colors[i])}
		m.tier, m.mult = name, mult
		if variant == "Big" then m.scale = 1.45 elseif variant == "Mini" then m.scale = 0.68 end
		C.mutations[id] = m
		pool[i] = id
	end
end
tier("Common", {"Big", "Mini", "Spotted", "Mossy"}, {"FFCEA2", "FFEBC3", "A28166", "68BE43"}, 1.25)
tier("Uncommon", {"Bronze", "Silver", "Copper", "Pearl"}, {"CD8542", "D5E7FA", "DA6234", "FFF2EA"}, 1.5)
tier("Rare", {"Golden", "Jade", "Amber", "Rosegold"}, {"FFCF24", "00E593", "FF9100", "FF979E"}, 2)
tier("Epic", {"Frozen", "Toxic", "Magma", "Storm"}, {"79DFFF", "87FF38", "FF572B", "5477FA"}, 3)
tier("Legendary", {"Crystal", "Prismatic", "Obsidian", "Opal"}, {"3EF8EC", "FF8DE9", "34284F", "D5FFED"}, 4)
tier("Mythic", {"Rainbow", "Aurora", "Phantom", "Solar"}, {"FF74CC", "56FFD1", "806EB0", "FFAC16"}, 5)
tier("Cosmic", {"Lunar", "Nebula", "Starlight", "Comet"}, {"C8D0FF", "C153FF", "FFFFAB", "4CCFFF"}, 6)
tier("Secret", {"Galaxy", "Void", "Eclipse", "Antimatter"}, {"7045FF", "281B5B", "DD586D", "DE55FF"}, 8)
tier("Divine", {"Glitched", "Seraphic", "Abyssal", "Radiant"}, {"FF1541", "FFFFCD", "241883", "FFC74D"}, 10)
tier("Celestial", {"Supernova", "Quasar", "Pulsar", "Starforged"}, {"FF7256", "51D3FF", "823BFF", "FADF91"}, 13)
tier("Ethereal", {"Spectral", "Dreambound", "Spiritfire", "Mirage"}, {"ACFFE6", "EDADFF", "18F7FF", "FFC170"}, 17)
tier("Astral", {"Chrono", "Dark Matter", "Cosmic Bloom", "Event Horizon"}, {"42FFD3", "351857", "FF5B99", "AC7AFF"}, 24)

function C.sampleLuck(elapsed, seed)
	local t = math.max(0, elapsed) / C.siphonTime
	return 1 + 2 * t^2 / (1 - seed)^0.8
end

-- Multiply cumulative mutation odds. Each successive tier starts three times rarer.
function C.rollVariant(luck, roll)
	for rank = #pools, 1, -1 do
		if roll < luck / (luck + 12 * 3^(rank-1)) then
			return pools[rank][math.random(1,4)]
		end
	end
	return 1
end

function C.petRarity(p)
	return p.rarity or C.creatures[p.id].rarity
end

function C.petName(p)
	local name = C.creatures[p.id].name
	return p.mutation == 1 and name or C.mutations[p.mutation].name .. " " .. name
end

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
	C.creatures[id] = {
		name = name,
		zone = z,
		rarity = if id > 35 then 10 elseif id > 30 then z + 4 else rank + z - 1,
		minSize = 0.85,
		maxSize = 1.2,
	}
end
for _, r in C.recipes do
	local a, b = C.creatures[r.a], C.creatures[r.b]
	local c = C.creatures[r.result]
	c.zone = math.max(a.zone, b.zone)
	c.hybrid = true
end
function C.indexBonus(zone)
	return 5000 * 4 ^ (zone - 1)
end
-- Grasslands cash per second in rarity order. Clones keep the rank of their DNA.
local payouts = {
	5, 20, 60, 180, 500, 1000, 1600, 2400, 3500, 5000,
	7000, 10000, 14000, 20000, 28000, 40000, 56000, 80000,
}
function C.baseIncome(id, rarity)
	local c = C.creatures[id]
	return payouts[rarity or c.rarity] * 2 ^ (c.zone - 1) * (c.hybrid and 2 or 1)
end
function C.income(p)
	local base = C.baseIncome(p.id, p.rarity)
	return math.round(base * C.mutations[p.mutation].mult * C.stages[p.stage].mult * (p.size or 1))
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
	{25, 35, 27, 10.2, 2.5, 0.3},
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

function C.samplePercent(elapsed)
	return math.clamp(math.floor(elapsed * 200 / C.siphonTime), 0, 200)
end

function C.rebirthCost(count)
	return 1000000 * (count + 1) ^ 2
end
function C.reward(zone, percent)
	return 0.01 + percent * 0.0015 + zone * 0.01
end
return C
