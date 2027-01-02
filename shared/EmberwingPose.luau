-- Each part rotates about the imported hinge, inheriting its parent's full motion.
local CF = if game then CFrame else require("@lune/roblox").CFrame
local function hinge(parent, part, scale, rotation)
	local offset = CF.new(part:GetAttribute("Rest").Position * scale)
	local pivot = parent * offset * rotation
	part:PivotTo(pivot)
	return pivot * offset:Inverse()
end

local pairsOfLegs = {"", "Mid", "Rear"}
return function(skin, base, scale, pose, t, step, weight)
	local gait = if step > 0 then math.clamp(weight,0,1) else 0
	local air = if step == 12 then gait else 0
	local stride = gait - air
	local strike = if pose == "attack" or pose == "slam" then math.sin(5*t)^2 else 0
	local cheer = if pose == "celebrate" then math.sin(4*t)^2 else 0
	local rest = pose == "sleep"
	local beat = math.sin(12*t)
	local root = base * CF.new(0, air*scale*(.45+.06*beat), 0)
	hinge(root,skin.Body,scale,CF.identity)
	hinge(root,skin.Abdomen,scale,CF.Angles(.04*math.sin(3*t)+.11*air,0,0))
	local nod = if rest then -.12 else .045*math.sin(3*t)-.19*strike+.09*cheer
	local head = hinge(root,skin.Head,scale,CF.Angles(nod,if pose=="extract" then .05*beat else 0,0))
	hinge(head,skin.Crest,scale,CF.Angles(0,0,.08*math.sin(6*t)))
	for _,side in {"Left","Right"} do
		local sign = if side=="Left" then 1 else -1
		hinge(head,skin["Jaw"..side],scale,CF.Angles(0,0,sign*.52*strike))
		local flap = if rest then -.18 else .05*math.sin(3*t)+(.43*air+.16*cheer)*beat+.14*strike
		hinge(root,skin["Wing"..side],scale,CF.Angles(0,0,sign*flap))
		hinge(root,skin["Fan"..side],scale,CF.Angles(0,0,sign*.76*flap))
		for j,prefix in pairsOfLegs do
			local phase = if j==2 then -sign else sign
			local lift = math.max(0,phase*math.cos(t*step))*stride
			local swing = sign*phase*.17*math.sin(t*step)*stride
			local hip = hinge(root,skin[prefix.."Hip"..side],scale,CF.Angles(0,swing,0))
			local knee = hinge(hip,skin[prefix..side],scale,CF.Angles(0,0,sign*(.19*lift+.38*air)))
			hinge(knee,skin[prefix.."Foot"..side],scale,CF.Angles(.29*air,0,0))
		end
	end
end
