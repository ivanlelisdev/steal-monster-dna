-- The head carries both ear roots and the jaw. Rebuild from Rest to avoid drift on turns.
local CF = if game then CFrame else require("@lune/roblox").CFrame
local function rest(part, scale)
	return CF.new(part:GetAttribute("Rest").Position * scale)
end

return function(skin, base, scale, pose, t, step, weight)
	local gait = if step > 0 then math.clamp(weight, 0, 1) else 0
	local phase = t * step
	local strike = if pose == "attack" or pose == "slam" then math.sin(5*t)^2 else 0
	local cheer = if pose == "celebrate" then math.sin(4*t)^2 else 0
	local shake = if pose == "extract" then .035 * math.sin(17*t) else 0
	local breath = math.sin(2.5*t)
	local sleep = pose == "sleep"
	local bob = .025 * gait * math.sin(phase)^2
	local root = base * CF.new(0, bob * scale, 0)
	skin.Body:PivotTo(root * rest(skin.Body, scale))
	local neck = rest(skin.Head, scale)
	local nod = if sleep then -.13 else .025 * breath + .06 * cheer - .12 * strike
	local head = root * neck * CF.Angles(nod, shake, 0)
	skin.Head:PivotTo(head)
	local face = head * neck:Inverse()
	local gape = if sleep then 0 else math.max(strike, cheer, gait * .45)
	skin.Jaw:PivotTo(face * rest(skin.Jaw, scale) * CF.Angles(-.46 * gape, 0, 0))
	local wag = (if sleep then .03 else .15 + .13 * gait + .19 * cheer) * math.sin(5*t)
	skin.Tail:PivotTo(root * rest(skin.Tail, scale) * CF.Angles(-.06 * breath, wag, 0))
	for _, side in {"Left", "Right"} do
		local sign = if side == "Left" then 1 else -1
		local ear = skin["Ear"..side]
		local tilt = .03 * math.sin(3*t+sign) + .08 * strike
		ear:PivotTo(face * rest(ear, scale) * CF.Angles(.09 * gait, 0, -sign * tilt))
		for _, prefix in {"", "Rear"} do
			local leg = skin[prefix..side]
			local diagonal = if prefix == "" then sign else -sign
			local lift = .093 * math.max(0, diagonal * math.cos(phase)) * gait
			local stride = (if step == 12 then .13 else .095) * diagonal * math.sin(phase) * gait
			leg:PivotTo(base * rest(leg, scale) * CF.new(0, lift * scale, stride * scale))
		end
	end
end
