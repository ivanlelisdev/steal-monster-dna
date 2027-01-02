local rb = require("@lune/roblox")
local CF, V = rb.CFrame, rb.Vector3
local pose = require("../shared/DunePupPose")
local parts = require("@lune/serde").decode("json", require("@lune/fs").readFile("assets/StaticExports/DunePup/parts.json"))
local skin = {}
for _, p in parts do
	local pivot = CF.new(V.new(table.unpack(p[4])))
	skin[p[1]] = {
		GetAttribute = function(_, k) assert(k == "Rest") return pivot end,
		PivotTo = function(self, frame) self.frame = frame end,
		minY = p[2][2] - p[3][2]/2,
	}
end
for _, scale in {.25,1,2} do
	for _, mode in {"idle","walk","run","idle","attack","slam","extract","celebrate","sleep","walk"} do
		local speed = if mode=="run" then 12 elseif mode=="walk" then 6 else 0
		for frame=1,60 do
			local t = frame/30
			local base = CF.new(5,3,-2)*CF.Angles(0,t*3,0)
			pose(skin,base,scale,mode,t,speed,math.min(1,frame/6,(60-frame)/6))
			local feet = 0
			for _,name in {"Left","Right","RearLeft","RearRight"} do
				local leg = skin[name]
				local delta = base:PointToObjectSpace(leg.frame.Position)/scale - leg:GetAttribute("Rest").Position
				assert(delta.Magnitude < .14 and leg.minY + delta.Y >= 0)
				if delta.Y < .001 then feet+=1 end
			end
			assert(feet >= (if speed==0 or frame==60 then 4 else 2))
			for _,name in {"EarLeft","EarRight","Jaw"} do
				local part = skin[name]
				local offset = part:GetAttribute("Rest").Position - skin.Head:GetAttribute("Rest").Position
				assert((skin.Head.frame:PointToWorldSpace(offset*scale)-part.frame.Position).Magnitude < .0001)
			end
			local angle = skin.Head.frame:ToObjectSpace(skin.Jaw.frame):ToOrientation()
			assert(angle >= -.461 and angle <= .001)
		end
	end
end
print("1800 Dune Pup pose samples passed")
