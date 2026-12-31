-- Reproducible F2P sample, one fresh 20-slot field per trial. Take the
-- strongest three full extractions, no events, passes, fusion or rebirth.
local C = require("../shared/Config")
local E = require("../server/Economy")
math.randomseed(703)
local function noop() end
for zone, biome in C.zones do
	local rates, times = {}, {}
	for trial=1,500 do
		local d = E.defaults()
		for i=1,20 do
			local rank = i
			if i>6 then
				local roll = math.random(100)
				for j,limit in C.rankThresholds do
					if roll<=limit then rank=j break end
				end
			end
			local rarity = C.specimenRarity(zone+rank-1)
			local luck = C.sampleLuck(4,math.random(),zone,rarity)
			table.insert(d.jobs,{zone=zone,rarity=rarity,luck=luck,clover=true,finish=0})
		end
		E.tick(d,0,noop,true)
		table.sort(d.pets,function(a,b) return C.income(a)>C.income(b) end)
		for i,p in d.pets do p.equipped=i<=3 end
		local rate=E.rate(d)
		table.insert(rates,rate)
		local seconds=0
		assert(rate>0 and #d.pets==20)
		if zone<#C.zones then
			-- Train continuously starting at this biome's target, buying upgrades in order.
			local remaining=C.zones[zone+1].recommendedSpeed-biome.recommendedSpeed
			local cash=0
			for i=2,#C.treadmill do
				local motor=C.treadmill[i]
				if i==#C.treadmill then seconds+=math.ceil(remaining/motor.gain) break end
				local cost=C.treadmill[i+1].price
				local wait=math.max(0,math.ceil((cost-cash)/rate))
				local finish=math.ceil(remaining/motor.gain)
				seconds+=math.min(wait,finish)
				if finish<=wait then break end
				cash+=rate*wait-cost
				remaining-=motor.gain*wait
			end
		else
			seconds=math.ceil(C.slots[8]/rate)
		end
		table.insert(times,seconds)
	end
	table.sort(rates)
	table.sort(times)
	assert(times[250] >= 10 and times[250] <= 3600, biome.name)
	print(biome.name,C.num(rates[250]),C.num(rates[475]),times[250])
end
