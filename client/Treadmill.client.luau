local player = game.Players.LocalPlayer
local action = game.ReplicatedStorage:WaitForChild("Action")
local input = game:GetService("UserInputService")
local contact = require(game.ReplicatedStorage.Shared.BeltContact)
local runService = game:GetService("RunService")
local disconnect
local function unbind()
	if disconnect then disconnect() disconnect = nil end
end
local function bind(character)
	local root = character:WaitForChild("HumanoidRootPart")
	local hum = character:WaitForChild("Humanoid")
	local animator = hum:WaitForChild("Animator")
	if player.Character ~= character then return end
	unbind()
	local animate = character:FindFirstChild("Animate")
	local run = animate and animate:FindFirstChild("run")
	local clip = run and run:FindFirstChildOfClass("Animation")
	if not clip or clip.AnimationId == "" then
		clip = Instance.new("Animation")
		clip.AnimationId = hum.RigType == Enum.HumanoidRigType.R6 and "rbxassetid://180426354" or "rbxassetid://507767714"
	end
	local track = animator:LoadAnimation(clip)
	track.Name = "BeltRun"
	track.Priority = Enum.AnimationPriority.Action
	track.Looped = true
	local confirmed, blocked, predicted = false, false, nil
	local function update()
		local belt = player:GetAttribute("LabBelt")
		local mounted = root:GetAttribute("Training") == true
		if confirmed and not mounted then blocked = true end
		confirmed = mounted
		if blocked and belt and not contact(root.Position,belt,true) then blocked = false end
		-- Predict only the run pose. The server owns placement and rewards.
		if mounted then
			predicted = nil
		elseif not blocked and belt and contact(root.Position,belt,false) and hum.Health>0 then
			predicted = predicted or os.clock()
			if os.clock()-predicted > .85 then blocked = true predicted = nil end
		else
			predicted = nil
		end
		if mounted or predicted then
			if not track.IsPlaying then track:Play(.025,1,1.35) end
		elseif track.IsPlaying then
			track:Stop(.06)
		end
	end
	local connection = runService.PreAnimation:Connect(update)
	disconnect = function()
		connection:Disconnect()
		track:Destroy()
	end
	game:GetService("ContentProvider"):PreloadAsync({clip})
end
player.CharacterRemoving:Connect(unbind)
player.CharacterAdded:Connect(bind)
if player.Character then task.spawn(bind,player.Character) end
local last = -1
input.JumpRequest:Connect(function()
	local root = player.Character and player.Character:FindFirstChild("HumanoidRootPart")
	if root and root:GetAttribute("Training") and os.clock() - last > 0.3 then
		last = os.clock()
		action:FireServer("jumpOff")
	end
end)
