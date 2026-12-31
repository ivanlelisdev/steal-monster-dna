local K = require(script.Parent.Kit)
local capsule = require(script.Parent.Capsule)
local C = require(game.ReplicatedStorage.Shared.Config)
local Models = require(game.ReplicatedStorage.Shared.Models)
local player = game.Players.LocalPlayer
local UIS = game:GetService("UserInputService")
local GS = game:GetService("GuiService")
local box, label, button = K.box, K.label, K.button
local function center(f, y)
	f.AnchorPoint = Vector2.new(.5,0)
	f.Position = UDim2.new(.5,0,0,y)
	return f
end

return function(hud,send,preview,dna,index,panel,play)
	local cyan,navy = Color3.fromHex("32F4FF"),Color3.fromHex("042239")
	local function edge(f,c,t)
		local s=f:FindFirstChildOfClass("UIStroke") or K.new("UIStroke",f,{})
		s.Color,s.Thickness=c,t
		return f
	end
	local function glass(parent,x,y,w,h)
		local f=edge(box(parent,x,y,w,h,navy,2),cyan,2)
		f.UICorner.CornerRadius=UDim.new(0,15)
		K.new("UIGradient",f,{Rotation=90,Color=ColorSequence.new(Color3.fromRGB(255,255,255),Color3.fromRGB(140,170,195))})
		local line=box(f,0,0,math.floor(w*.42),3,cyan)
		line.Position=UDim2.fromScale(.29,0)
		return f
	end
	local bar=center(glass(hud,0,0,424,80),9)
	K.new("UIScale",bar,{Scale=1.35})
	bar.Name,bar.Visible,bar.ZIndex="Research",false,14
	local badge=edge(box(bar,13,17,45,45,navy,2),cyan,2)
	badge.Rotation=45
	local icon=K.icon(badge,"DNA")
	icon.AnchorPoint=Vector2.one*.5
	icon.Position=UDim2.fromScale(.5,.5)
	icon.Rotation=-45
	icon.Size=UDim2.fromOffset(43,43)
	local taskName=label(bar,"",73,3,246,28,22)
	local tip=label(bar,"",73,30,340,23,19,Color3.fromHex("B8F8FF"))
	taskName.TextXAlignment,tip.TextXAlignment=Enum.TextXAlignment.Left,Enum.TextXAlignment.Left
	local step=label(bar,"",315,3,58,28,18,cyan)
	local track=edge(box(bar,74,59,329,11,K.ink,1),Color3.fromHex("127993"),1)
	local fill=edge(box(track,0,0,0,11,cyan,1),cyan,1)
	K.shine(fill)
	local stage,state,held,arrival,finished
	local choosing,skip,picker,route,vial,update
	local leave=button(bar,"Skip",374,5,43,23,navy,function()
		if state.rookie==1 then skip,choosing=true,true else send("skipGuide") end
	end)
	local shade=box(hud,0,0,0,0,K.ink)
	shade.Name,shade.ZIndex,shade.Visible="Spotlight",12,false
	local masks={}
	for i=1,4 do
		local f=box(shade,0,0,0,0,Color3.fromHex("010717"))
		f.BackgroundTransparency,f.Active=.26,true
		masks[i]=f
	end
	local ring=edge(box(shade,0,0,0,0,cyan,3),cyan,3)
	ring.ZIndex,ring.BackgroundTransparency=2,1
	ring.UICorner.CornerRadius=UDim.new(0,15)
	local halo=edge(box(ring,-4,-4,0,0,cyan,3),cyan,6)
	halo.Size,halo.BackgroundTransparency=UDim2.new(1,8,1,8),1
	halo.UIStroke.Transparency=.78
	halo.UICorner.CornerRadius=UDim.new(0,19)
	for _,side in {-1,1} do
		local tick=box(ring,0,0,14,4,cyan)
		tick.Position=UDim2.new((side+1)/2,-7, .5,-2)
	end
	do
		local glow=edge(box(ring,0,0,0,0,cyan,2),cyan,1)
		glow.BackgroundTransparency=1
		glow.Size=UDim2.new(1,18,1,18)
		glow.Position=UDim2.fromOffset(-9,-9)
		glow.UICorner.CornerRadius=UDim.new(1,0)
		glow.UIStroke.Transparency=.5
	end
	local pointer=label(ring,"▼",0,0,42,34,32,cyan)
	local function mask(i,x,y,w,h)
		masks[i].Position=UDim2.fromOffset(x,y)
		masks[i].Size=UDim2.fromOffset(w,h)
	end
	local target
	local function spotlight(now)
		if not target or not target:IsDescendantOf(hud) then shade.Visible=false return end
		local scale=hud.UIScale.Scale
		local pos=(target.AbsolutePosition-hud.AbsolutePosition)/scale
		local size=target.AbsoluteSize/scale
		local w,h=hud.Size.X.Offset,hud.Size.Y.Offset
		local x,y=pos.X-5,pos.Y-5
		local a,b=size.X+10,size.Y+10
		mask(1,-100,-100,w+200,y+100)
		mask(2,-100,y+b,w+200,h-y-b+100)
		mask(3,-100,y,x+100,b)
		mask(4,x+a,y,w-x-a+100,b)
		ring.Position,ring.Size=UDim2.fromOffset(x,y),UDim2.fromOffset(a,b)
		pointer.Position=UDim2.new(.5,-21,0,-40+4*math.sin(now*5))
		ring.UIStroke.Thickness=3+math.sin(now*5)
		shade.Visible=true
	end
	local arrow=edge(label(hud,"",0,0,142,32,20),K.gold,2)
	arrow.UIStroke.ApplyStrokeMode=Enum.ApplyStrokeMode.Border
	arrow.Visible=false
	arrow.AnchorPoint=Vector2.one*.5
	arrow.BackgroundTransparency=.04
	arrow.BackgroundColor3=K.ink
	K.new("UICorner",arrow,{CornerRadius=UDim.new(1,0)})
	local pin=box(arrow,0,0,62,54,K.gold)
	pin.BackgroundTransparency=1
	for _,side in {-1,1} do
		local a=box(pin,25+side*10,16,12,36,K.gold,2)
		a.Rotation=side*42
	end
	box(pin,25,3,12,34,K.gold,2)
	box(pin,26,22,10,18,K.gold)
	local backdrop=box(hud,-100,-100,0,0,K.ink)
	backdrop.Size=UDim2.new(1,200,1,200)
	backdrop.BackgroundTransparency,backdrop.ZIndex,backdrop.Visible=.32,11,false
	backdrop.Active=true
	local pets={}
	local function selectStarter()
		local f=center(glass(hud,0,0,632,334),0)
		f.Position=UDim2.fromScale(.5,.59)
		f.AnchorPoint=Vector2.one*.5
		f.Name,f.ZIndex="ChooseStarter",15
		label(f,"Choose your starter",8,7,616,40,34)
		label(f,"All earn $5/s  •  Includes your $500 Day 1 grant",10,49,612,25,19,cyan)
		for i,id in {1,3,4} do
			local card=glass(f,15+(i-1)*204,85,193,232)
			local aura=box(card,16,22,161,101,cyan)
			aura.BackgroundTransparency=.77
			K.new("UIGradient",aura,{Rotation=90,Transparency=NumberSequence.new(1,0)})
			local base=edge(box(card,14,108,165,32,navy,2),cyan,1)
			base.UICorner.CornerRadius=UDim.new(1,0)
			base.BackgroundTransparency=.4
			local pad=edge(box(card,26,114,141,22,navy,2),cyan,2)
			pad.UICorner.CornerRadius=UDim.new(1,0)
			local vp=preview(card,id,1,2,-2,189,140,1)
			vp.Name="Starter"
			pets[i]=vp:FindFirstChildOfClass("Model")
			label(card,C.creatures[id].name,3,137,187,35,27)
			local choose=button(card,"FREE",31,178,131,42,K.green,function()
				send(skip and "skipStarter" or "starter",id)
			end)
			choose.Name=C.creatures[id].name
			
		end
		return f
	end
	local pieces={}
	local destination,tint,tag
	local function clearRoute()
		destination=nil
		if route then route:Destroy() end
		table.clear(pieces)
		route,vial,update = nil,nil,nil
		arrow.Visible = false
	end
	local function path(root, goal, color, name, now)
		if not route then
			route = K.new("Folder",workspace,{Name="PersonalRoute"})
		end
		local flat=Vector3.new(1,0,1)
		local start=root.Position*flat
		local delta=goal*flat-start
		local dist=delta.Magnitude
		local bend=stage==6 and start.Z>10 and math.abs(start.X)>55 and Vector3.new(0,0,22) or goal*flat
		local first=(bend-start).Magnitude
		local last=(goal*flat-bend).Magnitude
		dist=first+last
		local count=math.max(0,math.floor((dist-1)/3.4))
		local function segment(a,b)
			return CFrame.lookAt(a,b)+Vector3.yAxis*.32
		end
		local straight=first>.01 and segment(start,bend)
		local turn=last>.01 and segment(bend,goal*flat)
		for n=1,count do
			local offset=dist-1.4-(count-n)*3.4
			local aim=if offset<=first then straight*CFrame.new(0,0,-offset) else turn*CFrame.new(0,0,first-offset)
			local gold=color:Lerp(Color3.new(1,1,1),.16+.15*math.cos(now*6+count-n))
			for j=1,4 do
				local i=(n-1)*4+j
				local p=pieces[i]
				if not p then
					p=K.new("Part",route,{Name="Chevron",Size=Vector3.new(.66,.22,2.1),
						Anchored=true,CanCollide=false,CanTouch=false,CanQuery=false,CastShadow=false,Material=Enum.Material.Neon})
					pieces[i]=p
				end
				local rim,side=j>2,j%2==0 and 1 or -1
				p.CFrame=aim*CFrame.new(.69*side,rim and 0 or .14,rim and .19 or 0)*CFrame.Angles(0,side*.7,0)
				p.Color=rim and Color3.fromRGB(133,65,6) or gold
				p.Transparency=0
			end
		end
		for i=count*4+1,#pieces do pieces[i].Transparency=1 end
		local cam = workspace.CurrentCamera
		local point, on = cam:WorldToScreenPoint(goal+Vector3.yAxis*(stage==4 and 0 or 3))
		local w,h = hud.Size.X.Offset,hud.Size.Y.Offset
		local x,y = point.X/hud.UIScale.Scale,point.Y/hud.UIScale.Scale
		if not on then
			local localDir = cam.CFrame:VectorToObjectSpace(delta)
			x,y = localDir.X>0 and w or 0,h*.48
		end
		if stage==4 and on then y-=58 end
		arrow.Position = UDim2.fromOffset(math.clamp(x,80,w-80),math.clamp(y,201,h-125))
		arrow.Text = math.ceil(dist).." studs"
		arrow.UIStroke.Color=color
		arrow.Visible=not (on and stage==4 and (root.Position-goal).Magnitude<=16)
		pin.Rotation=on and 0 or x==0 and 90 or -90
		pin.Position=UDim2.new(.5,-31,0,-58+4*math.sin(now*4))
		for _,piece in pin:GetChildren() do piece.BackgroundColor3=color end
		if stage==1 then
			if not vial then vial=K.new("Folder",route,{}) update=capsule(vial) end
			update(CFrame.new(goal+Vector3.yAxis*(.2*math.sin(now*3))),K.gold,.6,now,.3,1.3)
		elseif vial then vial:Destroy() vial,update=nil,nil end
	end
	local function animate()
		local now=os.clock()
		backdrop.Visible=picker~=nil and picker.Visible
		if picker and picker.Visible then
			for _,model in pets do Models.animate(model,"idle",now) end
		end
		if destination and held and held.Parent then path(held,destination,tint,tag,now) end
		spotlight(now)
	end
	local function display(n,title,detail,focus,goal,name,color)
		if stage~=n then
			K.tween(fill,{Size=UDim2.fromOffset(329*math.min(n/10,1),11)},.25)
			-- Chase, escape and the clone already have their own downbeats.
			if n <= 6 or n == 11 then
				play(0.92 + n*.06,"ping",.32)
				if n==3 or n==6 or n==11 then task.delay(.14,play,1.65,"ping",.35) end
			elseif n==7 and not extracting then
				play(1.25,"lock",.32)
			end
		end
		stage=n
		taskName.Text,tip.Text=title,detail
		step.Text=n>10 and "DONE" or n.." / 10"
		leave.Visible=n<=10 and not skip
		target=focus
		if focus and UIS.GamepadEnabled and GS.SelectedObject~=focus then GS.SelectedObject=focus end
		if goal then destination,tint,tag=goal,color or K.gold,name else clearRoute() end
	end
	local function tick(d,root,near,extracting,chasing,active,sidebar)
		local was = state
		state,held = d,root
		if was and was.rookie==1 and d.rookie==4 then
			arrival=os.clock()
			local home=player:GetAttribute("LabSpawn")
			if home and root then
				local eye=workspace.CurrentCamera
				eye.CFrame=CFrame.lookAt(root.Position+Vector3.new(8,7,-5),home+Vector3.new(-22,0,14))
			end
		end
		if was and (was.rookie==5 or was.rookie==4) and d.rookie==6 and root then
			workspace.CurrentCamera.CFrame=CFrame.lookAt(root.Position+Vector3.new(0,6,12),root.Position)
		end
		if was and was.rookie==10 and d.graduated and not was.graduated then finished=os.clock()+3 end
		local guided = d.rookie and d.rookie>0
		local spawn = player:GetAttribute("LabSpawn")
		if finished and os.clock()>finished then finished=nil end
		local visible = not active and (not sidebar or d.rookie==9) and root and spawn
		target=nil
		bar.Position = UDim2.new(.5,0,extracting and 1 or 0,extracting and -126 or 8)
		bar.Visible = not not (visible and (guided or finished))
		
		if picker and (not visible or d.rookie~=1) then picker:Destroy() picker=nil table.clear(pets) end
		if not bar.Visible then clearRoute() return end
		if not guided and not finished then return end
		local now=os.clock()
		
		if finished then
			display(11,"DNA Hunter!","Next • Hunt again, fill your pen or collect all six.")
		elseif d.rookie==1 then
			local pos=spawn+Vector3.new(0,-1,-8)
			if not picker then
				picker=selectStarter()
				picker.Visible=false
			end
			if choosing or (root.Position-pos).Magnitude<5 then
				choosing=true
				if not picker.Visible then
					picker.Visible=true
					if UIS.GamepadEnabled then GS.SelectedObject=picker:FindFirstChildWhichIsA("TextButton",true) end
				end
				display(2,skip and "Skip training" or "Free starter",skip and "Choose your gift to skip training." or "Choose one companion to keep.")
			else
				display(1,"Welcome to the plaza!","Walk to the glowing starter capsule.",nil,pos,"Starter")
			end
		elseif d.rookie==4 then
			if arrival and now-arrival<2 then
				display(3,"Your first earner!","+$500 grant  •  Your starter now earns $5/s.")
			else
				local sign=player:GetAttribute("LabUpgrade")
				if stage~=4 and sign then
					local offset=Vector3.new(8,5,13)
					workspace.CurrentCamera.CFrame=CFrame.lookAt(root.Position+offset,root.Position)
				end
				local close=sign and (root.Position-sign).Magnitude<=16
				display(4,"Upgrade to Rally",close and "Tap the green Upgrade $500 sign." or "Follow the arrows to your treadmill.",nil,sign,"Upgrade")
			end
		elseif d.rookie==5 then
			local training=root:GetAttribute("Training")
			display(5,"Train for Grasslands",C.num(C.speed(d)).." / 5K speed  •  "..(training and "Training…" or "Step on the treadmill."),
				nil,if training then nil else player:GetAttribute("LabBelt"),"Train")
		elseif d.rookie==6 then
			if require(game.ReplicatedStorage.Shared.FieldCycle).phase(workspace:GetServerTimeNow()) then
				display(6,"Biomes closed","Wait for daylight to collect your DNA.")
			elseif chasing then
				display(8,"RUN! Escape the Gorilla","Follow blue arrows past the red line!",nil,Vector3.new(math.clamp(root.Position.X,-63,63),1,4),"Safety",K.blue)
			elseif extracting then
				display(7,"Extracting DNA","Stay near the pod to build up Luck.")
			elseif near then
				display(7,"Steal the DNA","Hold the prompt on the pod to extract DNA.")
			else
				local goal=Vector3.new(0,2.5,-68)
				display(6,"Find the marked DNA","Follow the gold arrows to the DNA pod.",nil,goal,"DNA")
			end
		elseif d.rookie==9 then
			display(9,"DNA secured!",sidebar and "Select your DNA to get your first clone." or "Open DNA to create a new mutant.",
				sidebar and panel:FindFirstChild("FreeClone",true) or dna)
		elseif d.rookie==10 then
			display(10,"Two discoveries!","Find your new mutants in the Grasslands Index.",index)
		end
	end
	return tick,animate
end

