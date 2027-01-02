local rb = require("@lune/roblox")
local CF, V = rb.CFrame, rb.Vector3
local pose = require("../assets/Sandpinch/v01/Pose")
local parts = require("@lune/serde").decode("json", require("@lune/fs").readFile("assets/StaticExports/Sandpinch/parts.json"))
local skin = {}
for _, p in parts do
	local pivot = CF.new(V.new(table.unpack(p[4])))
	skin[p[1]] = {
		GetAttribute = function(_, k) assert(k == "Rest") return pivot end,
		PivotTo = function(self, frame) self.frame = frame end,
		minY = p[2][2] - p[3][2]/2,
	}
end
for _, scale in {.25, 1, 2} do
	for _, state in {"idle","walk","run","idle","attack","slam","celebrate","extract","sleep","walk"} do
		local speed = if state == "walk" then 6 elseif state == "run" then 12 else 0
		for f = 0, 59 do
			local base = CF.new(3, 2, -4) * CF.Angles(0,f*.09,0)
			pose(skin,base,scale,state,f/30,speed,1)
			local contacts = 0
			for _, side in {"Left","Right"} do
				local claw, finger = skin["Claw"..side], skin["Pincer"..side]
				local offset = finger:GetAttribute("Rest").Position - claw:GetAttribute("Rest").Position
				assert((claw.frame:PointToWorldSpace(offset * scale) - finger.frame.Position).Magnitude < .0001)
				for _, prefix in {"","Arm","Rear"} do
					local leg = skin[prefix..side]
					local delta = base:PointToObjectSpace(leg.frame.Position)/scale - leg:GetAttribute("Rest").Position
					assert(delta.Magnitude < .111 and delta.Y + leg.minY >= -.005)
					if delta.Y + leg.minY < .035 then contacts += 1 end
				end
			end
			assert(contacts >= (if speed == 0 then 6 else 3), contacts)
		end
	end
end
print("1800 Sandpinch pose samples passed")
