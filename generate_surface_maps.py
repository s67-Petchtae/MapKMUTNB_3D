from PIL import Image
import numpy as np
import os

HERE=os.path.dirname(os.path.abspath(__file__))
SIZE=512
yy,xx=np.mgrid[0:SIZE,0:SIZE]
u=xx/SIZE; v=yy/SIZE
rng=np.random.default_rng(27)

def field(cutoff):
    raw=rng.normal(0,1,(SIZE,SIZE))
    f=np.fft.fft2(raw)
    fy=np.fft.fftfreq(SIZE)[:,None]; fx=np.fft.fftfreq(SIZE)[None,:]
    filt=np.exp(-((fx*fx+fy*fy)/(cutoff*cutoff)))
    a=np.fft.ifft2(f*filt).real
    return (a-a.mean())/(a.std()+1e-7)

coarse=field(.018); mid=field(.075); fine=field(.26)
def rgb(name, base, a=5,b=3,c=2, extra=None):
    n=coarse*a+mid*b+fine*c
    arr=np.zeros((SIZE,SIZE,3),dtype=np.float32)
    for ch,x in enumerate(base): arr[:,:,ch]=x+n
    if extra is not None: arr += extra[:,:,None]
    arr=np.clip(arr,0,255).astype(np.uint8)
    Image.fromarray(arr,'RGB').save(os.path.join(HERE,name+'.png'),optimize=True)
    return arr

concrete=rgb('tex_concrete',(222,221,214),5.6,2.8,1.4)
dark=rgb('tex_dark_stone',(65,72,74),4.4,3.2,2.0)
paint=rgb('tex_red_metal',(117,35,40),3.0,2.0,1.0)
orange=rgb('tex_orange_metal',(204,81,33),3.0,2.0,1.0)
asphalt=rgb('tex_asphalt',(48,55,58),7.0,7.0,4.0)
walk=rgb('tex_concrete_paving',(193,190,178),5.0,3.2,1.3)
roof_extra=np.sin(v*2*np.pi*42)*2.6
roof=rgb('tex_roof',(194,197,193),3.2,2.2,1.0,roof_extra)
track=rgb('tex_track',(144,66,54),5.0,3.0,1.8)
grass_extra=np.sin(v*2*np.pi*90+coarse)*1.4
grass=rgb('tex_grass',(59,94,52),10.0,7.0,7.0,grass_extra)
grass2=rgb('tex_grass_sun',(79,119,59),10.0,7.0,7.0,grass_extra)
fol=rgb('tex_foliage',(45,92,39),11.0,9.0,9.0)
fol2=rgb('tex_foliage_light',(77,120,49),10.0,8.0,8.0)
bark=rgb('tex_bark',(81,57,38),9.0,6.0,5.0)

# Reflective architectural glazing: cool tint, faint warm/cool reflections and
# thin mullion-like highlights. Each pane uses one repeated tile.
gnoise=coarse*2.2+mid*1.5+fine*.8
reflection=(np.maximum(0,1-np.abs(v-.22)/.045)*8 + np.maximum(0,1-np.abs(v-.78)/.07)*4)
gl=np.zeros((SIZE,SIZE,3),dtype=np.float32)
for ch,val in enumerate((48,66,74)): gl[:,:,ch]=val+gnoise+reflection
gl=np.clip(gl,0,255).astype(np.uint8)
Image.fromarray(gl,'RGB').save(os.path.join(HERE,'tex_glass.png'),optimize=True)
gl2=np.clip(gl.astype(np.float32)*np.array([1.28,1.28,1.20]),0,255).astype(np.uint8)
Image.fromarray(gl2,'RGB').save(os.path.join(HERE,'tex_glass_light.png'),optimize=True)

# Large-format pavers with quiet grout joints and subtle wear inside each tile.
pnoise=coarse*4+mid*2+fine*1.2
line=(np.mod(xx,80)<2)|(np.mod(yy,80)<2)
pav=np.zeros((SIZE,SIZE,3),dtype=np.float32)
for ch,val in enumerate((156,132,111)): pav[:,:,ch]=val+pnoise-np.where(line,29,0)
Image.fromarray(np.clip(pav,0,255).astype(np.uint8),'RGB').save(os.path.join(HERE,'tex_brick_paving.png'),optimize=True)

# Tangent-space surface normals from a fine periodic height field.
height=field(.23)*4.0+field(.08)*1.4
gy,gx=np.gradient(height)
normal=np.stack([128-gx*9,128-gy*9,np.full_like(gx,252)],axis=-1)
Image.fromarray(np.clip(normal,0,255).astype(np.uint8),'RGB').save(os.path.join(HERE,'tex_normal_concrete.png'),optimize=True)

print('Generated seamless PBR surface textures in',HERE)
