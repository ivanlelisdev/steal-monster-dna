local K = require(script.Parent.Kit)
local C = require(game.ReplicatedStorage.Shared.Config)
local tween = game:GetService("TweenService")
local white = Color3.new(1,1,1)
local mint = Color3.fromHex("52FFCA")

return function(hud,sample,effects,play)
	local rarity = C.rarities[sample.rarity]
	local accent = rarity.color:Lerp(white,.23)
	local stage = K.new("Frame",hud,{
		Name="EscapeReward", BackgroundTransparency=1, ZIndex=18,
		AnchorPoint=Vector2.new(.5,0), Position=UDim2.fromScale(.5,.06), Size=UDim2.fromOffset(500,220),
	})
	local scale=K.new("UIScale",stage,{Scale=effects and .35 or 1})
	if effects then
		tween:Create(scale,TweenInfo.new(.4,Enum.EasingStyle.Back,Enum.EasingDirection.Out),{Scale=1}):Play()
		for i=1,28 do
			local theta=i*math.pi/14
			local spark=K.box(stage,246,100,8,16,({mint,accent,K.gold,white})[i%4+1])
			spark.Rotation=math.deg(theta)
			local k=.8+.2*math.sin(i*5)
			K.tween(spark,{Position=UDim2.fromOffset(246+330*k*math.cos(theta),100+149*k*math.sin(theta)),
				Rotation=360+spark.Rotation,BackgroundTransparency=1},1.1)
		end
	end
	local function plate(x,y,w,h,color,stroke)
		local f=K.box(stage,x,y,w,h,color,3)
		f.UICorner.CornerRadius=UDim.new(0,18)
		f.UIStroke.Color=stroke
		return f
	end
	for _,s in {-1,1} do
		for i=1,3 do
			local wing=plate(250+s*(201+i*10)-28,58+i*15,56,9,i==1 and mint or accent,K.ink)
			wing.Rotation=-s*14
		end
	end
	local body=plate(44,40,412,139,Color3.fromHex("102957"),mint)
	K.new("UIGradient",body,{Rotation=90,Color=ColorSequence.new(white,Color3.fromRGB(70,85,117))})
	local crest=plate(212,5,76,76,Color3.fromHex("073454"),mint)
	crest.Rotation=45
	local dna=K.icon(stage,"DNA")
	dna.Size,dna.Position=UDim2.fromOffset(86,86),UDim2.fromOffset(207,0)
	for _,x in {147,318} do
		K.box(stage,x+10,55,14,14,K.gold).Rotation=45
		K.box(stage,x+14,59,6,6,white).Rotation=45
	end
	local title=K.label(stage,"DNA SECURED!",34,76,432,62,54)
	title.UIStroke.Thickness=4
	K.new("UIGradient",title,{Rotation=90,Color=ColorSequence.new(white,mint)})
	K.label(stage,string.upper(C.zones[sample.zone].name).."   /   ESCAPE SUCCESSFUL",50,132,400,26,18,mint)
	local chip=plate(70,164,360,49,K.ink,accent)
	K.label(chip,rarity.name.." DNA",4,4,151,41,23,accent)
	K.box(chip,156,10,2,29,accent)
	K.label(chip,string.format("%.2f× Mutation Luck",sample.luck),164,4,190,41,20,K.green)
	play(1.23)
	task.delay(.15,function() if stage.Parent then play(1.82) end end)
	task.delay(2.25,function()
		if not stage.Parent then return end
		if effects then
			K.tween(stage,{Position=UDim2.fromScale(.5,-.5)},.32)
			task.wait(.33)
		end
		stage:Destroy()
	end)
end
