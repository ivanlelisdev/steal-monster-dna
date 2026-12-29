local contact = require("../shared/BeltContact")
local v = require("@lune/roblox").Vector3.new
local belt = v(-21,4.2,83)
for _,sign in {-1,1} do
	assert(contact(belt+v(5.2*sign,-2,0),belt,false))
	assert(contact(belt+v(0,-2,6.7*sign),belt,false))
	assert(not contact(belt+v(5.5*sign,0,0),belt,false))
	assert(contact(belt+v(5.5*sign,4,0),belt,true))
	assert(not contact(belt+v(6*sign,0,0),belt,true))
end
assert(not contact(belt+v(0,3,0),belt,false))
print("Belt boundary checks passed")
