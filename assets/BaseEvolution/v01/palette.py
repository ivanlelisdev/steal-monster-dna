"""Pack solid swatches onto padded tiles. Preserve separate glow and window surfaces."""
def pack(objects):
 swatches=[]
 for o in objects:
  for m in o.data.materials:
   if m not in swatches:swatches.append(m)
 assert len(swatches)<=64
 image=B.images.new(tag+'_Paint',width=128,height=128,alpha=False)
 pix=[]
 for y in range(128):
  for x in range(128):
   i=x//16+8*(y//16)
   pix.extend(tuple(swatches[i].diffuse_color)[:3]+(1,) if i<len(swatches) else (0,0,0,1))
 image.pixels[:]=pix
 image.filepath_raw=str(base/'exports'/(tag+'_Paint.png'));image.file_format='PNG';image.save()
 library={}
 for o in objects:
  me=o.data
  uv=me.uv_layers.active.data
  indices=[];mats=[]
  for m in me.materials:
   p=m.node_tree.nodes.get('Principled BSDF').inputs
   key='Lens' if p['Alpha'].default_value<1 else 'Glow' if p['Emission Strength'].default_value else 'Shell'
   if key not in library:
    new=mat(key,'FFFFFF',.17,0,.43 if key=='Lens' else 1)
    nt=new.node_tree;t=nt.nodes.new('ShaderNodeTexImage');t.image=image
    pins=nt.nodes.get('Principled BSDF').inputs
    nt.links.new(t.outputs[0],pins['Base Color'])
    if key!='Shell':
     nt.links.new(t.outputs[0],pins['Emission Color']);pins['Emission Strength'].default_value=1.65 if key=='Glow' else .26
    library[key]=new
   if library[key] not in mats:mats.append(library[key])
   indices.append((swatches.index(m),mats.index(library[key])))
  dst=[]
  for face in me.polygons:
   t,j=indices[face.material_index];dst.append(j)
   for k in face.loop_indices:
    u,v=uv[k].uv;uv[k].uv=((t%8+.5+.055*u)/8,(t//8+.5+.055*v)/8)
  me.materials.clear()
  for m in mats:me.materials.append(m)
  me.polygons.foreach_set('material_index',dst)
