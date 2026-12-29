local K = require(script.Parent.Kit)
local C = require(game.ReplicatedStorage.Shared.Config)
local makeClover = require(script.Parent.LuckClover)
local tween = game:GetService("TweenService")

local function ripple(color)
	local character = game.Players.LocalPlayer.Character
	local root = character and character:FindFirstChild("HumanoidRootPart")
	if not root then return end
	local surface = K.new("Part",workspace,{
		Name="EscapeWave", Anchored=true, CanCollide=false, CanTouch=false, CanQuery=false,
		Transparency=1, Size=Vector3.new(14,.02,14), Position=Vector3.new(root.Position.X,.12,root.Position.Z),
	})
	game:GetService("Debris"):AddItem(surface,1)
	local gui = K.new("SurfaceGui",surface,{Face=Enum.NormalId.Top,CanvasSize=Vector2.new(512,512),LightInfluence=0})
	local ring = K.box(gui,256,256,68,68,color,7)
	ring.AnchorPoint=Vector2.new(.5,.5)
	ring.BackgroundTransparency=1
	ring.UICorner.CornerRadius=UDim.new(.5,0)
	ring.UIStroke.Color=color
	K.tween(ring,{Size=UDim2.fromOffset(500,500)},.8)
	K.tween(ring.UIStroke,{Transparency=1,Thickness=2},.8)
end

return function(hud,sample,effects,play,target)
	local rarity = C.rarities[sample.rarity]
	local accent = rarity.color:Lerp(Color3.new(1,1,1),.22)
	local stage = K.new("Frame",hud,{
		Name="EscapeReward", BackgroundTransparency=1, ZIndex=18,
		AnchorPoint=Vector2.new(.5,0), Position=UDim2.fromScale(.5,.15), Size=UDim2.fromOffset(500,155),
	})
	local dna=K.icon(stage,"DNA")
	dna.Size,dna.Position=UDim2.fromOffset(94,94),UDim2.fromOffset(6,-6)
	local title=K.label(stage,'DNA <font color="#96FF93">SECURED!</font>',94,0,392,63,55)
	title.RichText=true
	title.UIStroke.Thickness=5
	local chip=K.box(stage,65,68,382,48,K.ink)
	K.new("UICorner",chip,{CornerRadius=UDim.new(.5,0)})
	K.label(chip,rarity.name.." DNA",8,4,152,40,26,accent)
	K.box(chip,164,10,2,28,accent)
	local holder=K.box(chip,183,8,36,40,K.ink)
	holder.BackgroundTransparency=1
	K.new("UIScale",holder,{Scale=.82})
	makeClover(holder)(1,0,0,false)
	K.label(chip,string.format("%.2f× Luck",sample.luck),218,4,154,40,26,K.green)
	if sample.closeCall then
		local line=K.label(stage,'<font color="#FFCF29">ϟ</font> Close Call'..(sample.rookie and "" or "  •  +10% clone speed"),30,119,440,34,23)
		line.RichText=true
		line.UIStroke.Thickness=3
	end
	if effects then
		local scale=K.new("UIScale",stage,{Scale=.65})
		tween:Create(scale,TweenInfo.new(.3,Enum.EasingStyle.Back,Enum.EasingDirection.Out),{Scale=1}):Play()
		ripple(accent)
	end
	play(1.23)
	task.delay(.15,function() if stage.Parent then play(1.82) end end)
	task.delay(2.25,function()
		if not stage.Parent then return end
		if effects then
			if target and target.Visible then
				local dest=(target.AbsolutePosition+target.AbsoluteSize/2-stage.AbsolutePosition)/hud.UIScale.Scale
				K.tween(dna,{Position=UDim2.fromOffset(dest.X-10,dest.Y-10),Size=UDim2.fromOffset(20,20)},.25)
				task.wait(.26)
				if not stage.Parent then return end
			end
			K.tween(stage,{Position=UDim2.fromScale(.5,-.5)},.28)
			task.wait(.3)
		end
		stage:Destroy()
	end)
end
