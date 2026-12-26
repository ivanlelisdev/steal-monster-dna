-- Studio Play client, one isolated arrival at a time.
local M = require(game.ReplicatedStorage.Shared.Models)
local fx = require(game.Players.LocalPlayer.PlayerScripts.Lab.EntranceFX)
local results = {}
for zone, hit in fx.hit do
	local m = M.make(30 + zone, 1)
	m:ScaleTo(if zone >= 4 then 6.8 else 3.4)
	m:PivotTo(CFrame.new(0, 0, -105))
	m:SetAttribute("Zone", zone)
	m:SetAttribute("Pose", "Attack")
	m.Parent = workspace
	local skin = assert(m:WaitForChild("Sculpt", 5))
	local count = #skin:GetDescendants()
	local start = workspace:GetServerTimeNow()
	m:SetAttribute("SpawnTime", start)
	m:AddTag("Guardian")
	local frames, impact, trails = 0, nil, 0
	repeat
		game:GetService("RunService").Heartbeat:Wait()
		local age = workspace:GetServerTimeNow() - start
		local folder = workspace:FindFirstChild("GuardianArrival")
		if folder and not impact then
			if folder:FindFirstChildWhichIsA("Sound", true) then impact = age end
			trails = 0
			for _, obj in folder:GetChildren() do
				if obj:IsA("Trail") then trails += 1 end
			end
		end
		frames += 1
		if age > 1.25 then m:SetAttribute("Pose", "Run") end
	until age > 1.65
	assert(trails >= 2, "missing trails "..zone)
	assert(impact and impact >= hit and impact < hit + 0.15, "impact "..zone)
	assert(not workspace:FindFirstChild("GuardianArrival"), "leaked FX")
	assert(#skin:GetDescendants() == count, "leaked socket")
	table.insert(results, {zone, impact, frames, trails})
	m:Destroy()
end
return results
