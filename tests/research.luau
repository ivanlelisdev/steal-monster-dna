local E = require("../server/Economy")
local C = require("../shared/Config")
local now = 1800000000
local function send() end
assert(not E.load(E.defaults(),now).rookie)
for _, id in {1,3,4} do
	local d = E.load(nil,now)
	local function action(cmd,arg)
		return E.action(d,cmd,arg,now,send)
	end
	assert(action("starter",6) and action("daily"))
	assert(not action("starter",id))
	assert(action("starter",id) and #d.pets==1 and E.rate(d)==5 and d.money==600)
	d = E.load(d,now)
	assert(not action("treadmill") and d.money==100 and d.rookie==5)
	assert(action("treadmill"))
	d.rookie=6
	E.escape(d,1,2,id)
	d = E.load(d,now)
	local sample = d.dna[1]
	assert(d.rookie==9 and sample.rarity==math.max(3,id))
	assert(not action("clone",sample.uid))
	assert(#d.jobs==0 and #d.pets==2 and d.pets[2].id~=id and d.rookie==10)
	assert(action("clone",sample.uid))
	assert(not action("collection") and d.graduated and d.rookie==0)
	assert(action("daily"))
	E.escape(d,1,2,1)
	local uid = d.dna[1].uid
	assert(action("instant",uid))
	assert(not action("clone",uid) and d.jobs[1].finish==now+C.duration)
	E.tick(d,now+C.duration,send)
	E.escape(d,1,2,1)
	d.credits=1
	assert(not action("instant",d.dna[1].uid) and d.credits==0 and #d.pets==4)
	d=E.load(nil,now)
	assert(not action("skipStarter",id) and d.rookie==0)
	E.escape(d,1,2,1)
	E.escape(d,1,2,1)
	assert(d.dna[1].rookie and not d.dna[2].rookie)
end
for _,starter in {1,3,4} do
	for rank=3,#C.rarities do
		local choices={}
		local seen={}
		for i=1,150 do
			local id=E.roll(1,C.levels[math.min(rank,#C.levels)],nil,starter,i==1 and choices or nil)
			assert(id~=starter and id>=math.min(rank,4) and table.find(choices,id))
			seen[id]=true
		end
		assert(#choices>=2 and next(seen,next(seen))~=nil)
	end
end
print("Research checks passed")
