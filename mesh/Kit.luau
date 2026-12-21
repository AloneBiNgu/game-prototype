-- Blender geometry arrives as StringValues beside this module. Built once, on the client.
local assets = game:GetService("AssetService")
local encoding = game:GetService("EncodingService")
local templates, centers = {}, {}
local kit = { contents = {} } -- contents: baked meshes vanish when their Content is collected

local function vector(data, at)
	return Vector3.new(buffer.readf32(data, at), buffer.readf32(data, at + 4), buffer.readf32(data, at + 8))
end
local function rgb(data, at)
	return Color3.fromRGB(buffer.readu8(data, at), buffer.readu8(data, at + 1), buffer.readu8(data, at + 2))
end

local function bake(name, data)
	local vertexCount, faceCount, paletteCount = buffer.readu16(data, 0), buffer.readu16(data, 2), buffer.readu8(data, 4)
	local mesh = assert(assets:CreateEditableMesh(), "mesh memory is full")
	local at, palette, vertices, colors, normals = 17, {}, {}, {}, {}
	for i = 0, paletteCount - 1 do
		palette[i] = mesh:AddColor(rgb(data, at), 1)
		at += 3
	end
	for i = 1, vertexCount do
		vertices[i] = mesh:AddVertex(vector(data, at))
		at += 12
	end
	if paletteCount == 0 then
		for i = 1, vertexCount do
			colors[i], normals[i] = mesh:AddColor(rgb(data, at), 1), mesh:AddNormal()
			at += 3
		end
	end
	for _ = 1, faceCount do
		local a, b, c = buffer.readu16(data, at) + 1, buffer.readu16(data, at + 2) + 1, buffer.readu16(data, at + 4) + 1
		local face = mesh:AddTriangle(vertices[a], vertices[b], vertices[c])
		at += 6
		if paletteCount == 0 then
			mesh:SetFaceNormals(face, { normals[a], normals[b], normals[c] })
			mesh:SetFaceColors(face, { colors[a], colors[b], colors[c] })
		else
			local normal, color = mesh:AddNormal(), palette[buffer.readu8(data, at)]
			mesh:SetFaceNormals(face, { normal, normal, normal })
			mesh:SetFaceColors(face, { color, color, color })
			at += 1
		end
	end
	mesh:RemoveUnused()
	local result, content = assets:CreateDataModelContentAsync(Content.fromObject(mesh))
	mesh:Destroy()
	assert(result == Enum.CreateContentResult.Success, result.Name)
	kit.contents[name] = content
	return assets:CreateMeshPartAsync(content, { CollisionFidelity = Enum.CollisionFidelity.Box })
end

local GLOW = {} -- { Name = true }: these become Neon and cast no shadow
local BOTH_SIDES = {} -- open sheets such as splashes and trails
for _, source in script:GetChildren() do
	local name = source.Name
	local data = encoding:DecompressBuffer(encoding:Base64Decode(buffer.fromstring(source.Value)), Enum.CompressionAlgorithm.Zstd)
	local ok, part = pcall(bake, name, data)
	if not ok then
		warn("Stack Begin: mesh " .. name .. " became a block: " .. tostring(part)) -- "Stack Begin" makes the test runner fail
		part = Instance.new("Part")
	end
	part.Name, part.Color = name, Color3.new(1, 1, 1)
	part.Material = if GLOW[name] then Enum.Material.Neon else Enum.Material.SmoothPlastic
	part.DoubleSided = BOTH_SIDES[name] == true
	part.Anchored, part.CanCollide, part.CanTouch, part.CanQuery = true, false, false, false
	part.CastShadow = not GLOW[name]
	templates[name], centers[name] = part, vector(data, 5)
end

-- Where a mesh of this scale must sit so that its Blender origin lands on `frame`.
function kit.at(name, frame, scale)
	return frame * CFrame.new(centers[name] * (scale or 1))
end

-- scale: a number or a Vector3, relative to the size it was modelled at.
function kit.make(name, frame, scale, color, parent)
	local part = assert(templates[name], name):Clone()
	part.Size *= scale or 1
	part.CFrame = kit.at(name, frame, scale)
	part.Color = color or part.Color
	part.Parent = parent or workspace.CurrentCamera
	return part
end

function kit.size(name)
	return templates[name].Size
end

return kit
