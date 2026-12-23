local player = game.Players.LocalPlayer
local action = game.ReplicatedStorage:WaitForChild("Action")
local input = game:GetService("UserInputService")
local track
local function stop()
	if track then
		track:Stop(0.1)
		track:Destroy()
		track = nil
	end
end
local function bind(character)
	local root = character:WaitForChild("HumanoidRootPart")
	local hum = character:WaitForChild("Humanoid")
	local animator = hum:WaitForChild("Animator")
	if character ~= player.Character then
		return
	end
	local function update()
		if character ~= player.Character then
			return
		end
		stop()
		if not root:GetAttribute("Training") then
			return
		end
		local animate = character:FindFirstChild("Animate")
		local run = animate and animate:FindFirstChild("run")
		local clip = run and run:FindFirstChildOfClass("Animation")
		if not clip or clip.AnimationId == "" then
			clip = Instance.new("Animation")
			clip.AnimationId = hum.RigType == Enum.HumanoidRigType.R6 and "rbxassetid://180426354"
				or "rbxassetid://507767714"
		end
		track = animator:LoadAnimation(clip)
		track.Priority = Enum.AnimationPriority.Action
		track.Looped = true
		track:Play(0.12, 1, 1.35)
	end
	root:GetAttributeChangedSignal("Training"):Connect(update)
	update()
end
player.CharacterRemoving:Connect(stop)
player.CharacterAdded:Connect(bind)
if player.Character then
	task.spawn(bind, player.Character)
end
local last = -1
input.JumpRequest:Connect(function()
	local root = player.Character and player.Character:FindFirstChild("HumanoidRootPart")
	if root and root:GetAttribute("Training") and os.clock() - last > 0.3 then
		last = os.clock()
		action:FireServer("jumpOff")
	end
end)
