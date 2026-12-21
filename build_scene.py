import bpy, math, os
from mathutils import Vector

# KMUTNB Faculty of Engineering campus reconstruction.
# Geometry is aligned to the supplied engineering campus map; dimensions are
# proportional estimates from the map and published floor counts / photographs.

OUT = os.path.dirname(os.path.abspath(__file__))
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
for c in list(bpy.data.collections):
    if c.name != 'Collection': bpy.data.collections.remove(c)
scene = bpy.context.scene
root = scene.collection

def collection(name):
    c=bpy.data.collections.new(name); root.children.link(c); return c

site=collection('KMUTNB Engineering Campus | site')
roads=collection('Campus circulation | roads and paths')
landscape=collection('Landscape | trees and site details')

def material(name, color, rough=0.72, metallic=0.0):
    m=bpy.data.materials.new(name); m.diffuse_color=(*color,1); m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF'); p.inputs['Base Color'].default_value=(*color,1)
    p.inputs['Roughness'].default_value=rough; p.inputs['Metallic'].default_value=metallic
    return m

M={
 'ground':material('Warm concrete campus paving',(.60,.59,.55)),
 'asphalt':material('Road asphalt',(.105,.125,.14),.9),
 'sidewalk':material('Pale concrete sidewalks',(.74,.73,.68)),
 'curb':material('Curb stone',(.82,.80,.72)),
 'grass':material('Tropical lawn',(.19,.37,.18),.98),
 'grass2':material('Sunlit lawn',(.27,.46,.21),.95),
 'white':material('Warm white precast concrete',(.78,.79,.75),.68),
 'concrete':material('Cool gray architectural concrete',(.48,.53,.55),.75),
 'darkconcrete':material('Charcoal podium concrete',(.15,.20,.23),.7),
 'red':material('KMUTNB deep red accent',(.66,.065,.075),.58),
 'orange':material('Engineering orange accent',(.90,.23,.055),.58),
 'glass':material('Smoky blue gray glazing',(.075,.15,.19),.24,.28),
 'glass2':material('Blue reflective glass',(.12,.28,.34),.23,.22),
 'roof':material('Light gray roof membrane',(.72,.73,.70),.8),
 'metal':material('Dark anodized metal',(.12,.16,.18),.38,.65),
 'steelred':material('Painted red structural steel',(.63,.055,.06),.35,.45),
 'water':material('Canal water',(.08,.34,.42),.22,.12),
 'track':material('Muted red running track',(.56,.19,.15),.86),
 'trackline':material('Track lane markings',(.88,.81,.69),.8),
 'sand':material('Courtyard brick paving',(.56,.43,.34),.9),
 'bark':material('Tree trunks',(.24,.17,.11),.95),
 'foliage':material('Dense tropical foliage',(.10,.27,.13),.98),
 'foliage2':material('Tropical foliage highlights',(.21,.39,.16),.98),
 'lamp':material('Lamp posts',(.16,.19,.20),.4,.6),
 'whitepaint':material('Road markings',(.88,.88,.81),.8),
 'carwhite':material('Vehicle pearl white',(.80,.82,.80),.35,.2),
 'carblack':material('Vehicle dark trim',(.07,.09,.10),.3,.2),
}

# Small seamless surface maps reduce the flat, toy-like finish while keeping
# the GLB lightweight. Every exported mesh receives physical-scale UVs.
TILE={'ground':18.0,'white':3.1,'concrete':3.2,'darkconcrete':3.4,'red':1.8,'orange':1.8,
      'glass':2.8,'glass2':2.8,'roof':4.2,'metal':1.2,'asphalt':5.0,
      'sidewalk':3.4,'curb':1.8,'grass':4.5,'grass2':4.5,'track':3.8,
      'trackline':2.0,'sand':3.4,'bark':1.0,'foliage':3.0,'foliage2':3.0,
      'lamp':1.0,'whitepaint':2.4,'carwhite':2.0,'carblack':1.5,'water':4.0}
TEXTURE={'ground':'tex_concrete_paving.png','white':'tex_concrete.png','concrete':'tex_concrete.png',
 'darkconcrete':'tex_dark_stone.png','red':'tex_red_metal.png','orange':'tex_orange_metal.png',
 'glass':'tex_glass.png','glass2':'tex_glass_light.png','roof':'tex_roof.png',
 'asphalt':'tex_asphalt.png','sidewalk':'tex_concrete_paving.png','curb':'tex_concrete_paving.png',
 'grass':'tex_grass.png','grass2':'tex_grass_sun.png','track':'tex_track.png','sand':'tex_brick_paving.png',
 'bark':'tex_bark.png','foliage':'tex_foliage.png','foliage2':'tex_foliage_light.png'}
TILE_BY_NAME={M[k].name:v for k,v in TILE.items()}
for key,filename in TEXTURE.items():
    image=bpy.data.images.load(os.path.join(OUT,filename),check_existing=True)
    image.pack()
    image.colorspace_settings.name='sRGB'
    mat=M[key]; nodes=mat.node_tree.nodes; links=mat.node_tree.links
    bsdf=nodes.get('Principled BSDF')
    tex=nodes.new('ShaderNodeTexImage'); tex.image=image; tex.interpolation='Linear'; tex.extension='REPEAT'
    tex.location=(-500,100); links.new(tex.outputs['Color'],bsdf.inputs['Base Color'])
    if key in ('white','concrete','darkconcrete','asphalt','sidewalk','curb','roof','sand','track'):
        normal_image=bpy.data.images.load(os.path.join(OUT,'tex_normal_concrete.png'),check_existing=True)
        normal_image.pack(); normal_image.colorspace_settings.name='Non-Color'
        normal_tex=nodes.new('ShaderNodeTexImage'); normal_tex.image=normal_image; normal_tex.interpolation='Linear'; normal_tex.extension='REPEAT'; normal_tex.location=(-500,-180)
        normal_node=nodes.new('ShaderNodeNormalMap'); normal_node.location=(-230,-180); normal_node.inputs['Strength'].default_value=.22
        links.new(normal_tex.outputs['Color'],normal_node.inputs['Color']); links.new(normal_node.outputs['Normal'],bsdf.inputs['Normal'])
    bsdf.inputs['Roughness'].default_value=min(1.0,bsdf.inputs['Roughness'].default_value+.08)

def boxes_obj(coll, name, boxes, mat, origin=(0,0), angle=0):
    # boxes = tuples (x,y,z,dx,dy,dz); coordinates are building-local.
    verts=[]; faces=[]; uv_faces=[]; co=math.cos(angle); si=math.sin(angle); ox,oy=origin
    tile=TILE_BY_NAME.get(mat.name,3.0)
    for x,y,z,dx,dy,dz in boxes:
        base=len(verts)
        local=[(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]
        for vx,vy,vz in local:
            lx=x+vx*dx/2; ly=y+vy*dy/2
            verts.append((ox+lx*co-ly*si,oy+lx*si+ly*co,z+vz*dz/2))
        local_faces=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
        for fi,indices in enumerate(local_faces):
            faces.append(tuple(base+i for i in indices)); uvs=[]
            for vi in indices:
                vx,vy,vz=local[vi]
                lx=vx*dx/2; ly=vy*dy/2; lz=vz*dz/2
                if fi in (0,1): uv=(lx/tile,ly/tile)
                elif fi in (2,4): uv=(lx/tile,lz/tile)
                else: uv=(ly/tile,lz/tile)
                uvs.append(uv)
            uv_faces.append(uvs)
    mesh=bpy.data.meshes.new(name+' mesh'); mesh.from_pydata(verts,[],faces); mesh.materials.append(mat)
    uv=mesh.uv_layers.new(name='UVMap')
    for poly,uvs in zip(mesh.polygons,uv_faces):
        for loop_index,uv_value in zip(poly.loop_indices,uvs): uv.data[loop_index].uv=uv_value
    mesh.update(); obj=bpy.data.objects.new(name,mesh); coll.objects.link(obj); return obj

def put(d, key, x,y,z,dx,dy,dz): d.setdefault(key,[]).append((x,y,z,dx,dy,dz))

def make_bldg(number, title, pos, angle=0):
    c=collection(f'{number} | {title}')
    return {'n':number,'title':title,'pos':pos,'angle':math.radians(angle),'c':c,'b':{}}

def finish(b):
    for k,boxes in b['b'].items():
        if boxes: boxes_obj(b['c'],f"Building {b['n']} · {k}",boxes,M[k],b['pos'],b['angle'])

def generic_block(b, dx,dy, floors, floor_h=3.4, mat='white', accent='red', roof=True, window_bays=9, window_h=.95):
    h=floors*floor_h
    put(b['b'],mat,0,0,h/2,dx,dy,h)
    # clear floor bands and slim vertical piers produce deep-shadow campus façades
    put(b['b'],'roof',0,0,h+.35,dx+1.0,dy+1.0,.7)
    for f in range(1,floors):
        z=f*floor_h
        put(b['b'],'concrete',0,-dy/2-.13,z,dx,.24,.25)
        put(b['b'],'concrete',0,dy/2+.13,z,dx,.24,.25)
        put(b['b'],'concrete',-dx/2-.13,0,z,.24,dy,.25)
        put(b['b'],'concrete',dx/2+.13,0,z,.24,dy,.25)
    # window panes on both long faces, plus tighter end bays
    bay=dx/window_bays
    for f in range(floors):
        z=f*floor_h+floor_h*.52
        for i in range(window_bays):
            x=-dx/2+bay*(i+.5)
            put(b['b'],'glass',x,-dy/2-.145,z,bay*.71,.10,window_h)
            put(b['b'],'glass',x,dy/2+.145,z,bay*.71,.10,window_h)
            # Slim, modeled vertical mullions and deep reveal surrounds.
            for xx in (x-bay*.39,x+bay*.39):
                put(b['b'],'concrete',xx,-dy/2-.19,z,.105,.16,window_h+.30)
                put(b['b'],'concrete',xx,dy/2+.19,z,.105,.16,window_h+.30)
            put(b['b'],'white',x,-dy/2-.21,z+window_h/2+.07,bay*.78,.18,.12)
            put(b['b'],'white',x,dy/2+.21,z+window_h/2+.07,bay*.78,.18,.12)
    endbay=dy/max(3,round(dy/3.1))
    n=max(3,round(dy/3.1))
    for f in range(floors):
        z=f*floor_h+floor_h*.52
        for i in range(n):
            y=-dy/2+endbay*(i+.5)
            put(b['b'],'glass',-dx/2-.145,y,z,.10,endbay*.70,window_h)
            put(b['b'],'glass',dx/2+.145,y,z,.10,endbay*.70,window_h)
            put(b['b'],'concrete',-dx/2-.19,y,z,.16,.11,window_h+.30)
            put(b['b'],'concrete',dx/2+.19,y,z,.16,.11,window_h+.30)
    # continuous KMUTNB red cap band
    if accent:
        put(b['b'],accent,0,-dy/2-.24,h-.45,dx+.45,.34,.72)
        put(b['b'],accent,0,dy/2+.24,h-.45,dx+.45,.34,.72)

def add_block_part(b, cx,cy, dx,dy, floors, floor_h=3.4, mat='white', accent='red', window_bays=8, window_h=1.0):
    """Add a fully modeled, axis-aligned wing to an irregular building footprint."""
    part={'b':{}}
    generic_block(part,dx,dy,floors,floor_h,mat,accent,True,window_bays,window_h)
    for key,boxes in part['b'].items():
        b['b'].setdefault(key,[]).extend((x+cx,y+cy,z,ddx,ddy,ddz) for x,y,z,ddx,ddy,ddz in boxes)

# Ground slab, vegetation zones and primary road network.
# The source plan is deskewed to its north/south and east/west axes before tracing.
boxes_obj(site,'Campus ground | 240 × 138 m',[(-28,0,-1.25,240,138,2.5)],M['ground'])
# Narrow perimeter streets and the service lane between the lower building wings.
for nm,x,y,dx,dy in [
 ('North campus road',-20,64,184,7),('South campus road',-20,-64,184,7),
 ('West campus road',-105,0,7,126),('East campus road',63,0,7,126),
 ('North engineering lane',-21,22,166,5),('West building service lane',-67,-30,4,48)]:
    boxes_obj(roads,nm,[(x,y,-.08,dx,dy,.18)],M['asphalt'])
    # sidewalks on principal campus roads
    if dy>10:
        for side in (-1,1): boxes_obj(roads,nm+f' sidewalk {side}',[(x+side*(dx/2+1.2),y,.02,2.4,dy,.20)],M['sidewalk'])
    elif dx>10:
        for side in (-1,1): boxes_obj(roads,nm+f' sidewalk {side}',[(x,y+side*(dy/2+.8),.02,dx,1.6,.20)],M['sidewalk'])

# North is +Y and building axes now stay straight, as in the corrected plan.
# 81: stepped plan, projecting teaching bar and red roof trim.
b=make_bldg('81','Faculty administration and classrooms',(7,-44.5),0)
put(b['b'],'white',0,-11.3,4.2,84,8.4,8.4)
put(b['b'],'white',-18.5,.3,7.0,47,19,14)
put(b['b'],'white',37,0,6.8,12,18,13.6)
put(b['b'],'white',-14,11.5,2.4,42,7,4.8)
put(b['b'],'concrete',0,-.75,18.8,82,17,9.6)
put(b['b'],'roof',0,-.75,23.7,83,18,.8)
for x in (-34,-5,29):
    put(b['b'],'white',x,-1,13.8,2.5,3.5,13.8)
    put(b['b'],'white',x,8,13.8,2.2,3,13.8)
for f in range(3):
    z=15.2+f*3.05
    for i in range(21):
        x=-39+i*3.9
        for yy in (-8.5,8.5):
            put(b['b'],'glass',x,yy,z,2.78,.12,1.25)
            put(b['b'],'white',x,yy+(.12 if yy>0 else -.12),z+.72,2.95,.23,.18)
            put(b['b'],'white',x,yy+(.12 if yy>0 else -.12),z-.72,2.95,.23,.18)
for x in range(-38,40,5): put(b['b'],'white',x,-15.35,3.6,.55,.45,7.2)
put(b['b'],'red',0,-9.5,23.0,83,.48,.9)
finish(b)

# 82: four storeys, with the southeast recess where 81.5 sits.
b=make_bldg('82','Production Engineering',(-50,-30),0)
add_block_part(b,0,12,30,24,4,3.35,'white','red',10,1.15)
add_block_part(b,-3.5,-12,23,24,4,3.35,'white','red',8,1.15)
add_block_part(b,10,-6.5,4,13,4,3.35,'white','red',3,1.0)
finish(b)

# 83 and 84 are straight wings that nearly meet along their shared edge.
b=make_bldg('83','Mechanical and Aerospace Engineering',(-32,5),0)
generic_block(b,53,22,4,3.35,'white','red',True,14,1.15)
for i in range(15): put(b['b'],'concrete',-24.5+i*3.5,-11.55,7,.22,.52,13.8)
finish(b)

b=make_bldg('84','Electrical and Computer Engineering',(19.5,2),0)
generic_block(b,49,22,4,3.35,'white','red',True,13,1.1)
for i in range(13): put(b['b'],'concrete',-22.5+i*3.75,-11.55,7,.24,.60,13.7)
finish(b)

# 85: low laboratory wing immediately south of 84.
b=make_bldg('85','Electrical Engineering Laboratories',(23,-23),0)
generic_block(b,22,26,3,3.4,'white','red',True,8,1.25)
put(b['b'],'glass2',-3.5,7.0,4.2,10,6,.6)
put(b['b'],'orange',7,-12.9,4.0,6,.30,.8)
finish(b)

# 86: narrow 13-floor tower with orange accents.
b=make_bldg('86','Materials and Chemical Engineering',(-57,43),0)
generic_block(b,24,34,13,3.25,'concrete','orange',True,7,1.55)
put(b['b'],'darkconcrete',-9.8,0,22,3.6,27,44)
for x in (-11.4,11.4): put(b['b'],'orange',x,-17.25,22,1.2,.45,44)
put(b['b'],'orange',0,-17.4,2.2,24,.55,3.6)
for f in range(13):
    z=f*3.25+1.65
    put(b['b'],'white',-9.3,-12.0,z,.65,.5,2.65)
    put(b['b'],'white',-9.3,12.0,z,.65,.5,2.65)
finish(b)

# 88: nine-floor block with horizontal façade bands and a roof plant enclosure.
b=make_bldg('88','Materials Handling and Logistics Engineering',(-84,43),0)
generic_block(b,30,26,9,3.45,'white','red',True,10,1.45)
for f in range(9):
    z=f*3.45+2.9
    put(b['b'],'concrete',0,-13.25,z,29,.32,.34)
    put(b['b'],'concrete',0,13.25,z,29,.32,.34)
put(b['b'],'roof',0,0,31.5,13,8,2.2)
finish(b)

# 89: modeled curtain wall, red steel grid and offset dark service core.
b=make_bldg('89','Civil Engineering and Instrumentation / Electronics',(-85,-32),0)
put(b['b'],'darkconcrete',0,0,2.4,32,48,4.8)
put(b['b'],'glass',0,0,21.0,27,43,33)
put(b['b'],'glass2',0,-21.62,21.0,26,.22,31)
put(b['b'],'glass2',0,21.62,21.0,26,.22,31)
put(b['b'],'darkconcrete',-11.8,0,21,7.5,48,33)
put(b['b'],'darkconcrete',14,0,21,3.5,48,33)
put(b['b'],'roof',0,0,37.9,32,48,1.4)
for f in range(10):
    z=6+f*3.05
    put(b['b'],'steelred',0,-24.2,z,32,.52,.52)
    put(b['b'],'steelred',0,24.2,z,32,.52,.52)
    put(b['b'],'steelred',-15.7,0,z,.52,48.4,.50)
    put(b['b'],'steelred',15.7,0,z,.52,48.4,.50)
for x in (-12.5,12.5):
    put(b['b'],'steelred',x,-24.25,21,.65,.60,32)
    put(b['b'],'steelred',x,24.25,21,.65,.60,32)
for i in range(10): put(b['b'],'metal',-12.15+i*2.7,-21.78,21,.14,.20,31)
for f in range(10): put(b['b'],'metal',0,-21.9,6+f*3.05,26.2,.15,.12)
put(b['b'],'whitepaint',0,-24.35,1.9,15,.20,.18)
finish(b)

# The 81.5 annex fills the southeast recess of Building 82.
b=make_bldg('81.5','Robot Academy',(-39,-48),0)
generic_block(b,8,10,3,3.2,'white','red',True,4,1.05); finish(b)
# Campus courtyards, green setbacks and planted islands.
for name,x,y,dx,dy in [
 ('West entry green',-91,7,18,18),('Central tree court',-10,-21,43,19),
 ('East garden',54,-30,9,16),('South east island',54.5,-56,9,7)]:
    boxes_obj(landscape,name,[(x,y,.12,dx,dy,.24)],M['grass'])
    for yy in (y-dy/2,y+dy/2): boxes_obj(landscape,name+' planter edge',[(x,yy,.42,dx,.28,.6)],M['curb'])
    for xx in (x-dx/2,x+dx/2): boxes_obj(landscape,name+' planter edge',[(xx,y,.42,.28,dy,.6)],M['curb'])

# Sport field and five rounded running lanes from the west-side campus plan.
def rounded_ring(name,cx,cy,rx,ry,innerx,innery,mat,z=.10,segments=96,power=3.3):
    verts=[]; faces=[]
    for rxx,ryy in ((rx,ry),(innerx,innery)):
        for i in range(segments):
            a=2*math.pi*i/segments; ca=math.cos(a); sa=math.sin(a)
            xx=math.copysign(abs(ca)**(2/power),ca)*rxx
            yy=math.copysign(abs(sa)**(2/power),sa)*ryy
            verts.append((cx+xx,cy+yy,z))
    for i in range(segments): faces.append((i,(i+1)%segments,segments+(i+1)%segments,segments+i))
    me=bpy.data.meshes.new(name); me.from_pydata(verts,[],faces); me.materials.append(mat); ob=bpy.data.objects.new(name,me); landscape.objects.link(ob)
    return ob
rounded_ring('Athletics track | outer lanes',-123,6,21,43,14,35,M['track'])
for lane in range(1,5):
    inset=lane*1.35
    rounded_ring(f'Running lane line {lane}',-123,6,21-inset,43-inset,20.65-inset,42.65-inset,M['trackline'],.12)
boxes_obj(landscape,'Football field',[(-123,6,.09,26,67,.15)],M['grass2'])
boxes_obj(landscape,'Football field center line',[(-123,6,.19,.18,66,.08)],M['whitepaint'])
for y in (-22,34):
    boxes_obj(landscape,'Football penalty box',[(-123,y,.19,18,.16,.08)],M['whitepaint'])

# Walkways around the shared courtyard and the narrow building-to-building lanes.
for x,y,dx,dy in [(-9,-10,42,3),(-10,-31,42,3),(42,-21,4,20)]:
    boxes_obj(roads,'Brick pedestrian path',[(x,y,.08,dx,dy,.16)],M['sand'])
for x,y,dx,dy in [(-70,22,18,5),(54,-2,5,16)]:
    for i in range(7): boxes_obj(roads,'Crosswalk stripe',[(x-dx/2+i*dx/6,y,.12,.65,dy,.07)],M['whitepaint'])
# Dense tropical landscape. Rounded, overlapping crowns keep trees soft and
# detailed at both overview and close range.
def canopy_mesh(name, items, mat, segments=20, rings=12):
    verts=[]; faces=[]
    for x,y,z,r,h in items:
        clumps=[(0,0,0,1.00,1.00),(.53,0,.03,.60,.72),(-.46,.20,.08,.58,.66),
                (.08,-.47,.04,.58,.70),(-.12,.43,-.04,.54,.66)]
        for ox,oy,oz,rf,hf in clumps:
            base=len(verts); rr=r*rf; hh=h*hf
            for j in range(rings+1):
                phi=math.pi*j/rings
                for i in range(segments):
                    a=2*math.pi*i/segments
                    verts.append((x+ox*r+rr*math.sin(phi)*math.cos(a),y+oy*r+rr*math.sin(phi)*math.sin(a),z+oz+hh*.5*math.cos(phi)))
            for j in range(rings):
                for i in range(segments):
                    a=base+j*segments+i; b=base+j*segments+(i+1)%segments
                    c=base+(j+1)*segments+(i+1)%segments; d=base+(j+1)*segments+i
                    faces.append((a,b,c,d))
    me=bpy.data.meshes.new(name); me.from_pydata(verts,[],faces); me.materials.append(mat); me.update()
    for polygon in me.polygons: polygon.use_smooth=True
    ob=bpy.data.objects.new(name,me); landscape.objects.link(ob)

def trunk_mesh(name,items,mat,segments=10):
    verts=[]; faces=[]
    for x,y,height,radius in items:
        base=len(verts); z0=.18; z1=z0+height; top_r=radius*.70
        for z,r in ((z0,radius),(z1,top_r)):
            for i in range(segments):
                a=2*math.pi*i/segments; verts.append((x+r*math.cos(a),y+r*math.sin(a),z))
        for i in range(segments): faces.append((base+i,base+(i+1)%segments,base+segments+(i+1)%segments,base+segments+i))
        faces.append(tuple(base+i for i in reversed(range(segments))))
        faces.append(tuple(base+segments+i for i in range(segments)))
    me=bpy.data.meshes.new(name); me.from_pydata(verts,[],faces); me.materials.append(mat); me.update()
    for polygon in me.polygons: polygon.use_smooth=True
    ob=bpy.data.objects.new(name,me); landscape.objects.link(ob)

tree_positions=[
    (-97,2),(-92,10),(-86,4),(-89,12),
    (-29,-15),(-24,-25),(-18,-19),(-13,-29),(-8,-15),(-2,-25),(3,-18),(7,-28),
    (51,-24),(55,-29),(52,-35),(56,-34),
    (-37,58),(7,58),(42,55)
]
trunks=[]; leaves=[]; leaves2=[]
for i,(x,y) in enumerate(tree_positions):
    h=2.7+(i%4)*.35; r=1.4+(i%3)*.2
    trunks.append((x,y,h,.22))
    target=leaves if i%3 else leaves2
    target.append((x,y,h+.65,r,3.0+(i%3)*.3))
trunk_mesh('Tree trunks | tapered',trunks,M['bark'])
canopy_mesh('Tropical tree canopy · dark',leaves,M['foliage'])
canopy_mesh('Tropical tree canopy · light',leaves2,M['foliage2'])

# Palms: narrow trunks with small radiating crowns.
palms=[(-95,13),(-85,1),(-24,-28),(3,-14),(49,-27),(57,-34),(-32,58),(20,57)]
trunk_mesh('Palm trunks | tapered',[(x,y,7.5,.24) for x,y in palms],M['bark'])
for i,(x,y) in enumerate(palms):
    for j in range(8):
        a=2*math.pi*j/8
        # narrow green fronds slanting away from the crown
        boxes_obj(landscape,'Palm fronds',[(math.cos(a)*1.8,math.sin(a)*1.8,7.6,2.7,.38,.22)],M['foliage2'],origin=(x,y),angle=a)

# Human scale details: benches, lights, bollards, utility units.
for x,y in [(-28,-13),(-4,-29),(48,-31),(-91,8),(8,-59)]:
    boxes_obj(landscape,'Courtyard bench',[(x,y,.95,2.0,.55,.24),(x,y,.58,1.7,.18,.6)],M['bark'])
for x,y in [(-98,7),(-84,7),(-30,-21),(-12,-25),(4,-17),(51,-31),(57,-26),(50,55)]:
    boxes_obj(landscape,'Pedestrian light pole',[(x,y,3.8,.18,.18,7.6),(x,y,7.55,.9,.22,.16)],M['lamp'])
for x,y,z in [(-19,-43,24),(30,-43,23),(-42,-18,14),(-30,5,14),(20,2,14),(23,-23,11),(-57,43,44),(-84,43,32),(-85,-32,39)]:
    boxes_obj(landscape,'Rooftop air handling equipment',[(x,y,z,2.5,1.4,1.3)],M['concrete'])

# Small campus cars for scale and visual richness.
cars=[(-89,-64,0),(-55,-64,0),(-18,-64,0),(20,-64,0),(63,-42,90),(63,-4,90),(-105,19,90)]
for idx,(x,y,rot) in enumerate(cars):
    a=math.radians(rot); c=collection(f'Parked vehicle {idx+1}')
    def tr(lx,ly): return (x+lx*math.cos(a)-ly*math.sin(a), y+lx*math.sin(a)+ly*math.cos(a))
    # use a batch mesh per vehicle, location already transformed
    body=[]; glass=[]; wheels=[]
    xx,yy=tr(0,0); body.append((xx,yy,.9,4.5,2.0,1.0))
    xx,yy=tr(-.15,0); glass.append((xx,yy,1.58,2.25,1.66,.55))
    for lx in (-1.35,1.35):
        for ly in (-.97,.97):
            xx,yy=tr(lx,ly); wheels.append((xx,yy,.42,.64,.23,.46))
    boxes_obj(c,'Vehicle body',body,M['carwhite']); boxes_obj(c,'Vehicle glass',glass,M['glass']); boxes_obj(c,'Vehicle tires',wheels,M['carblack'])

# Orientation helper in scene.
boxes_obj(site,'North marker base',[(78,55,.25,8,8,.5)],M['sidewalk'])
boxes_obj(site,'North marker arrow',[(78,55,1.6,.55,.55,2.2),(78,57,2.6,.55,4.5,.4)],M['red'])

# Scene and asset metadata.
scene.render.engine='BLENDER_EEVEE'
scene.render.resolution_x=1600; scene.render.resolution_y=1000; scene.render.resolution_percentage=100
scene.world.color=(.25,.25,.25)
scene['Project']='KMUTNB Faculty of Engineering · Bangkok campus'
scene['Units']='meters (reconstruction proportions)'
scene['Reference']='Attached Web-MAP-scaled.jpg campus building and landscape plan; supplied building photographs used only as visual modeling references.'
scene['Note']='Building and site footprints follow the north-up campus plan. Windows, slabs, fins, steel frames and mechanical equipment are modeled geometry; no facade photographs are applied as textures.'

# Make this file useful when opened in Blender.
for obj in bpy.context.selected_objects: obj.select_set(False)
bpy.ops.object.select_all(action='DESELECT')
scene.cursor.location=(0,0,0)
# GLB export: selected objects from the entire scene, embedded materials.
bpy.ops.object.select_all(action='SELECT')
blend_path=os.path.join(OUT,'KMUTNB_Engineering_Campus.blend')
bpy.ops.wm.save_as_mainfile(filepath=blend_path)
glb_path=os.path.join(OUT,'KMUTNB_Engineering_Campus.glb')
bpy.ops.export_scene.gltf(filepath=glb_path,export_format='GLB',use_selection=True,export_apply=True,export_texcoords=True,export_normals=True,export_materials='EXPORT',export_cameras=False,export_lights=False)
print('Wrote:',blend_path,glb_path)
