# plain party walls: softer rain streaks and greyer cement, plus faint formwork joints
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as gf
p='/home/user/pasada/game/tex/walls.webp'; a=np.asarray(Image.open(p).convert('RGB')).astype('f'); rng=np.random.default_rng(3)
for i in range(8):
    y,x=i//4*512,i%4*512; c=a[y:y+512,x:x+512]; g=c.mean(2,keepdims=True); red=((c[...,0]-c[...,2])>60)[...,None]; c=np.where(red,c,g+(c-g)*.45)
    if i in (1,2,6): b=gf(c,(14,14,0)); c=b*.75+b.mean((0,1))*.25+(c-b)*.38+gf(rng.normal(0,1,(512,512)),.8)[...,None]*4; c[168:171]*=.9; c[340:343]*=.9; c[:,255:257]*=.94
    a[y:y+512,x:x+512]=c
Image.fromarray(np.clip(a,0,255).astype('u1')).save(p,quality=86,method=6)
