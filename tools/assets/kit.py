# Street-stall texture atlas: stalls, carts, block walls, gates, tarpaulins. run: python kit.py TEXDIR TTFDIR
import sys,glob,json,random; import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
TX,TT=sys.argv[1]+'/',sys.argv[2]+'/'; G='/home/user/pasada/game/tex/'; rr=random.Random(4); rng=np.random.default_rng(4); S=2048; at=Image.new('RGB',(S,S),'#777'); UV={}; cur=[0,0,0]
FN={'a':'Anton-Regular','b':'ArchivoBlack-Regular','s':'AlfaSlabOne-Regular','l':'Lobster-Regular','k':'Kanit-Bold','i':'Kanit-ExtraBoldItalic','c':'BarlowCondensed-Bold','m':'PermanentMarker-Regular'}
def F(f,s): return ImageFont.truetype(TT+FN[f]+'.ttf',int(s))
def tx(n,w,h,sc=1.): im=Image.open(sorted(glob.glob(TX+n+'*_Color.jpg'))[0]).convert('RGB'); k=int(im.width/sc); im=im.crop((0,0,min(k,im.width),min(int(k*h/w),im.height))); return im.resize((w,h),Image.LANCZOS)
def mul(im,c): a=np.asarray(im).astype(float)/255; l=a.mean(2,keepdims=True); l=l/l.mean(); c=np.array([int(c[i:i+2],16) for i in (1,3,5)])/255; return Image.fromarray((np.clip(c*(.35+.65*l),0,1)*255).astype('u1'))
def grime(im,k=.35):       # rain streaks from the top, splash dirt at the foot
    a=np.asarray(im).astype(float); h,w=a.shape[:2]; n=np.repeat(rng.random((1,w)),h,0); n=np.asarray(Image.fromarray((n*255).astype('u1')).filter(ImageFilter.GaussianBlur(3)))/255.; y=np.linspace(0,1,h)[:,None]; m=1-k*np.clip((n-.45)*4,0,1)*(1-y)**1.5-k*.9*np.clip((y-.82)/.18,0,1)**1.6; b=np.asarray(Image.fromarray((rng.random((h//8+1,w//8+1))*255).astype('u1')).resize((w,h),Image.BICUBIC))/255.; return Image.fromarray(np.clip(a*(m*(.9+.16*b))[...,None],0,255).astype('u1'))
def put(n,im):
    w,h=im.size
    if cur[0]+w+4>S: cur[0]=0; cur[1]+=cur[2]+4; cur[2]=0
    x,y=cur[0]+2,cur[1]+2; at.paste(im,(x,y)); UV[n]=[round((x+1)/S,5),round(1-(y+h-1)/S,5),round((x+w-1)/S,5),round(1-(y+1)/S,5)]; cur[0]+=w+4; cur[2]=max(cur[2],h)
def text(d,box,s,f,c,out=None,al='mm'):
    x0,y0,x1,y1=box; z=y1-y0
    while z>6 and (d.textlength(s,font=F(f,z))>x1-x0 or sum(np.diff(np.array(F(f,z).getbbox(s)).reshape(2,2)[:,1]))>y1-y0): z-=2
    d.text(((x0+x1)/2,(y0+y1)/2),s,font=F(f,z),fill=c,anchor='mm',stroke_width=2 if out else 0,stroke_fill=out)
sh=Image.open(G+'shops.webp').convert('RGB')
for n,(r,c) in dict(nena=(0,0),boy=(3,2),lugaw=(0,6),tapsi=(1,5),pansit=(2,6),isaw=(2,5),vulcan=(2,4),lechon=(3,4)).items(): put(n,sh.crop((c*384+6,r*384+2,c*384+378,r*384+380)))
put('roof',grime(tx('CorrugatedSteel007A',500,378,1.4),.3))
for n,c in (('gateg','#2f6b4a'),('gater','#7c2f2a'),('gateb','#3a5f86')): im=mul(tx('CorrugatedSteel005',372,270,2.),c); d=ImageDraw.Draw(im); [d.rectangle((x-4,0,x+4,270),fill=tuple(int(v*.55) for v in im.getpixel((9,150)))) for x in (4,186,368)]; [d.rectangle((0,y-4,372,y+4),fill=tuple(int(v*.6) for v in im.getpixel((9,150)))) for y in (4,135,266)]; put(n,grime(im,.4))
def chb(w,h,paint=None):  # hollow blocks: 40 x 20 cm, mortar lines, partly skimmed
    a=tx('Concrete034' if glob.glob(TX+'Concrete034*') else 'Concrete032',w,h,1.); im=mul(a,'#9b9993'); d=ImageDraw.Draw(im); bw,bh=w/8,h/11
    for r in range(11):
        for c in range(-1,9): x=(c+(r%2)*.5)*bw; v=rr.randint(-13,13); y=r*bh; ov=Image.new('RGB',(int(bw)-3,int(bh)-3),(128+v*3,)*3); reg=im.crop((int(x)+2,int(y)+2,int(x)+2+ov.width,int(y)+2+ov.height)); im.paste(Image.blend(reg,ov,.16),(int(x)+2,int(y)+2)); d.rectangle((x,y,x+bw,y+bh),outline=(112,110,104),width=2)
    if paint: p=mul(tx('Plaster003',w,h,1.),paint); m=Image.fromarray((rng.random((9,14))*255).astype('u1')).resize((w,h),Image.BICUBIC).point(lambda v:255 if v>70 else 0).filter(ImageFilter.GaussianBlur(1.2)); im=Image.composite(p,im,m)
    return grime(im,.5)
put('chb',chb(500,270)); put('chbp',chb(500,270,'#c9c3ae')); put('chbg',chb(500,270,'#8fa893')); put('ply',grime(tx('Planks012',372,270,2.),.35))
def cart(n,t,sub,bg,fg,f='a',w=500,h=170):
    im=mul(tx('PaintedMetal004',w,h,2.),bg); d=ImageDraw.Draw(im); d.rectangle((6,6,w-7,h-7),outline=fg,width=4); text(d,(26,20,w-26,h*.62),t,f,fg); text(d,(40,h*.68,w-40,h-24),sub,'c',fg); put(n,grime(im,.22))
cart('c_fish','FISHBALL · KIKIAM','KWEK-KWEK · SQUIDBALL  P20 / 5 PCS','#c9201f','#ffe27a'); cart('c_isaw','ISAW · BETAMAX','ADIDAS · HOTDOG · BARBECUE  P10 UP','#1b1b1b','#ff9c2a','m'); cart('c_buko','BUKO JUICE','PALAMIG · SAGO\'T GULAMAN  P25','#1f8a4c','#ffffff','l'); cart('c_banana','BANANA CUE','TURON · KAMOTE CUE  P20','#e3a81a','#5a1a0e','s'); cart('c_mais','MAIS · BALUT','PENOY · CHICHARON · MANI','#e8e2cf','#a3161d','b'); cart('c_sorb','SORBETES','UBE · KESO · TSOKOLATE  P20','#f4f0e4','#1d58a8','l')
# glass display of cooked dishes
im=Image.new('RGB',(500,190),'#b9c2c2'); d=ImageDraw.Draw(im); d.rectangle((0,0,500,190),fill='#5b605c'); 
for r in range(2):
    for c in range(5):
        x,y=8+c*98,14+r*88; d.rectangle((x,y,x+90,y+70),fill='#d9dcda'); col=[('#7a2f12','#b85a22'),('#4f7d2a','#8fae4a'),('#c98f2a','#e8c46a'),('#5a2a14','#8a4a26'),('#d8d2bd','#efe9d4')][(c+r*2)%5]; d.rectangle((x+5,y+6,x+85,y+64),fill=col[0]); [d.ellipse((a,b,a+rr.randint(6,15),b+rr.randint(5,10)),fill=col[rr.randint(0,1)]) for a,b in ((rr.randint(x+6,x+72),rr.randint(y+8,y+54)) for _ in range(46))]
for c in range(6): d.rectangle((c*98,0,c*98+6,190),fill='#c7cccb')
g=Image.new('RGB',im.size,'#e6f2f2'); put('estante',Image.blend(im.filter(ImageFilter.GaussianBlur(.7)),g,.14))
def tarp(n,lines,bg,w=250,h=300,stripe=None):
    im=Image.new('RGB',(w,h),bg); d=ImageDraw.Draw(im)
    if stripe: d.rectangle((0,int(h*.72),w,h),fill=stripe)
    y=16
    for s,f,c,k in lines: H=h*k; text(d,(14,y,w-14,y+H-8),s,f,c); y+=H
    a=np.asarray(im).astype(float); yy,xx=np.mgrid[0:h,0:w]; a*=(1+.07*np.sin(xx*.05+yy*.021)+.04*np.sin(xx*.021-yy*.043))[...,None]; put(n,grime(Image.fromarray(np.clip(a,0,255).astype('u1')),.16))
tarp('t_fiesta',[('HAPPY','l','#ffffff',.2),('FIESTA!','s','#ffe14a',.24),('MABUHAY PO KAYO','c','#ffffff',.12),('BARANGAY COUNCIL','c','#ffffff',.1)],'#1c4fa0',stripe='#c4161c'); tarp('t_rent',[('ROOM','a','#c4161c',.25),('FOR RENT','a','#c4161c',.22),('LADIES / GENTS','c','#222222',.12),('INQUIRE INSIDE','k','#1c3f8a',.12)],'#f6f2e4'); tarp('t_grad',[('CONGRATULATIONS!','k','#ffffff',.12),('ATE JENNY','s','#ffe14a',.2),('CUM LAUDE','a','#ffffff',.17),('PROUD PAMILYA SANTOS','c','#ffffff',.1)],'#14603a',stripe='#e8b820'); tarp('t_liga',[('LIGA NG','k','#ffffff',.12),('BASKETBOL','a','#ffd21f',.24),('OPEN FOR ALL','k','#ffffff',.13),('COVERED COURT 6PM','c','#ffffff',.11)],'#a3141d',stripe='#1a1a1a')
def wide(n,t,sub,bg,fg,w=1000,h=150): im=Image.new('RGB',(w,h),bg); d=ImageDraw.Draw(im); d.rectangle((5,5,w-6,h-6),outline=fg,width=5); text(d,(60,16,w-60,h*.66),t,'s',fg); text(d,(120,h*.68,w-120,h-18),sub,'c',fg); put(n,grime(im,.2))
wide('arch','MABUHAY! BARANGAY','MAGMANEHO NANG DAHAN-DAHAN · MAY MGA BATANG NAGLALARO','#1c4fa0','#ffffff'); wide('bawal','BAWAL MAGTAPON NG BASURA DITO','MULTA P500 · CCTV · BARANGAY ORDINANCE','#f3ead0','#b3161d',620,150)
cur[0]=0; cur[1]+=cur[2]+4; cur[2]=0
for n,c in dict(red='#c5282a',yellow='#e8b41f',blue='#1f5fae',green='#22804b',white='#e9e6dc',orange='#dd6a22',steel='#9ea3a5',dark='#2a2a2b',wood='#7d5a3a',tarpb='#2f6fc0',conc='#a19e96',food='#c0742b',oil='#7a4a16',ice='#b98bd0',tire='#19191a',rust='#7a4a34',coal='#3a1a10').items(): im=mul(tx('PaintedPlaster001',60,60,6.),c); put(n,im)
print(cur,len(UV)); at.save(G+'kit.webp',quality=84,method=6); json.dump(UV,open('/home/user/pasada/game/tex/kit.json','w'),separators=(',',':')); at.resize((1024,1024)).save(sys.argv[3])
