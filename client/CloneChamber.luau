local K=require(script.Parent.Kit)
local new=K.new
local V,CF=Vector3.new,CFrame.new
local rgb=Color3.fromHex
local white,steel,ink=rgb("f8fbff"),rgb("849aba"),rgb("10152c")
local function chamber(stage,mode)
	local wet,forge=mode=="Liquid",mode=="Forge"
	local shell=rgb(wet and "22aa78" or forge and "1748bc" or "34324a")
	local metal=wet and white or forge and rgb("ffa617") or ink
	local light=rgb(wet and "49fff8" or forge and "ffdc44" or "db65ff")
	local hot=rgb("ffb325")
	-- Keep the tube centered at y=281 and leave room for the lid's 1.6-stud lift.
	local view=new("ViewportFrame",stage,{Name=mode,Size=UDim2.fromOffset(600,500),Position=UDim2.fromOffset(0,31),
		BackgroundTransparency=1,Ambient=rgb("b6bfdb"),LightDirection=V(-1,-2,-1),LightColor=white,ZIndex=1})
	local camera=new("Camera",view,{FieldOfView=48,CFrame=CFrame.lookAt(V(0,1.15,15),Vector3.zero)})
	view.CurrentCamera=camera
	local front=view:Clone()
	front.Name="Glass"
	front.ZIndex=4
	front.CurrentCamera=camera
	front.Parent=stage
	local lid=new("Model",view,{Name="Lid"})
	local function piece(parent,cf,size,color,alpha,shape)
		return new("Part",parent,{Anchored=true,CanCollide=false,CFrame=cf,Size=size,Color=color,
			Transparency=alpha or 0,Shape=shape or Enum.PartType.Block,Material=Enum.Material.SmoothPlastic})
	end
	local function disc(parent,y,r,h,color,alpha)
		return piece(parent,CF(0,y,0)*CFrame.Angles(0,0,math.pi/2),V(h,r*2,r*2),color,alpha,Enum.PartType.Cylinder)
	end
	local function ball(parent,r,color,alpha)
		return piece(parent,CF(),Vector3.one*r,color,alpha,Enum.PartType.Ball)
	end
	local function connect(p,a,b,w)
		p.Size=V(w,w,(a-b).Magnitude+.02)
		p.CFrame=CFrame.lookAt((a+b)*.5,b)
	end
	local lamps={}
	for _,s in {-1,1} do
		local group=s==1 and lid or view
		disc(group,3.38*s,2.46,.22,ink)
		disc(group,3.23*s,2.63,.15,steel)
		disc(group,3.02*s,2.74,.4,shell)
		disc(group,2.77*s,2.71,.13,metal)
		disc(group,2.65*s,2.52,.12,ink)
		disc(group,2.57*s,2.4,.09,light)
		disc(group,2.51*s,2.22,.06,shell)
		disc(group,2.46*s,1.98,.06,light)
		disc(group,2.42*s,1.72,.05,ink)
		disc(group,2.38*s,1.25,.05,hot)
		for i=0,11 do
			local frame=CFrame.Angles(0,i*math.pi/6,0)
			local brace=frame*CF(0,s*3,2.67)
			piece(group,brace,V(1.27,.51,.21),metal)
			piece(group,brace*CF(0,0,.115),V(.89,.28,.04),ink)
			table.insert(lamps,piece(group,brace*CF(0,0,.15),V(.74,.15,.04),hot))
			if i%2==1 then
				piece(group,frame*CF(0,2.98*s,2.79)*CFrame.Angles(.18*s,0,0),V(.42,.78,.22),shell)
			end
		end
	end
	disc(view,0,2.33,5,rgb("46dfff"),wet and .52 or .83)
	disc(front,0,2.34,5,rgb("70faff"),.94)
	for _,s in {-1,1} do
		for i=1,2 do
			local x=s*(2.24-i*.09)
			piece(front,CF(x,0,math.sqrt(2.34^2-x*x)),V(i==1 and .065 or .14,4.92,.04),white,i==1 and .34 or .78)
		end
		if wet then
			for i=1,11 do
				local a=i*.119
				piece(view,CF(s*(2.55+1.1*math.sin(a)),-4.08+1.06*math.cos(a),.6)*CFrame.Angles(0,0,-a*s),V(.31,.33,.33),i%3==1 and steel or light)
			end
		end
	end
	local sparks={}
	for i=1,24 do
		local r=.055+.027*(i%5)
		sparks[i]=ball(i%4==0 and front or view,r,i%2==0 and white or light,wet and .36 or .08)
	end
	local lines={}
	local count=wet and 48 or forge and 34 or 28
	for i=1,count do
		local p=piece(view,CF(),Vector3.one,light)
		lines[i]={p,forge and ball(view,.14,hot) or piece(view,CF(),Vector3.one,white,.15)}
		if forge then lines[i][3]=ball(view,.13,rgb("4bfaff")) end
	end
	local t0=os.clock()
	local function update(locked)
		local t=os.clock()-t0
		for i,p in sparks do
			local a=i*2.4+t
			local y=4.6*((i*.618+t*(.34+i%4*.1))%1)-2.3
			p.Position=V(1.88*math.sin(a),y,1.45*math.cos(a))
		end
		local function spiral(i,phase)
			local a=i/count*math.pi*(wet and 4 or 2)+t*3+phase
			return V(1.9*math.cos(a),i/count*4.45-2.23,1.9*math.sin(a))
		end
		for i,pair in lines do
			local a,b=pair[1],pair[2]
			if wet or forge then
				local u,v=spiral(i-1,0),spiral(i,0)
				local side=v.Z>0 and front or view
				if a.Parent~=side then a.Parent=side end
				if b.Parent~=side then b.Parent=side end
				if wet then
					connect(a,u,v,.085)
					a.Transparency=.34
					connect(b,u+V(0,.07,0),v+V(0,.07,0),.026)
				else
					b.Position=v
					local w=spiral(i,.68)
					connect(a,v,w,.035)
					pair[3].Position=w
				end
			else
				local k=(i-1)%7
				local sx,sy=if i<=14 then -1 else 1,if (i-1)%14<7 then -1 else 1
				local function bolt(j)
					local noise=math.sin(j*2.63+i-k+math.floor(t*17)*6.7)*.29
					return V(sx*(1.69-j*.105+noise),sy*(2.44-j*.25),.65+noise)
				end
				local u,v=bolt(k),bolt(k+1)
				if a.Parent~=front then a.Parent=front b.Parent=front end
				connect(a,u,v,.145)
				a.Transparency=.46
				connect(b,u,v,.045)
			end
		end
		for i,p in lamps do
			p.Color=if locked then white elseif (i+math.floor(t*9))%4<2 then light else hot
		end
		camera.CFrame=CFrame.lookAt(V(math.sin(t*2)*.85,1.15,locked and 14.65 or 15),Vector3.zero)
	end
	local function release()
		for _,v in {view,front} do
			K.tween(v,{ImageTransparency=1},.2)
			game:GetService("Debris"):AddItem(v,.24)
		end
		for _,p in lid:GetChildren() do K.tween(p,{Position=p.Position+Vector3.yAxis*1.6},.18) end
	end
	return update,release
end
return chamber
