local Color = if game then Color3 else require("@lune/roblox").Color3
local cycle = if game then require(script.Parent.FieldCycle) else require("./FieldCycle")
local C = {
	rankThresholds = {40, 67, 84, 94, 99, 100},
	daily = 500,
	instantProduct = 0, -- Enable only with this experience's Developer Product ID.
	siphonTime = 4,
	guardianHit = { 0.34, 0.51, 0.64, 0.59, 0.56 },
	catchGrace = 1.25,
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
	slots = {},
	chambers = { [2] = 250000, [3] = 25e9 },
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
		{ a = 17, b = 29, result = 41 },
		{ a = 18, b = 22, result = 42 },
		{ a = 18, b = 24, result = 43 },
		{ a = 18, b = 28, result = 44 },
	},
	zones = {},
	creatures = {},
	treadmill = {},
	weights = { 62, 23, 10, 3.8, 1, 0.2 },
	levels = { 25, 50, 75, 100, 150, 200 },
}
local suffixes = {
	"", "K", "M", "B", "T", "Qa", "Qi", "Sx", "Sp", "Oc", "No", "Dc",
	"Ud", "Dd", "Td", "Qad", "Qid", "Sxd", "Spd", "Ocd", "Nod", "Vg",
	"Uvg", "Dvg", "Tvg", "Qavg", "Qivg", "Sxvg", "Spvg", "Ocvg", "Novg",
	"Tg", "Utg", "Dtg", "Ttg", "Qatg", "Qitg", "Sxtg", "Sptg", "Octg", "Notg", "Qag",
}
function C.num(value)
	local n = value
	for _, suffix in ipairs(suffixes) do
		local rounded = math.round(n * 100) / 100
		if math.abs(rounded) < 1000 then
			return (string.format("%.2f", rounded):gsub("%.?0+$", "")) .. suffix
		end
		n /= 1000
	end
	return string.format("%.2e", value)
end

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
local jumpChance = .04
function C.specimenRarity(baseRank)
	if math.random() >= jumpChance then return baseRank end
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
tier("Epic", {"Frozen", "Toxic", "Magma", "Storm"}, {"79DFFF", "87FF38", "FF572B", "5477FA"}, 2.5)
tier("Legendary", {"Crystal", "Prismatic", "Obsidian", "Opal"}, {"3EF8EC", "FF8DE9", "34284F", "D5FFED"}, 3)
tier("Mythic", {"Rainbow", "Aurora", "Phantom", "Solar"}, {"FF74CC", "56FFD1", "806EB0", "FFAC16"}, 3.75)
tier("Cosmic", {"Lunar", "Nebula", "Starlight", "Comet"}, {"C8D0FF", "C153FF", "FFFFAB", "4CCFFF"}, 4.5)
tier("Secret", {"Galaxy", "Void", "Eclipse", "Antimatter"}, {"7045FF", "281B5B", "DD586D", "DE55FF"}, 5.5)
tier("Divine", {"Glitched", "Seraphic", "Abyssal", "Radiant"}, {"FF1541", "FFFFCD", "241883", "FFC74D"}, 6.5)
tier("Celestial", {"Supernova", "Quasar", "Pulsar", "Starforged"}, {"FF7256", "51D3FF", "823BFF", "FADF91"}, 8)
tier("Ethereal", {"Spectral", "Dreambound", "Spiritfire", "Mirage"}, {"ACFFE6", "EDADFF", "18F7FF", "FFC170"}, 10)
tier("Astral", {"Chrono", "Dark Matter", "Cosmic Bloom", "Event Horizon"}, {"42FFD3", "351857", "FF5B99", "AC7AFF"}, 12)

local biomeLuck = {1, 5, 25, 100, 500}
local rarityLuck = {1, 1.1, 1.25, 1.5, 2, 3, 4, 5, 7, 10, 15, 20, 30, 50, 75, 100, 150, 250}
local thresholds = {1, 5, 10, 25, 50, 100, 250, 500, 1000, 5000, 10000, 50000, 100000, 1000000}
function C.luckTier(luck)
	for i = #thresholds, 2, -1 do
		if luck >= thresholds[i] then return i end
	end
	return 1
end

function C.sampleLuck(elapsed, seed, zone, rarity)
	local progress = math.clamp(elapsed / C.siphonTime, 0, 1)
	return biomeLuck[zone] * rarityLuck[rarity] * (3 / (1 - seed)^0.8)^progress
end

-- Multiply cumulative mutation odds. Each successive tier starts three times rarer.
function C.mutationChance(luck, storm)
	local weight = math.sqrt(luck) * (storm and 2 or 1)
	return weight / (weight + 12)
end
local function tierChance(luck, rank)
	return luck / (luck + 12 * 3^(rank-1))
end
function C.rollVariant(luck, roll, legacy, storm, guarantee)
	luck = (legacy and luck or math.sqrt(luck)) * (storm or 1)
	for rank = #pools, 1, -1 do
		if roll < tierChance(luck, rank) or (guarantee and rank == 1) then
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
for i, p in { 150, 1500, 25000, 5e5, 1e7, 5e8, 25e9, 2e12, 250e12, 25e15 } do
	C.trails[i].price = p
end
local prices = {
	0, 500, 3e3, 15e3, 75e3, 400e3, 2e6, 10e6,
	50e6, 250e6, 1e9, 5e9, 25e9, 125e9, 600e9, 3e12,
	15e12, 75e12, 375e12, 2e15, 10e15, 50e15, 250e15, 1e18,
}
local gains = {
	200, 1e3, 5e3, 25e3, 100e3, 500e3, 2.5e6, 10e6,
	50e6, 250e6, 1e9, 5e9, 25e9, 100e9, 500e9, 2.5e12,
	10e12, 50e12, 250e12, 1e15, 5e15, 25e15, 100e15, 500e15,
}
for i, name in {
	"Sprint", "Rally", "Nitro", "Turbo", "Pulse", "Voltage", "Reactor", "Lunar",
	"Honeycomb", "Wildwood", "Carnival", "Treasure", "Riptide", "Glacier", "Inferno", "Venom",
	"Fossil", "Samurai", "Sakura", "Kraken", "Phantom", "Celestial", "Chronos", "Eclipse",
} do
	C.treadmill[i] = { name = name, price = prices[i], gain = gains[i] }
end

-- Keep earned movement speed independent of the spacing between biome targets.
local targets = {5e3, 100e3, 5e6, 500e6, 100e9}
local firstTarget = targets[1]
local exponent = math.log(1.6) / math.log(1000)
function C.walkSpeed(stat)
	if stat <= 20 then return stat end
	if stat <= firstTarget then return 20 + 18 * (stat - 20) / (firstTarget - 20) end
	local speed = 38 * (stat / firstTarget) ^ exponent
	if speed <= 240 then return speed end
	return 240 + 60 * (1 - 240 / speed)
end

for i, name in { "Grasslands", "Desert", "Frozen Tundra", "Volcano", "Radioactive Wasteland" } do
	local target = targets[i]
	C.zones[i] = {
		name = name,
		recommendedSpeed = target,
		-- Keep the beginner cushion, then tighten the sprint margin.
		peakStuds = C.walkSpeed(target) * (if i == 1 then .8 elseif i == 2 then .97 elseif i == 3 then .995 else .95),
		color = Color.fromHex(({ "7FDE4F", "FFC85E", "82EFFF", "FF6945", "BCFF43" })[i]),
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
		"Tectonus",
		"Frostbite",
		"Cryorex",
		"Eclipse",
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
-- Parts 41 onward are scenery. Show the base species while each hybrid loads.
C.creatures[41].fallback = 17
C.creatures[42].fallback = 18
C.creatures[43].fallback = 24
C.creatures[44].fallback = 18
function C.indexBonus(zone)
	return ({ 5e4, 1.5e6, 125e6, 20e9, 6e12 })[zone]
end
for level = 1, 5 do
	C.slots[level + 3] = 2 * C.indexBonus(level)
end

local base = if game then require(script.Parent.BaseLayout) else require("./BaseLayout")
C.maxSlots = if base.enabled then base.maxSlots else 8
if base.enabled then
	for slots, cost in base.prices do C.slots[slots] = cost end
end
function C.penInfo(slots)
	local price = C.slots[slots + 1]
	local capacity = price and (slots .. " > " .. (slots + 1)) or tostring(slots)
	return "PEN LVL " .. (slots - 2), "Capacity  " .. capacity, price
end
-- A normal field has six local ranks. Promoted DNA uses absolute rarity,
-- so its value does not jump thousands of times in the starter biome.
local startingIncome = {5, 100, 5000, 500000, 100e6}
local localRates = {1, 1.6, 2.6, 4, 6, 9, 12, 15, 18, 21}
local promotedRates = {24, 40, 70, 125, 225, 420, 800, 1600}
function C.baseIncome(id, rarity)
	local c = C.creatures[id]
	local rank = rarity or c.rarity
	local offset = rank - c.zone + 1
	local factor
	if rank >= 11 then
		factor = promotedRates[rank-10]
	elseif offset < 1 then
		-- Support saved DNA below the current biome minimum.
		factor = 2^(offset-1)
	else
		factor = localRates[offset]
	end
	return math.round(startingIncome[c.zone] * factor * (c.hybrid and 2 or 1))
end
function C.income(p)
	local base = C.baseIncome(p.id, p.rarity)
	return math.round(base * C.mutations[p.mutation].mult * C.stages[p.stage].mult * (p.size or 1))
end
function C.sell(p)
	return 15 * C.income(p)
end
function C.speed(d)
	return if d.slow then 16 else d.speed * (C.trails[d.trail] and C.trails[d.trail].mult or 1)
end
-- Match part of the runner's advantage so upgrades still buy escape distance.
function C.chaseSpeed(zone, percent, runnerSpeed, t)
	local biome = C.zones[zone]
	if zone == 3 then
		-- Recover the spawn windup during protected approach. Hunt clamps the gap to 11 studs.
		if t < C.catchGrace then return biome.peakStuds * 3.4 end
		return biome.peakStuds * (.98 + .02 * math.clamp(percent / 200, 0, 1))
	end
	local progress = math.clamp(runnerSpeed / biome.recommendedSpeed, 0, 1)
	local pace = .58 + .45 * math.max(0, progress * 1.25 - .58)
	local speed = pace * (.8 + percent / 250)
	-- The short desert route needs a sustained sprint for a full extraction.
	if zone == 2 then speed = math.max(speed, percent / 200) end
	if zone == 2 and t % 2 < 0.45 then
		speed *= 1.4
	elseif zone == 4 and t > 1.8 then
		speed *= 1.2
	elseif zone == 5 then
		speed *= 1 + 0.26 * math.sin(6 * t)
	end
	return math.min(1, speed) * biome.peakStuds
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

-- Reference roll from one random field slot at 1x luck, before boosts or guarantees.
local variantOdds = {[1] = 1 - tierChance(1, 1)}
for tier, pool in pools do
	local higher = if tier == #pools then 0 else tierChance(1, tier+1)
	for _, id in pool do variantOdds[id] = (tierChance(1, tier)-higher)/#pool end
end

function C.baseOdds(p)
	if p.id > 30 then return nil end -- crafted hybrids and guardians have no field roll
	local zone = C.creatures[p.id].zone
	local rarity = C.petRarity(p)
	local rank = rarity-zone+1
	local chance
	if rarity >= 11 then
		-- The final tier also receives the entire remaining upgrade tail.
		chance = jumpChance * .5^math.min(rarity-10, #C.rarities-11)
	elseif C.rankThresholds[rank] then
		-- One guaranteed slot of each rank plus the weighted remainder.
		local weight = C.rankThresholds[rank] - (C.rankThresholds[rank-1] or 0)
		chance = (1-jumpChance) * (1 + (cycle.slots-#C.rankThresholds)*weight/100)/cycle.slots
	else
		return nil
	end
	local weights,total = C.cloneWeights(C.levels[math.clamp(rank,1,#C.levels)],zone)
	local species = weights[(p.id-1)%6+1]
	if species > 0 then return chance * species/total * variantOdds[p.mutation] end
	return nil
end

function C.oddsLabel(p)
	local chance = C.baseOdds(p)
	return if chance then "1 in " .. C.num(math.round(1/chance)) else nil
end

function C.samplePercent(elapsed)
	return math.clamp(math.floor(elapsed * 200 / C.siphonTime), 0, 200)
end

function C.rebirthCost(count)
	return 1e6 * 100 ^ math.min(count, 9) * (1 + math.max(0, count - 9)) ^ 2
end
function C.reward(zone, percent)
	return 0.01 + percent * 0.0015 + zone * 0.01
end
return C
