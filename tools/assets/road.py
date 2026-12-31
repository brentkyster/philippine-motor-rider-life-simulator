# Road surfaces that follow the lane (two lanes x 13.6 m) and the highway-furniture atlas.  run: python road.py TEXDIR TTFDIR PREVIEW
# Base scans: ambientCG (CC0). Wheel paths, joints, tar seals, patches and streaks are generated here.
import sys,glob,json; import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from scipy.ndimage import gaussian_filter as gf, zoom
TX,TT,OUT=sys.argv[1]+'/',sys.argv[2]+'/',sys.argv[3]; G='/home/user/pasada/game/tex/'; W,H=1024,2048; rng=np.random.default_rng(12)
def T(n,k='Color',w=1024,h=1024): return np.asarray(Image.open(glob.glob(TX+n+'_1K*'+k+'.jpg')[0]).convert('RGB').resize((w,h),Image.LANCZOS)).astype('f')/255
def tile(a,s): n=int(1024*s); b=np.asarray(Image.fromarray((a*255).astype('u1')).resize((n,n),Image.LANCZOS)).astype('f')/255; return np.tile(b,(H//n+1,W//n+1,1))[:H,:W]
def noise(sy,sx,m='wrap'):   # stretched tiling noise, 0..1
    n=gf(rng.random((H//4,W//4)),(sy/4,sx/4),mode=m); n=(n-n.min())/(n.max()-n.min()); return zoom(n,4,order=1)[:H,:W]
x=(np.arange(W)+.5)/W*6.8; y=(np.arange(H)+.5)/H*13.6; X,Y=np.meshgrid(x,y); L=X%3.4
wheel=sum(np.exp(-((L-c)/.36)**2) for c in (.85,2.55)); oil=np.exp(-((L-1.7)/.3)**2); edge=np.exp(-(np.minimum(L,3.4-L)/.16)**2)
def cracks(n,seed,branch=.35,steps=(60,240)):
    r=np.random.default_rng(seed); im=Image.new('L',(W,H),0); d=ImageDraw.Draw(im)
    def go(px,py,a,k,w):
        a0=a
        for _ in range(k):
            a+=r.normal(0,.42)-(a-a0)*.16; q=(px+np.cos(a)*7,py+np.sin(a)*7)
            for ox in (-W,0,W):
                for oy in (-H,0,H): d.line((px+ox,py+oy,q[0]+ox,q[1]+oy),fill=255,width=w)
            px,py=q
            if r.random()<.02 and k>40: go(px,py,a+r.choice([-1,1])*1.1,int(k*branch),max(1,w-1))
    for _ in range(n): go(r.random()*W,r.random()*H,r.choice([0,np.pi/2])+r.normal(0,.3),r.integers(*steps),2)
    return np.asarray(im).astype('f')/255
def nrm(h,k): gx=np.roll(h,-1,1)-np.roll(h,1,1); gy=np.roll(h,-1,0)-np.roll(h,1,0); n=np.dstack([-gx*k,gy*k,np.ones_like(h)]); n/=np.linalg.norm(n,axis=2,keepdims=True); return n*.5+.5
def save(n,a,q=84,size=None): im=Image.fromarray((np.clip(a,0,1)*255).astype('u1')); im=im.resize(size,Image.LANCZOS) if size else im; im.save(G+n+'.webp',quality=q,method=6); return im
def grey(a): return a.mean(2)
# --- asphalt overlay
fine=grey(tile(T('Asphalt015'),.5)); fine/=fine.mean(); mot=grey(tile(T('Asphalt025B'),1.)); mot/=mot.mean(); agg=grey(tile(T('Asphalt031'),.375)); agg/=agg.mean()
st=noise(300,3); st2=noise(520,9); blot=noise(60,40)
v=.335*(fine*.55+agg*.45)**.9*(.62+.38*mot)
v*=1+.10*wheel*(.6+.8*st2)-.17*oil*(.5+.9*blot)+.05*edge            # polished tracks, oil drip line
v*=1+(st-.5)*.34+(st2-.5)*.22                                         # long tyre and water streaks
pm=np.zeros((H,W),'f'); im=Image.new('L',(W,H),0); d=ImageDraw.Draw(im)
for (a,b,c,e,k) in ((60,300,420,760,150),(560,1180,940,1500,110),(150,1640,330,1760,170),(640,240,740,1010,95)): d.rectangle((a,b,c,e),fill=k)
pp=np.asarray(im.filter(ImageFilter.GaussianBlur(2.2))).astype('f')/255; pe=np.abs(gf((np.asarray(im)>0).astype('f'),3)-gf((np.asarray(im)>0).astype('f'),6))
v=v*(1-pp*.42)-pe*.10                                                 # utility cuts, darker newer mix with a sealed rim
cr=cracks(7,3); al=grey(tile(T('Asphalt021'),1.)); al=np.clip((gf(al,14)-al)*9,0,1)*np.clip((noise(110,90)-.56)*5,0,1)*(.3+wheel)
seal=gf(cr,2.4); seal=np.clip(seal*2.2,0,1); v=v*(1-.5*seal)*(1-.42*np.clip(al,0,1))
skid=np.zeros((H,W),'f'); 
for cx,y0,l in ((.95,3.,4.5),(2.45,3.2,4.),(4.4,8.,3.2)): skid+=np.exp(-((X-cx-.03*np.sin(Y*.7))/.085)**2)*np.clip(1-np.abs(Y-y0-l/2)/(l/2),0,1)**.4
v*=1-.26*np.clip(skid,0,1)*(.6+.6*st)
tint=np.dstack([1.0+.05*(st2-.5),np.ones_like(v),.985-.05*(st2-.5)]); A=v[...,None]*tint*np.array([1.01,1.,.985]); A=A+np.clip(fine-1.25,0,1)[...,None]*.12
h=(fine-1)*.5+(agg-1)*.4-cr*.9+seal*.25-al*.5-pp*.15; pa=save('lane',A)
save('lane_n',nrm(gf(h,.8),1.9),82,(512,1024))
# --- portland cement slabs, 4.53 m long, sawn joints with bitumen
c1=grey(tile(T('Concrete023'),.5)); c1/=c1.mean(); c2=grey(tile(T('Concrete030'),1.)); c2/=c2.mean(); c3=grey(tile(T('Asphalt005'),.375)); c3/=c3.mean()
slab=(np.floor(Y/4.5334)*2+np.floor(X/3.4)).astype(int); tone=np.array([1.,.93,.96,1.05,.9,1.01])[slab%6]
broom=np.repeat(gf(rng.random((H,1)),(.8,0),mode='wrap'),W,1); broom=(broom-broom.mean())/broom.std()
v=.60*(c1*.45+c2*.25+c3*.3)*tone*(1+broom*.018); v*=1-.10*wheel*(.5+st2)-.20*oil*(.35+blot)+(st-.5)*.16+(noise(90,70)-.5)*.16
wob=(noise(8,24)-.5)*.05; jy=np.abs((Y+wob+2.2667)%4.5334-2.2667); jx=np.abs((X+wob+1.7)%3.4-1.7); j=np.clip(1-jy/.028,0,1)+np.clip(1-jx/.022,0,1); jt=np.clip(1-jy/.075,0,1)**.5*(noise(14,60)>.47)+np.clip(1-jx/.06,0,1)**.5*(noise(90,10)>.55)
cr=cracks(5,8); im=Image.new('L',(W,H),0); d=ImageDraw.Draw(im); d.polygon([(0,683),(150,683),(96,780),(0,800)],fill=255); d.polygon([(512,1366),(512,1210),(640,1240),(700,1366)],fill=255); d.rectangle((520,30,800,330),fill=150)
pt=np.asarray(im.filter(ImageFilter.GaussianBlur(2))).astype('f')/255; seal=np.clip(gf(cr,2.)*2.4,0,1)
v=v*(1-.62*np.clip(jt,0,1))*(1-.6*np.clip(j,0,1))*(1-.55*seal); v=v*(1-pt)+pt*(.27*(fine*.6+agg*.4))
B=v[...,None]*np.array([1.02,.995,.94]); pb=save('slab',B)
save('slab_n',nrm(gf((c1-1)*.35+(c3-1)*.4+broom*.02-np.clip(j,0,1)*1.3-cr*.8-pt*.3,.8),1.9),82,(512,1024))
# --- atlas
N=2048; at=Image.new('RGB',(N,N),'#777'); UV={}; cur=[0,0,0]
FN={'a':'Anton-Regular','b':'ArchivoBlack-Regular','s':'AlfaSlabOne-Regular','l':'Lobster-Regular','k':'Kanit-Bold','i':'Kanit-ExtraBoldItalic','c':'BarlowCondensed-Bold'}
F=lambda f,s: ImageFont.truetype(TT+FN[f]+'.ttf',int(s))
def put(n,im):
    w,h=im.size
    if cur[0]+w+4>N: cur[0]=0; cur[1]+=cur[2]+4; cur[2]=0
    X0,Y0=cur[0]+2,cur[1]+2; assert Y0+h<=N,(n,Y0+h); at.paste(im,(X0,Y0)); UV[n]=[round((X0+1.5)/N,5),round(1-(Y0+h-1.5)/N,5),round((X0+w-1.5)/N,5),round(1-(Y0+1.5)/N,5)]; cur[0]+=w+4; cur[2]=max(cur[2],h)
def base(n,w,h,c,k=1.,amt=.7): a=grey(T(n)); s=int(1024*k); a=np.asarray(Image.fromarray((a*255).astype('u1')).resize((s,s),Image.LANCZOS)).astype('f')/255; a=np.tile(a,(h//s+1,w//s+1))[:h,:w]; a=a/a.mean(); c=np.array([int(c[i:i+2],16) for i in (1,3,5)])/255; return np.clip(c*((1-amt)+amt*a[...,None]),0,1)
def dirt(a,k=.4):
    h,w=a.shape[:2]; n=np.repeat(gf(rng.random((1,w)),(0,3)),h,0); n=(n-n.mean())/n.std(); yy=np.linspace(0,1,h)[:,None]; g=gf(rng.random((h,w)),18); g=(g-g.mean())/(g.std()+1e-6)
    m=1-k*np.clip(n*.5,0,1)*(1-yy)**.8-k*.8*np.clip((yy-.78)/.22,0,1)**1.4+g*.035; return np.clip(a*m[...,None],0,1)
I=lambda a: Image.fromarray((np.clip(a,0,1)*255).astype('u1'))
def text(d,box,s,f,c):
    x0,y0,x1,y1=box; z=y1-y0
    while z>7:
        b=F(f,z).getbbox(s)
        if b[2]-b[0]<=x1-x0 and b[3]-b[1]<=y1-y0: break
        z-=2
    d.text(((x0+x1)/2,(y0+y1)/2),s,font=F(f,z),fill=c,anchor='mm')
con=base('Concrete023',500,300,'#aaaba8',.5,.7); put('conc',I(dirt(con,.24)))                 # raw concrete with run-off streaks
bar=base('Concrete023',500,110,'#c4bfb2',.5,.8); yy,xx=np.mgrid[0:110,0:500]; hz=((xx+yy*1.0)//52%2).astype(bool); m=(yy>16)&(yy<74); chip=gf(rng.random((110,500)),2.2)>.425; bar[m&hz&chip]=[.86,.66,.10]; bar[m&~hz&chip]=[.10,.10,.10]; put('bar',I(dirt(bar,.4)))     # barrier with hazard stripes
par=base('Concrete023',500,110,'#c2bdaf',.5,.9); put('par',I(dirt(par,.55)))
kb=base('Concrete023',500,60,'#c9c2ae',.4,.8); xx=np.mgrid[0:60,0:500][1]; blk=(xx//62%2).astype(bool); chip=gf(rng.random((60,500)),2.)>.42; kb[blk&chip]=[.84,.64,.09]; kb[~blk&chip]=[.11,.11,.11]; put('kerb',I(dirt(kb,.35)))
def puta(n,x,y,im):
    w,h=im.size; at.paste(im,(x,y)); UV[n]=[round((x+1.5)/N,5),round(1-(y+h-1.5)/N,5),round((x+w-1.5)/N,5),round(1-(y+1.5)/N,5)]
g=base('Concrete023',500,176,'#a9acad',.5,.55); g[:,:5]*=.72; g[:,495:]*=.8; g[:,166:168]*=.93; g[:,332:334]*=.93; puta('gird',508,118,I(dirt(g,.1)))   # smooth precast girder segment
g=base('Concrete023',240,176,'#acaeae',.5,.6); g[58:60]*=.86; g[118:120]*=.86; puta('pier',1014,118,I(dirt(g,.16)))
def fence(c):
    a=np.zeros((180,360,3)); a[:]=base('PaintedMetal004',360,180,c,.4,.5)*.32
    im=I(a); d=ImageDraw.Draw(im); C=tuple(int(c[i:i+2],16) for i in (1,3,5)); D=tuple(int(v*.7) for v in C)
    for i in range(0,360,15): d.rectangle((i,0,i+7,180),fill=C); d.line((i+7,0,i+7,180),fill=D)
    for q in (4,86,164): d.rectangle((0,q,360,q+11),fill=C); d.line((0,q+11,360,q+11),fill=D)
    return I(dirt(np.asarray(im).astype('f')/255,.35))
put('f_green',fence('#4c7a5b')); put('f_pink',fence('#b86c86'))
put('deck',I(dirt(base('PaintedMetal004',400,90,'#3f6b50',.5,.7),.5))); put('steps',I(np.where((np.mgrid[0:240,0:200][0]//12%2)[...,None]==0,base('Concrete023',200,240,'#a8a294',.4,.8),base('Concrete023',200,240,'#6d6960',.4,.8))))
def ad(n,w,h,fn): im=Image.new('RGB',(w,h)); d=ImageDraw.Draw(im); fn(im,d,w,h); put(n,I(dirt(np.asarray(im).astype('f')/255,.13)))
IM='/home/user/pasada/game/img/'
def fit(p,w,h,cy=.5): i=Image.open(p).convert('RGB'); k=max(w/i.width,h/i.height); i=i.resize((int(i.width*k)+1,int(i.height*k)+1),Image.LANCZOS); x0=(i.width-w)//2; y0=int((i.height-h)*cy); return i.crop((x0,y0,x0+w,y0+h))
def a1(im,d,w,h): im.paste(fit(IM+'food.webp',w,h,.4)); d.rectangle((0,int(h*.70),w,h),fill='#b3161d'); text(d,(20,h*.72,w-20,h*.88),'GUTOM? BUSOG NA YAN.','k','#fff'); text(d,(20,h*.88,w-20,h*.97),'I-DOWNLOAD ANG BUSOG APP','c','#ffe27a')
def a2(im,d,w,h): im.paste(fit(IM+'ride.webp',w,h,.4)); d.rectangle((0,0,w,int(h*.26)),fill='#0c6f66'); text(d,(20,6,w-20,h*.25),'TRAPIK? HATID NA!','i','#fff')
def grad(im,a,b): w,h=im.size; t=np.linspace(0,1,h)[:,None,None]; A=np.array([int(a[i:i+2],16) for i in (1,3,5)]);C=np.array([int(b[i:i+2],16) for i in (1,3,5)]); im.paste(Image.fromarray(np.broadcast_to(A*(1-t)+C*t,(h,w,3)).astype('u1')))
def a3(im,d,w,h):
    grad(im,'#23496e','#e8b27c')
    for i,(q,r) in enumerate(((.60,.62),(.70,.80),(.81,.56),(.90,.70))): 
        x0=int(w*q); x1=x0+int(w*.09); d.rectangle((x0,int(h*(1-r)),x1,h),fill=(32+i*7,44+i*6,58+i*6)); [d.rectangle((a,b,a+5,b+6),fill=(255,214,140) if (a*7+b*3)%5<3 else (90,100,112)) for a in range(x0+5,x1-6,10) for b in range(int(h*(1-r))+8,h-6,13)]
    text(d,(24,h*.14,w*.57,h*.40),'BUHAY KONDO','b','#fff'); text(d,(24,h*.42,w*.57,h*.56),'TANAW ANG TRAPIK MULA SA ITAAS','c','#fff'); text(d,(24,h*.62,w*.57,h*.84),'P9,800 / BUWAN','a','#ffd860')
def a4(im,d,w,h): grad(im,'#f2c312','#e39a0c'); text(d,(30,h*.10,w-30,h*.46),'LOAD MO, SAGOT KO','s','#17222e'); text(d,(30,h*.50,w-30,h*.68),'TATAK LOAD · LAHAT NG NETWORK','c','#17222e'); d.rectangle((w*.2,h*.74,w*.8,h*.92),fill='#17222e'); text(d,(w*.22,h*.75,w*.78,h*.91),'SA SUKI MONG TINDAHAN','k','#ffd860')
for n,f in (('ad1',a1),('ad2',a2),('ad3',a3),('ad4',a4)): ad(n,660,370,f)
def tp(n,bg,L,w=660,h=130):
    im=Image.new('RGB',(w,h),bg); d=ImageDraw.Draw(im)
    for s,f,c,a,b in L: text(d,(18,h*a,w-18,h*b),s,f,c)
    a=np.asarray(im).astype('f')/255; yy,xx=np.mgrid[0:h,0:w]; a*=(1+.09*np.sin(xx*.04+yy*.03)+.05*np.sin(xx*.013-yy*.05))[...,None]; put(n,I(dirt(a,.15)))
tp('o1','#15502f',[('SELPON SIRA? DITO GAWA.','b','#f1f1ea',.06,.52),('CELLPHONE · LAPTOP · TABLET','c','#ffd64a',.58,.92)]); tp('o2','#f2eedf',[('TUBERO · SIPSIP POZO NEGRO','a','#1c3f9a',.06,.58),('TAWAG LANG, 24 ORAS','k','#b3161d',.62,.92)]); tp('o3','#173f8f',[('MAG-HELMET. MAY NAGHIHINTAY SA IYO.','k','#fff',.10,.56),('PAALALA NG BARANGAY','c','#ffd64a',.62,.90)]); tp('o4','#a3141d',[('BUY 1 TAKE 1 LUMPIA','s','#ffe27a',.08,.56),('HANGGANG KATAPUSAN NG BUWAN','c','#fff',.62,.90)])
def pa_(n,bg,fg,L,w=250,h=420): im=Image.new('RGB',(w,h),bg); d=ImageDraw.Draw(im); d.rectangle((0,0,w,h*.12),fill=fg); d.rectangle((0,h*.88,w,h),fill=fg); [text(d,(14,h*a,w-14,h*b),s,f,c) for s,f,c,a,b in L]; put(n,I(dirt(np.asarray(im).astype('f')/255,.2)))
pa_('p1','#123c7c','#f0c21e',[('INGAT','a','#fff',.18,.40),('KABAYAN','a','#f0c21e',.40,.58),('SEGURO SA MOTOR','c','#fff',.62,.70),('P49 / BUWAN','k','#fff',.72,.82)]); pa_('p2','#f1efe6','#1f7a4c',[('SARIWA','l','#1f7a4c',.17,.40),('ICE BUKO','a','#c4161c',.42,.62),('10 PISO LANG','k','#222222',.68,.80)])
def sg(n,bg,L,w,h,bd='#fff'): im=Image.new('RGB',(w,h),bg); d=ImageDraw.Draw(im); d.rectangle((5,5,w-6,h-6),outline=bd,width=4); [text(d,(14,h*a,w-14,h*b),s,f,c) for s,f,c,a,b in L]; put(n,I(dirt(np.asarray(im).astype('f')/255,.12)))
sg('tawid','#b3161d',[('BAWAL TUMAWID','a','#fff',.10,.46),('NAKAMAMATAY','a','#ffd64a',.48,.78),('GUMAMIT NG FOOTBRIDGE','c','#fff',.80,.93)],300,200); sg('motor','#1b57a6',[('MOTORCYCLE','k','#fff',.12,.50),('LANE','k','#fff',.52,.88)],240,150)
for n,c in dict(galv='#a9adae',dark='#2b2c2e',green='#3c6a4e',lampg='#f3ead0',white='#dedbd0',plant='#4d6b35',plant2='#6c8a48').items(): put(n,I(base('PaintedPlaster001',60,60,c,.1,.6)))
# train side and front, checkpoint and street signs, road-works
def train(w=640,h=130):
    im=Image.new('RGB',(w,h),'#d9dcdc'); d=ImageDraw.Draw(im); d.rectangle((0,0,w,14),fill='#9aa0a3'); d.rectangle((0,84,w,100),fill='#1f4f9c'); d.rectangle((0,100,w,106),fill='#e3b21f'); d.rectangle((0,118,w,h),fill='#4a4d50')
    for i in range(8):
        x=14+i*79
        if i%2: d.rectangle((x,22,x+62,112),fill='#c3c7c8',outline='#7f8587',width=2); d.rectangle((x+7,30,x+28,76),fill='#1d2a33'); d.rectangle((x+34,30,x+55,76),fill='#1d2a33'); d.line((x+31,22,x+31,112),fill='#7f8587',width=2)
        else: d.rectangle((x,28,x+66,76),fill='#1d2a33',outline='#8b9193',width=2); d.line((x,40,x+66,40),fill='#5d6a72',width=2); d.polygon([(x+8,76),(x+26,28),(x+38,28),(x+20,76)],fill='#2c3d48')
    return I(dirt(np.asarray(im).astype('f')/255,.16))
put('train',train())
im=Image.new('RGB',(150,150),'#d9dcdc'); d=ImageDraw.Draw(im); d.rectangle((14,26,136,82),fill='#16222b'); d.rectangle((0,96,150,112),fill='#1f4f9c'); d.rectangle((0,112,150,118),fill='#e3b21f'); d.rectangle((30,8,120,22),fill='#141414'); text(d,(34,8,116,21),'TREN','c','#ffb43a'); [d.ellipse((x,122,x+18,138),fill='#fff3cf') for x in (12,120)]; put('trainf',im)
sg('chk','#1c3f8a',[('CHECKPOINT','a','#fff',.10,.48),('PULIS · POLICE','k','#ffd64a',.50,.72),('MAGDAHAN-DAHAN','c','#fff',.75,.92)],300,200); sg('sakay','#1b57a6',[('SAKAYAN','a','#fff',.10,.50),('BABAAN','a','#ffd64a',.50,.90)],200,150)
sg('notow','#f2efe4',[('NO PARKING','a','#b3161d',.10,.46),('TOW-AWAY ZONE','k','#b3161d',.50,.72),('24 ORAS','c','#222222',.74,.92)],200,150,'#b3161d'); sg('umihi','#f2efe4',[('BAWAL','a','#b3161d',.06,.42),('UMIHI DITO','a','#b3161d',.42,.72),('MULTA P500','k','#222222',.75,.93)],220,150,'#b3161d'); sg('works','#e8a30f',[('MEN AT WORK','a','#17181a',.12,.54),('PASENSYA NA PO','c','#17181a',.58,.88)],240,150,'#17181a')
im=Image.new('RGB',(150,150),'#f1efe6'); d=ImageDraw.Draw(im); d.ellipse((6,6,144,144),fill='#c4161c'); d.ellipse((24,24,126,126),fill='#f1efe6'); text(d,(36,40,114,110),'40','k','#17181a'); put('speed',im)
im=Image.new('RGB',(120,120),'#e0561b'); d=ImageDraw.Draw(im); d.rectangle((0,34,120,58),fill='#ecebe4'); d.rectangle((0,76,120,94),fill='#ecebe4'); put('cone',I(dirt(np.asarray(im).astype('f')/255,.2)))
im=Image.new('RGB',(300,150),'#e0561b'); d=ImageDraw.Draw(im); [d.rectangle((x,20,x+60,64),fill='#ecebe4') for x in (20,120,220)]; text(d,(40,84,260,132),'ROAD WORK','k','#ecebe4'); put('plas',I(dirt(np.asarray(im).astype('f')/255,.25)))
im=Image.new('RGB',(640,90),'#1c3f8a'); d=ImageDraw.Draw(im); [d.rectangle((x,0,x+40,90),fill='#dfe3ea') for x in range(0,640,80)]; put('tent',I(dirt(np.asarray(im).astype('f')/255,.2)))
for n,c in dict(red='#b3231c',orange='#dd5a1c',navy='#22345c',yellow='#d9a520').items(): put(n,I(base('PaintedPlaster001',60,60,c,.1,.6)))
print(cur,len(UV)); at.save(G+'high.webp',quality=84,method=6); json.dump(UV,open(G+'high.json','w'),separators=(',',':'))
o=Image.new('RGB',(2048,1024)); o.paste(pa.resize((512,1024)),(0,0)); o.paste(pb.resize((512,1024)),(512,0)); o.paste(at.resize((1024,1024)),(1024,0)); o.save(OUT)
