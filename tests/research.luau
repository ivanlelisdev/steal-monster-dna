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
	assert(d.rookieClones==1)
	assert(#d.jobs==0 and #d.pets==2 and d.pets[2].id~=id and d.rookie==10)
	assert(action("clone",sample.uid))
	assert(not action("collection") and d.graduated and d.rookie==0)
	assert(action("daily"))
	E.escape(d,1,2,1)
	local uid = d.dna[1].uid
	assert(action("instant",uid))
	assert(not action("clone",uid) and d.jobs[1].finish==now+C.duration)
	E.tick(d,now+C.duration,send)
	assert(d.rookieClones==2 and d.pets[3].id~=id and d.pets[3].id~=d.pets[2].id)
	E.escape(d,1,2,1)
	d.credits=1
	assert(not action("instant",d.dna[1].uid) and d.credits==0 and #d.pets==4)
	assert(d.rookieClones==3 and d.rookieMutated)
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
local serde = require("@lune/serde")
local function reload(d)
	return E.load(serde.decode("json",serde.encode("json",d)),now)
end
local function job(zone,finish,luck)
	return {zone=zone,finish=finish,luck=luck or 0,clover=true,rarity=zone}
end
for _,early in {false,true} do
	local d=E.load(nil,now)
	assert(not E.action(d,"skipStarter",1,now,send))
	assert(d.rookieClones==0)
	for i=7,11 do d.seen[tostring(i)]=true end
	d.jobs={job(2,now+1),job(1,now,early and 1e100 or 0),job(3,now+1)}
	E.tick(d,now-1,send,true)
	assert(d.rookieClones==0)
	E.tick(d,now,send,true)
	assert(d.rookieClones==1 and d.pets[2].id<=6)
	d=reload(d)
	E.tick(d,now+1,function(kind,pet,_,_,choices)
		if kind=="reveal" and pet.id==12 then assert(#choices==1 and choices[1]==12) end
	end,true)
	assert(d.pets[3].id==12 and d.rookieClones==3)
	assert((d.pets[4].mutation==1)==early)
	d=reload(d)
	d.jobs={job(1,now)}
	E.tick(d,now,send,true)
	assert(d.pets[5].mutation==1 and d.rookieClones==3)
end
local old=E.load(E.defaults(),now)
old.jobs={job(1,now),job(1,now),job(1,now)}
E.tick(old,now,send,true)
assert(not old.rookieClones and old.pets[3].mutation==1)
assert(C.mutations[C.rollVariant(1,0,false,1,true)].tier=="Astral")
for i=1,6 do old.seen[tostring(i)]=true end
local choices={}
assert(table.find(choices,E.roll(1,0,nil,nil,choices,old.seen)) and #choices==6)
for _,pass in {false,true} do
	local d=E.defaults()
	d.passes["5"]=pass
	E.escape(d,1,2,3,true)
	E.escape(d,1,2,3,false)
	d=reload(d)
	local duration=C.duration/(pass and 2 or 1)
	assert(not E.action(d,"clone",d.dna[1].uid,now,send))
	assert(d.jobs[1].finish==now+duration/1.1)
	E.tick(d,now+duration,send,true)
	assert(not E.action(d,"clone",d.dna[1].uid,now,send))
	assert(d.jobs[1].finish==now+duration)
end
-- Keep pair history independent of species credit, ownership and specimen rarity.
do
	local d = E.defaults()
	d.variants = nil
	d.pets = {{id=4,mutation=1,stage=1}}
	d.seen["4"] = true
	d = E.load(d,now)
	local roll, variant = E.roll, C.rollVariant
	local function clone(id,m,rarity,first)
		E.roll = function() return id end
		C.rollVariant = function() return m end
		d.jobs = {{zone=1,finish=now,rarity=rarity,luck=1}}
		local got
		E.tick(d,now,function(cmd,_,fresh)
			if cmd=="reveal" then got=fresh end
		end,true)
		assert(got==first)
	end
	clone(4,1,2,false)
	clone(4,2,3,true)
	d.pets={}
	d=E.load(d,now)
	clone(4,2,5,false)
	clone(3,12,1,true)
	clone(3,12,1,false)
	clone(3,1,1,true)
	assert(d.seen["3"] and d.seen["4"] and not d.seen["4:2"])
	E.roll,C.rollVariant=roll,variant
end
print("Research checks passed")
