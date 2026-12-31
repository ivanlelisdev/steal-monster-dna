local c = require("../shared/FieldCycle")
local function check(now, night, day, left)
	local locked, epoch, remaining = c.phase(now)
	assert(locked == night and epoch == day and remaining == left)
end
local period = c.day+c.night
check(0,false,0,c.day)
check(c.day-.01,false,0,1)
check(c.day,true,1,c.night)
check(period-.01,true,1,1)
check(period,false,1,c.day)
check(6000*period+c.day,true,6001,c.night)
print("Day, dusk, midnight rollover and dawn passed")
