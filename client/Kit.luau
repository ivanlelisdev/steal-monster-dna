local Tween = game:GetService("TweenService")
local K = {}
local rgb = Color3.fromRGB
K.ink = rgb(7, 14, 39)
K.panel = rgb(25, 41, 84)
K.green = rgb(101, 240, 56)
K.red = rgb(255, 65, 72)
K.gold = rgb(255, 193, 34)
K.blue = rgb(36, 186, 255)
K.violet = rgb(159, 93, 255)
local white = rgb(255, 255, 255)
function K.new(class, parent, props)
	local obj = Instance.new(class)
	for key, val in pairs(props) do
		obj[key] = val
	end
	obj.Parent = parent
	return obj
end
local new = K.new
function K.tween(obj, props, t)
	local tween = Tween:Create(obj, TweenInfo.new(t or 0.15, Enum.EasingStyle.Quad), props)
	tween:Play()
	return tween
end
K.num = require(game.ReplicatedStorage.Shared.Config).num
function K.box(parent, x, y, w, h, color, border)
	local f = new("Frame", parent, {
		Position = UDim2.fromOffset(x, y),
		Size = UDim2.fromOffset(w, h),
		BackgroundColor3 = color,
		BorderSizePixel = 0,
	})
	if border then
		new("UICorner", f, { CornerRadius = UDim.new(0, 7) })
		new("UIStroke", f, { Thickness = border, Color = K.ink })
	end
	return f
end
function K.shine(f)
	local g = new("UIGradient", f, {
		Rotation = 72,
		Color = ColorSequence.new({
			ColorSequenceKeypoint.new(0, white),
			ColorSequenceKeypoint.new(0.42, rgb(248, 249, 255)),
			ColorSequenceKeypoint.new(0.44, rgb(214, 223, 252)),
			ColorSequenceKeypoint.new(1, rgb(169, 165, 204)),
		}),
	})
	new(
		"UIStroke",
		f,
		{ ApplyStrokeMode = Enum.ApplyStrokeMode.Border, Thickness = 2, Color = white, Transparency = 0.55 }
	)
	return g
end
function K.label(parent, str, x, y, w, h, size, color)
	local l = new("TextLabel", parent, {
		BackgroundTransparency = 1,
		Position = UDim2.fromOffset(x, y),
		Size = UDim2.fromOffset(w, h),
		Font = Enum.Font.FredokaOne,
		TextColor3 = color or white,
		TextScaled = true,
		Text = str,
	})
	new("UITextSizeConstraint", l, { MaxTextSize = size or 22 })
	new("UIStroke", l, { Thickness = 2, Color = K.ink })
	return l
end
function K.button(parent, str, x, y, w, h, color, callback)
	local b = new("TextButton", parent, {
		Text = "",
		AutoButtonColor = false,
		AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.fromOffset(x + w / 2, y + h / 2),
		Size = UDim2.fromOffset(w, h),
		BackgroundColor3 = color,
		BorderSizePixel = 0,
	})
	new("UICorner", b, { CornerRadius = UDim.new(0, 7) })
	new("UIStroke", b, { Thickness = 4, Color = K.ink, ApplyStrokeMode = Enum.ApplyStrokeMode.Border })
	K.shine(b)
	local scale = new("UIScale", b, {})
	local function zoom(v)
		K.tween(scale, { Scale = v }, 0.09)
	end
	b.MouseEnter:Connect(function()
		zoom(1.045)
	end)
	b.MouseLeave:Connect(function()
		zoom(1)
	end)
	b.SelectionGained:Connect(function()
		zoom(1.045)
	end)
	b.SelectionLost:Connect(function()
		zoom(1)
	end)
	b.MouseButton1Down:Connect(function()
		zoom(0.94)
	end)
	b.MouseButton1Up:Connect(function()
		zoom(1)
	end)
	if callback then
		b.Activated:Connect(function()
			zoom(1)
			callback()
		end)
	end
	local label = K.label(b, str, 4, 3, w - 8, h - 6, 24)
	return b, label
end
K.icon = require(script.Parent:WaitForChild("Icons"))
local tags = game:GetService("CollectionService")
local variants = require(game.ReplicatedStorage.Shared.Config).mutations
local key = ColorSequenceKeypoint.new
local prism = ColorSequence.new({
	key(0, rgb(255,105,184)), key(.24,rgb(255,225,77)), key(.48,rgb(80,255,184)),
	key(.7,rgb(92,199,255)), key(.88,rgb(205,130,255)), key(1,rgb(255,105,184)),
})
local function styleName(text)
	local variant = variants[text:GetAttribute("Mutation")]
	if not variant or text:FindFirstChild("Sheen") then return end
	local base = variant.color:Lerp(white, .18)
	local rainbow = variant.name=="Rainbow" or variant.name=="Aurora" or variant.name=="Prismatic"
	text.TextColor3 = white
	local sheen = new("UIGradient", text, {
		Name = "Sheen", Rotation = 14,
		Color = if rainbow then prism else ColorSequence.new({
			key(0,base), key(.32,base), key(.45,base:Lerp(white,.48)),
			key(.51,white), key(.6,base:Lerp(white,.35)), key(.72,base), key(1,base),
		}),
	})
	if script.Parent:GetAttribute("Effects") ~= false then
		sheen.Offset = Vector2.new(-.8,0)
		Tween:Create(sheen,TweenInfo.new(1.65,Enum.EasingStyle.Sine,Enum.EasingDirection.InOut,-1,false,.7),
			{Offset=Vector2.new(.8,0)}):Play()
	end
end
function K.mutantName(text, mutation)
	if mutation and mutation ~= 1 then
		text:SetAttribute("Mutation", mutation)
		text:AddTag("MutationName")
	end
	return text
end
tags:GetInstanceAddedSignal("MutationName"):Connect(styleName)
for _,text in tags:GetTagged("MutationName") do styleName(text) end
script.Parent:GetAttributeChangedSignal("Effects"):Connect(function()
	for _,text in tags:GetTagged("MutationName") do
		local sheen = text:FindFirstChild("Sheen")
		if sheen then sheen:Destroy() end
		styleName(text)
	end
end)
return K
