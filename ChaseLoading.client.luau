local art = "rbxassetid://91908241130207"
local first = game:GetService("ReplicatedFirst")
local player = game:GetService("Players").LocalPlayer
local gui = player:WaitForChild("PlayerGui")
local screen = Instance.new("ScreenGui")
screen.Name = "ChaseLoading"
screen.ResetOnSpawn = false
screen.DisplayOrder = 1000
screen.IgnoreGuiInset = true

local ink = Color3.fromRGB(5, 4, 10)
local white = Color3.new(1, 1, 1)
local function box(class, parent, x, y, w, h, color)
	local item = Instance.new(class)
	item.Size = UDim2.fromScale(w, h)
	item.Position = UDim2.fromScale(x, y)
	item.BorderSizePixel = 0
	item.BackgroundColor3 = color
	item.Parent = parent
	return item
end
local function pill(parent, x, y, w, h, color)
	local frame = box("Frame", parent, x, y, w, h, color)
	Instance.new("UICorner", frame).CornerRadius = UDim.new(0.5, 0)
	return frame
end
local function caption(item, text)
	item.Font = Enum.Font.FredokaOne
	item.TextColor3 = white
	item.Text = text
	item.TextScaled = true
	item.BackgroundTransparency = 1
	local outline = Instance.new("UIStroke", item)
	outline.Color = ink
	outline.Thickness =
		math.clamp(workspace.CurrentCamera and workspace.CurrentCamera.ViewportSize.Y * 0.005 or 2, 2, 5)
end
local function gradient(item, top, bottom)
	local g = Instance.new("UIGradient", item)
	g.Rotation = 90
	g.Color = ColorSequence.new(top, bottom)
end

local image = box("ImageLabel", screen, 0, 0, 1, 1, Color3.fromRGB(6, 15, 48))
image.Image = art
-- Fill common landscape screens while limiting distortion on tablets and ultrawide displays.
image.ScaleType = Enum.ScaleType.Stretch
image.AnchorPoint = Vector2.new(0.5, 0.5)
image.Position = UDim2.fromScale(0.5, 0.5)
local aspect = Instance.new("UIAspectRatioConstraint", image)
local function fit()
	local size = screen.AbsoluteSize
	aspect.AspectRatio = math.clamp(size.X / math.max(size.Y, 1), 1.55, 2.1)
end
screen:GetPropertyChangedSignal("AbsoluteSize"):Connect(fit)
fit()
image.Active = true
local frame = pill(image, 0.03, 0.887, 0.486, 0.08, ink)
local ring = pill(frame, 0.007, 0.075, 0.986, 0.85, white)
local track = pill(ring, 0.006, 0.075, 0.988, 0.85, Color3.fromRGB(5, 23, 65))
local fill = pill(track, 0, 0, 0, 1, white)
gradient(fill, Color3.fromRGB(92, 255, 255), Color3.fromRGB(0, 218, 231))
local status = box("TextLabel", image, 0.034, 0.822, 0.48, 0.059, ink)
status.TextXAlignment = Enum.TextXAlignment.Left
caption(status, "Loading plaza")
local percent = box("TextLabel", track, 0, 0.085, 0.98, 0.83, ink)
percent.TextXAlignment = Enum.TextXAlignment.Right
caption(percent, "0%")
local button = pill(image, 0, 0, 0.19, 0.104, ink)
button.AnchorPoint = Vector2.new(1, 1)
button.Position = UDim2.fromScale(0.968, 0.974)
local minimum = Instance.new("UISizeConstraint", button)
minimum.MinSize = Vector2.new(90, 44)
local face = pill(button, 0.018, 0.06, 0.964, 0.88, white)
gradient(face, Color3.fromRGB(255, 195, 0), Color3.fromRGB(255, 102, 0))
local skip = box("TextButton", button, 0, 0, 1, 1, ink)
skip.Name = "Skip"
caption(skip, "SKIP")
local padding = Instance.new("UIPadding", skip)
padding.PaddingTop = UDim.new(0.16, 0)
padding.PaddingBottom = UDim.new(0.16, 0)
local function finish()
	if screen.Parent then
		screen:Destroy()
	end
end
skip.Activated:Connect(finish)
skip.InputBegan:Connect(function(input)
	if input.UserInputType == Enum.UserInputType.MouseButton1 or input.UserInputType == Enum.UserInputType.Touch then
		face.Rotation = 180
	end
end)
skip.InputEnded:Connect(function()
	face.Rotation = 0
end)
screen.Parent = gui
first:RemoveDefaultLoadingScreen()

-- Only optional visuals can time out. Skip leaves the normal join tasks running.
local started = os.clock()
local progress = 0
while screen.Parent do
	local dt = game:GetService("RunService").Heartbeat:Wait()
	if not screen.Parent then
		break
	end
	local island = workspace:FindFirstChild("Island")
	local hud = gui:FindFirstChild("Splice")
	local character = player.Character
	local optionalTimeout = os.clock() - started >= 8
	local target = 0
	if image.IsLoaded or optionalTimeout then
		target += 15
	end
	if game:IsLoaded() then
		target += 10
	end
	if character and character:FindFirstChild("HumanoidRootPart") and character:FindFirstChildOfClass("Humanoid") then
		target += 15
	end
	if hud and hud:GetAttribute("Ready") then
		target += 20
	end
	if island and island:FindFirstChild("Zone1") then
		target += 15
	end
	if island and (island:FindFirstChild("Landscape1") or optionalTimeout) then
		target += 25
	end
	if optionalTimeout and target < 100 then
		status.Text = if hud and hud:GetAttribute("Ready") then "Entering plaza" else "Waiting for player data"
	end
	progress = math.max(progress, math.min(target, progress + dt * 110))
	fill.Size = UDim2.fromScale(progress / 100, 1)
	percent.Text = math.floor(progress) .. "%"
	if progress >= 100 then
		task.wait(0.15)
		finish()
	end
end
