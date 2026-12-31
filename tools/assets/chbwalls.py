# replaces the two brick cells of walls.webp with bare hollow-block (CHB) party walls: grey, small blocks, part-plastered
import numpy as np,sys
from PIL import Image,ImageFilter
p='/home/user/pasada/game/tex/walls.webp'; im=Image.open(p).convert('RGB'); rng=np.random.default_rng(5); base=np.asarray(im.crop((1024,0,1536,512))).astype(float)
def nz(n,s): return np.asarray(Image.fromarray((rng.random((n,n))*255).astype('u1')).resize((512,512),Image.BICUBIC))/255.
for cell,k in (((0,0),.35),((0,512),.6)):
    R,C=34,14; y,x=np.mgrid[0:512,0:512]; r=(y*R//512); cx=(x*C/512+(r%2)*.5); c=np.floor(cx).astype(int); fy=y*R/512%1; fx=cx%1; mort=(fy<.12)|(fx<.05); v=rng.random((R+1,C+2))[r,c]; a=np.stack([140+v*22-12]*3,-1)*np.array([1.,.985,.95]); a[mort]*=.8; L=base.mean(2,keepdims=True)/base.mean(); a=a*(.45+.55*L); m=(nz(9,0)>1-k)&(y<470); m=np.asarray(Image.fromarray((m*255).astype('u1')).filter(ImageFilter.GaussianBlur(1.5)))[...,None]/255.; pl=base*.94; a=a*(1-m)+pl*m; im.paste(Image.fromarray(np.clip(a,0,255).astype('u1')),(cell[0],cell[1]))
im.save(p,quality=86,method=6)
t='/home/user/pasada/game/pack/tires'; Image.new('RGB',(16,16),(0,235,0)).save(t+'_m.webp',lossless=True); i=Image.open(t+'.webp').convert('RGB'); Image.fromarray((np.asarray(i).astype(float)*.62).astype('u1')).save(t+'.webp',quality=88)
