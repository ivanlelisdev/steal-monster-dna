local rb = require("@lune/roblox")
local CF, V = rb.CFrame, rb.Vector3
local pose = require("../shared/EmberwingPose")
local parts = require("@lune/serde").decode("json", require("@lune/fs").readFile("assets/StaticExports/Emberwing/parts.json"))
local skin = {}
for _, p in parts do
	local pivot = CF.new(V.new(table.unpack(p[4])))
	skin[p[1]] = {
		GetAttribute = function(_, k) assert(k == "Rest") return pivot end,
		PivotTo = function(self, frame) self.frame = frame end,
		minY = p[2][2] - p[3][2]/2,
	}
end
local function check(parent, child, scale)
	local ref = skin[parent]
	local delta = skin[child]:GetAttribute("Rest").Position - ref:GetAttribute("Rest").Position
	assert((ref.frame:PointToWorldSpace(delta*scale)-skin[child].frame.Position).Magnitude < .0001,child)
end
for _,scale in {.25,1,2} do
	for _,mode in {"idle","walk","run","attack","sleep","celebrate","extract","slam"} do
		for f=0,119 do
			local t=f/60
			local root=CF.new(3,0,2)*CF.Angles(0,t*4,0)
			local step=if mode=="walk" then 6 elseif mode=="run" then 12 else 0
			pose(skin,root,scale,mode,t,step,math.min(f/10,1,(119-f)/10))
			check("Body","Head",scale)
			check("Body","Abdomen",scale)
			check("Head","Crest",scale)
			local grounded=0
			for _,side in {"Left","Right"} do
				check("Head","Jaw"..side,scale)
				check("Body","Wing"..side,scale)
				check("Body","Fan"..side,scale)
				for _,k in {"","Mid","Rear"} do
					check("Body",k.."Hip"..side,scale)
					check(k.."Hip"..side,k..side,scale)
					check(k..side,k.."Foot"..side,scale)
					local foot=skin[k.."Foot"..side]
					local delta=foot.frame.Position.Y-foot:GetAttribute("Rest").Position.Y*scale
					assert(delta>=-.0001)
					if delta<.0001 then grounded+=1 end
				end
			end
			assert(mode=="run" or grounded>=3)
		end
	end
end
print("2880 Emberwing pose samples passed")
