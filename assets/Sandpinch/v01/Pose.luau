-- Rigid Pet8 pieces. Every frame starts at the imported joint, including after a scale change.
local CF = if game then CFrame else require("@lune/roblox").CFrame
local function rest(part, scale)
	return CF.new(part:GetAttribute("Rest").Position * scale)
end

return function(skin, base, scale, pose, t, step, weight)
	local gait = if step > 0 then math.clamp(weight, 0, 1) else 0
	local phase = t * step
	local strike = if pose == "attack" or pose == "slam" then math.sin(t * 5)^2 else 0
	local cheer = if pose == "celebrate" then math.sin(t * 4)^2 else 0
	local breath = math.sin(t * 2.5)
	local twist = if pose == "extract" then .026 * math.sin(t * 17) else 0
	skin.Body:PivotTo(base * rest(skin.Body, scale))
	skin.Head:PivotTo(base * rest(skin.Head, scale) * CF.Angles(.018 * breath - .04 * strike, twist, 0))
	skin.Tail:PivotTo(base * rest(skin.Tail, scale) * CF.Angles(-.035 * breath - .09 * strike, 0, .04 * math.sin(t * 2)))
	for _, side in {"Left", "Right"} do
		local sign = if side == "Left" then 1 else -1
		for _, prefix in {"", "Arm", "Rear"} do
			local leg = skin[prefix .. side]
			local tripod = if prefix == "Arm" then -sign else sign
			local lift = math.max(0, tripod * math.cos(phase))^2 * .11 * gait
			local yaw = sign * tripod * math.sin(phase) * gait * .12
			leg:PivotTo(base * rest(leg, scale) * CF.new(0, lift * scale, 0) * CF.Angles(0, yaw, 0))
		end
		local claw, finger = skin["Claw" .. side], skin["Pincer" .. side]
		local shoulder = rest(claw, scale)
		local raise = .014 * (1 + breath) + .11 * strike + .17 * cheer
		local hand = base * shoulder * CF.Angles(raise, sign * .05 * strike, 0)
		claw:PivotTo(hand)
		finger:PivotTo(hand * shoulder:Inverse() * rest(finger, scale) * CF.Angles(0, 0, sign * .16 * strike))
	end
end
