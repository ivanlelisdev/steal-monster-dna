local assets = game:GetService("AssetService")
local encoding = game:GetService("EncodingService")
local function decode(str)
	return encoding:Base64Decode(buffer.fromstring(str))
end

return function(data, texture, uv, palette)
	local edit = assert(assets:CreateEditableMesh(), "Mesh memory exhausted")
	local coords, triangles = decode(data[4]), decode(data[5])
	local rgb = not uv and data[7] and data[7] ~= "" and decode(data[7])
	local vertices, colors = {}, {}
	for i = 0, buffer.len(coords) - 1, 6 do
		local v = Vector3.new(buffer.readi16(coords, i), buffer.readi16(coords, i + 2), buffer.readi16(coords, i + 4))
		vertices[i / 6] = edit:AddVertex(v / 4096)
		if rgb then
			local j = i / 2
			local color = Color3.fromRGB(buffer.readu8(rgb, j), buffer.readu8(rgb, j + 1), buffer.readu8(rgb, j + 2))
			colors[i / 6] = if palette then color else edit:AddColor(color, 1)
		end
	end
	if not uv and not rgb then
		for i, hex in data[3] do
			local color = Color3.fromHex(hex)
			colors[i - 1] = if palette then color else edit:AddColor(color, 1)
		end
	end
	local uvIds = {}
	local function uvAt(i)
		local key = buffer.readu32(uv, i)
		if not uvIds[key] then
			uvIds[key] = edit:AddUV(Vector2.new(buffer.readu16(uv, i), buffer.readu16(uv, i + 2)) / 65535)
		end
		return uvIds[key]
	end
	-- Moving lips need automatically recomputed normals.
	local normals = not data[8] and data[6] and decode(data[6])
	local ids = {}
	local function normal(i)
		local v = Vector3.new(buffer.readi8(normals, i), buffer.readi8(normals, i + 1), buffer.readi8(normals, i + 2))
		if not ids[v] then
			ids[v] = edit:AddNormal(v.Unit)
		end
		return ids[v]
	end
	for i = 0, buffer.len(triangles) - 1, 7 do
		local a, b, c = buffer.readu16(triangles, i), buffer.readu16(triangles, i + 2), buffer.readu16(triangles, i + 4)
		local face = edit:AddTriangle(vertices[a], vertices[b], vertices[c])
		if palette then
			local color = colors[buffer.readu8(triangles, i + 6)]
			if rgb then
				local x,y,z = colors[a],colors[b],colors[c]
				color = Color3.new((x.R+y.R+z.R)/3,(x.G+y.G+z.G)/3,(x.B+y.B+z.B)/3)
			end
			local index = palette(color)
			if not uvIds[index] then
				uvIds[index] = edit:AddUV(Vector2.new(index%64+.5, math.floor(index/64)+.5)/64)
			end
			local coord = uvIds[index]
			edit:SetFaceUVs(face, {coord,coord,coord})
		elseif texture then
			local j = i / 7 * 12
			edit:SetFaceUVs(face, { uvAt(j), uvAt(j + 4), uvAt(j + 8) })
		elseif rgb then
			edit:SetFaceColors(face, { colors[a], colors[b], colors[c] })
		else
			local color = colors[buffer.readu8(triangles, i + 6)]
			edit:SetFaceColors(face, { color, color, color })
		end
		if normals then
			local j = i / 7 * 9
			edit:SetFaceNormals(face, { normal(j), normal(j + 3), normal(j + 6) })
		end
	end
	-- EditableMesh keeps the source origin. Center vertices once so bounds and pivots agree.
	local center = edit:GetCenter()
	for _, vertex in vertices do
		edit:SetPosition(vertex, edit:GetPosition(vertex) - center)
	end
	local ok, mesh = pcall(assets.CreateEditableMeshAsync, assets, Content.fromObject(edit), { FixedSize = true })
	edit:Destroy()
	if not ok then error(mesh) end
	assert(mesh, "Mesh memory exhausted")
	local made, part = pcall(assets.CreateMeshPartAsync, assets, Content.fromObject(mesh))
	if not made then
		mesh:Destroy()
		error(part)
	end
	local pivot = Vector3.new(table.unpack(data[2]))

	part.Name = data[1]
	if texture then
		part.TextureContent = texture
		part.Material = if palette then Enum.Material.SmoothPlastic else Enum.Material.Slate
	elseif normals then
		part.Material = Enum.Material.SmoothPlastic
	end
	part.CFrame = CFrame.new(center)
	part.PivotOffset = CFrame.new(pivot - center)
	part:SetAttribute("Rest", CFrame.new(pivot))
	part.Color = Color3.new(1, 1, 1)
	part.Anchored = true
	part.CanTouch, part.CanQuery, part.CanCollide = false, false, false
	return part
end
