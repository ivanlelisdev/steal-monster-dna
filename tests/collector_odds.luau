local C = require("../shared/Config")
-- Every possible joint outcome in a random slot must sum to one per biome.
for zone=1,5 do
	local sum = 0
	for id=zone*6-5,zone*6 do
		for rarity=1,#C.rarities do
			for mutation in C.mutations do
				sum += C.baseOdds({id=id,rarity=rarity,mutation=mutation}) or 0
			end
		end
	end
	assert(math.abs(sum-1)<1e-10, sum)
end
local p={id=4,rarity=1,mutation=1}
local base=.96*(1+14*.4)/20*.017
assert(math.abs(C.baseOdds(p)-base*12/13)<1e-10)
print(C.petName(p),C.oddsLabel(p))
p.mutation=2
assert(math.abs(C.baseOdds(p)-base*(1/109-1/325)/4)<1e-10)
print(C.petName(p),C.oddsLabel(p))
p.rarity=18
local rare=C.baseOdds(p)
assert(rare>0 and rare<base)
p.id=44
assert(not C.oddsLabel(p))
assert(not C.oddsLabel({id=1,rarity=4,mutation=1}))
