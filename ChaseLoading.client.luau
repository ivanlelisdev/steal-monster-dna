-- Activate after the approved chase illustration has a Roblox image ID.
local art = script:GetAttribute("ChaseImage")
if not art or art == "" then
	return
end

local first = game:GetService("ReplicatedFirst")
local player = game:GetService("Players").LocalPlayer
local gui = player:WaitForChild("PlayerGui")
local screen = Instance.new("ScreenGui")
screen.Name = "ChaseLoading"
screen.ResetOnSpawn = false
screen.DisplayOrder = 1000
screen.IgnoreGuiInset = true

local navy = Color3.fromRGB(6, 15, 48)
local function create(kind, parent, size, pos, color)
	local item = Instance.new(kind)
	item.Size = size
	item.Position = pos
	item.BorderSizePixel = 0
	item.BackgroundColor3 = color
	item.Parent = parent
	return item
end
local function round(item, stroke)
	Instance.new("UICorner", item).CornerRadius = UDim.new(0, 16)
	if stroke then
		local line = Instance.new("UIStroke", item)
		line.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
		line.Color = navy
		line.Thickness = 4
	end
end
local function caption(item, text)
	item.Font = Enum.Font.FredokaOne
	item.TextColor3 = Color3.new(1, 1, 1)
	item.Text = text
	item.TextScaled = true
	Instance.new("UITextSizeConstraint", item).MaxTextSize = 30
	local outline = Instance.new("UIStroke", item)
	outline.Color = navy
	outline.Thickness = 2
end

local image = create("ImageLabel", screen, UDim2.fromScale(1, 1), UDim2.new(), navy)
image.ScaleType = Enum.ScaleType.Fit
image.Image = art
local title = create("TextLabel", image, UDim2.fromScale(0.41, 0.09), UDim2.fromScale(0.05, 0.085), navy)
title.BackgroundTransparency = 1
title.TextXAlignment = Enum.TextXAlignment.Left
caption(title, "STEAL MONSTER DNA")
title.Font = Enum.Font.GothamBlack
title.UITextSizeConstraint.MaxTextSize = 64
local bar = create("Frame", image, UDim2.new(0.48, 0, 0, 32), UDim2.new(0.06, 0, 0.94, -32), navy)
round(bar, true)
local fill = create("Frame", bar, UDim2.fromScale(0, 1), UDim2.new(), Color3.fromRGB(28, 224, 255))
round(fill)
local status = create("TextLabel", bar, UDim2.new(1, 0, 0, 30), UDim2.fromOffset(0, -37), navy)
status.BackgroundTransparency = 1
status.TextXAlignment = Enum.TextXAlignment.Left
caption(status, "Loading plaza")
local percent = create("TextLabel", bar, UDim2.fromScale(1, 0.86), UDim2.fromScale(-0.04, 0.07), navy)
percent.BackgroundTransparency = 1
percent.TextXAlignment = Enum.TextXAlignment.Right
caption(percent, "0%")
local skip =
	create("TextButton", image, UDim2.new(0.21, 0, 0, 48), UDim2.new(0.73, 0, 0.94, -48), Color3.fromRGB(255, 161, 0))
round(skip, true)
caption(skip, "SKIP")
local function finish()
	if screen.Parent then
		screen:Destroy()
	end
end
skip.Activated:Connect(finish)
screen.Parent = gui
first:RemoveDefaultLoadingScreen()
task.delay(5, finish)

-- Count join milestones, never block gameplay on optional background content.
while screen.Parent do
	local island = workspace:FindFirstChild("Island")
	local count = 0
	for _, ready in
		{
			game:IsLoaded(),
			island ~= nil,
			player.Character ~= nil,
			gui:FindFirstChild("Splice") ~= nil,
			island ~= nil and island:FindFirstChild("Zone1") ~= nil,
		}
	do
		if ready then
			count += 1
		end
	end
	fill.Size = UDim2.fromScale(count / 5, 1)
	percent.Text = tostring(count * 20) .. "%"
	if count == 5 then
		finish()
		break
	end
	task.wait(0.1)
end
