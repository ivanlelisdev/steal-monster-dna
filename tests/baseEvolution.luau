local Base = require("../shared/BaseLayout")
local C = require("../shared/Config")
local count = 0
for slots = 3, 14 do
	if slots >= 9 then
		assert(Base.prices[slots] == 12e12 * 2 ^ (slots - 8))
	end
	for chambers = 1, 3 do
		local p = Base.layout(slots, chambers)
		assert(p.level == slots - 2 and #p.homes == slots and #p.tubes == chambers)
		assert(p.rear == ({ 12, 24, 36, 48 })[math.ceil(p.level / 3)])
		assert(#p.posts == #p.spans - 1)
		local seen = {}
		for _, o in p.posts do
			local key = o.x .. "/" .. o.z
			assert(not seen[key] and math.abs(o.x) <= 32 and o.z <= p.rear)
			seen[key] = true
		end
		for i, x in p.tubes do
			assert(x - 3.5 > p.gate + 2 and x + 3.5 < 32)
			if i > 1 then
				assert(x - p.tubes[i - 1] == 7)
			end
		end
		for i, h in p.homes do
			assert(math.abs(h.x) + 7 < 32 and h.z + 5 < p.rear and h.z - 5 > -11)
			for j = 1, i - 1 do
				local a = p.homes[j]
				assert((a.x - h.x) ^ 2 + (a.z - h.z) ^ 2 >= 9 ^ 2)
			end
		end
		count += 1
	end
end
assert(C.slots[8] == 12e12 and C.slots[15] == nil)
print(count, "base layouts checked")
