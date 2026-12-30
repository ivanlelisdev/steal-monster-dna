-- Run in a Studio play client. Check the actual animated cap corners, including the release lift.
local chamber = require(game.Players.LocalPlayer.PlayerScripts.Lab.CloneChamber)
local stage = Instance.new("Frame")
for _, mode in {"Liquid", "Storm", "Forge"} do
	local update, release = chamber(stage, mode)
	local view = stage[mode]
	local camera = view.CurrentCamera
	for _, locked in {false, true} do
		update(locked)
		for _, part in view:GetDescendants() do
			if not part:IsA("BasePart") or math.abs(part.Position.Y) < 2.5 then continue end
			local lift = if locked and part.Parent.Name == "Lid" then 1.6 else 0
			for x = -1, 1, 2 do
				for y = -1, 1, 2 do
					for z = -1, 1, 2 do
						local corner = part.CFrame * (part.Size * Vector3.new(x,y,z) / 2)
						local p = camera.CFrame:PointToObjectSpace(corner + Vector3.yAxis * lift)
						assert(math.abs(p.Y) < -p.Z * math.tan(math.rad(camera.FieldOfView / 2)), mode)
					end
				end
			end
		end
	end
	release()
	stage:ClearAllChildren()
end
stage:Destroy()
return "All chamber caps fit"
