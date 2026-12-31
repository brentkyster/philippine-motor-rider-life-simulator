# Cuts the game's sound effects from real recordings (see CREDITS.md). SND = folder with dl/ and src/ downloads.
import os,sys,json,subprocess,wave,numpy as np
from scipy.signal import butter,sosfiltfilt,resample
SR=44100; D=os.environ['SND']+'/'; OUT='/home/user/pasada/game/audio'; rng=np.random.default_rng(3)
def rd(f,a=0,b=None):
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',D+f,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,'f4').astype(float); return x[int(a*SR):None if b is None else int(b*SR)]
def filt(x,lo=None,hi=None,n=2):
    if lo: x=sosfiltfilt(butter(n,lo/(SR/2),'high',output='sos'),x)
    if hi: x=sosfiltfilt(butter(n,hi/(SR/2),output='sos'),x)
    return x
def pitch(x,r): n=int(len(x)/r); return np.interp(np.arange(n)*r,np.arange(len(x)),x)
def trim(x,th=.02,pre=.004):
    i=np.flatnonzero(np.abs(x)>th*np.abs(x).max()); return x[max(0,i[0]-int(pre*SR)):i[-1]+int(.03*SR)]
def fade(x,a=.003,b=.04):
    x=x.copy(); b=min(b,len(x)/SR/3); na,nb=min(len(x),int(a*SR)),min(len(x),int(b*SR)); x[:na]*=np.linspace(0,1,na); x[len(x)-nb:]*=np.linspace(1,0,nb)**1.5; return x
def nz(x): return x/np.abs(x).max()
def mix(d,*p):
    o=np.zeros(int(d*SR))
    for t,g,y in p: i=int(t*SR); q=min(len(y),len(o)-i); o[i:i+q]+=g*y[:q]
    return o
def room(x,g=.18,t=.35):          # short outdoor reflections, so nothing sounds pasted on
    n=int(t*SR); ir=rng.normal(0,1,n)*np.exp(-np.arange(n)/SR*9/t); ir=filt(ir,250,4200); ir/=np.sqrt((ir**2).sum()); y=np.concatenate([x,np.zeros(n)]); return y+g*np.convolve(y,ir)[:len(y)] if len(x)<SR*.2 else y+g*np.fft.irfft(np.fft.rfft(y,2*len(y))*np.fft.rfft(ir,2*len(y)))[:len(y)]
M='src/Meta-open-sound/%s.ogg'; O='src/oga/%s'; K='src/ken/%s.wav'; E='dl/%s.wav'
def T(d): return np.arange(int(d*SR))/SR
def loop(x,sec,xf=.5):            # seamless: the tail is blended under the head at equal power
    n,k=int(sec*SR),int(xf*SR); y=x[:n+k].copy(); w=np.linspace(0,np.pi/2,k); y[:k]=y[:k]*np.sin(w)+y[n:n+k]*np.cos(w); return y[:n]
def level(x,win=.4):              # even out slow loudness drift so the loop does not pump
    k=int(win*SR); e=np.sqrt(np.convolve(np.pad(x**2,k,'reflect'),np.ones(k)/k,'same')[k:-k])+1e-6; return x/e
def save(n,o,br='96k'):
    w='/tmp/_%s.wav'%n
    with wave.open(w,'wb') as f: f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((np.clip(o,-1,1)*31000).astype('<i2').tobytes())
    subprocess.run(['ffmpeg','-y','-v','error','-i',w,'-c:a','libmp3lame','-b:a',br,OUT+'/%s.mp3'%n],check=True); os.remove(w); print(n,round(len(o)/SR,1),'s',os.path.getsize(OUT+'/%s.mp3'%n)//1024,'KB')
def peakloops():
    F={}
    idle=level(rd(E%'3-119455-A-44')[int(.3*SR):]); F['idle']=(loop(filt(idle,45,7000),3.9),.5)
    rev=level(rd(E%'4-186962-A-44')[int(1.9*SR):]); F['rev']=(loop(filt(rev,50,5200),2.5),.5)
    city=rd(M%[f for f in names if 'CityEuro' in f][0]); F['city']=(loop(level(filt(city,60),1.5),min(14,len(city)/SR-1.1),1),.4)
    night=rd(E%'4-181362-A-13'); F['night']=(loop(filt(night,500),4.2,.6),.35)
    rain=rd(M%[f for f in names if 'CityRain' in f][0]); F['rain']=(loop(level(filt(rain,120),1.),min(8,len(rain)/SR-1.1),1),.5)
    wind=rd(E%'5-179496-A-16'); F['wind']=(loop(level(filt(wind,70,2500),.8),4.2,.6),.5)
    J={}; o=[]; p=0
    for n,(y,pk) in F.items():
        y=y/np.percentile(np.abs(y),99.7)*pk; pad=int(.12*SR); y2=np.concatenate([y[-pad:],y,y[:pad]]); J[n]=[round((p+pad)/SR,4),round(len(y)/SR,4)]; o.append(y2); p+=len(y2)
    return np.concatenate(o),J
names=[f[:-4] for f in os.listdir(D+'src/Meta-open-sound')]
def sfx():
    F={}
    def add(n,y,pk=.7,b=.05):     # pk = loudness of the loudest 40 ms (or 8 ms for clicks), soft-limited
        y=fade(np.asarray(y,float),.002,b); k=int(SR*(.008 if len(y)<SR*.2 else .04)); h=filt(y,250) if len(y)>200 else y; e=np.sqrt(np.convolve(h**2,np.ones(k)/k,'same')).max(); y=y/(e+1e-9)*pk*.42; F[n]=np.tanh(y/.9)*.9
    idle=filt(rd(E%'3-119455-A-44'),45,8000); idle=nz(idle); revup=nz(rd(E%'4-186962-A-44',0,2.2))
    crank=nz(rd(M%'VEHCar_CarStartRunStop_OS_01',.35,1.45)); t=T(2.6); blip=np.interp(t,[0,.25,.6,1.2,2.6],[1.1,2.0,1.7,1.1,1.]); ph=np.cumsum(blip).astype(int)%len(idle); en=idle[ph]*np.interp(t,[0,.05,.3,1.2,2.2,2.6],[0,.9,1,.6,.5,0])
    add('start',mix(3.4,(0,.35,nz(trim(rd(K%'switch_002')))),(.12,.55,pitch(filt(crank,150),1.45)),(.78,1,en)),.8)
    h1=nz(rd(E%'4-178402-A-43',.08,.62)); h2=nz(rd(E%'2-125520-A-43',1.12,3.1)); h3=nz(rd(E%'5-179868-A-43',0,.85)); h4=nz(trim(rd(E%'1-17124-A-43'),.06)); h5=nz(rd(E%'2-54086-A-43',1.05,1.85))
    add('horn',room(fade(pitch(h1[:int(.34*SR)],1.18),.004,.05),.12),.6); add('horn2',room(fade(h5[:int(.5*SR)],.004,.06),.15),.5); add('car',room(fade(h2[:int(.55*SR)],.004,.08),.2),.5); add('car2',room(fade(h3,.01,.1),.2),.5); add('truck',room(fade(pitch(h2[:int(.8*SR)],.62),.01,.1)+.0,.25),.55)
    add('jeep',room(mix(1.6,*[(a,1,fade(pitch(h2[:int(d*r*SR)],r),.004,.03)) for a,d,r in ((0,.15,1.),(.17,.15,1.26),(.34,.15,1.5),(.51,.15,1.26),(.68,.5,2.))]),.2),.45)
    # tyres: band-limited friction noise with a wandering squeal, kept low
    t=T(.95); n=rng.normal(0,1,len(t)); wob=1+.03*filt(rng.normal(0,1,len(t)),None,9)*60; sq=sum(np.sin(2*np.pi*np.cumsum(f*(1-.12*t)*wob)/SR+f)*a for f,a in ((760,1),(812,.7),(1530,.35),(2290,.12))); add('screech',room(filt((filt(n,500,2600)*1.4+sq*.5*(.6+.4*filt(n,None,40)*8))*np.interp(t,[0,.04,.3,.7,.95],[0,1,.85,.45,0]),250,3400),.2),.5)
    ce=nz(rd(M%'VEHCar_CarEngineSlow_LOOP_01')); ci=nz(rd(M%'VEHCar_CarEngineHigh_LOOP_01')); t=T(2.6); u=t-1.25; r=1.02-.09*np.tanh(u*3.2)
    def go(x,k=1.,hi=2600): q=x[(np.cumsum(r)*k).astype(int)%len(x)]; g=1/(1+(u*3.1)**2); return filt(q,70,hi)*g
    add('pass',go(ce)+.35*filt(rng.normal(0,.3,len(t)),500,3500)/(1+(u*4)**2),.6,.3); add('pass2',go(idle,1.55,4200),.6,.3); add('pass3',go(pitch(ci,.62),1.,1800),.6,.3)
    coin=nz(trim(rd(M%'OBJCoin_CoinDrop_OS_01'),.03)); c2=nz(trim(rd(O%'coin_drop.wav'),.03)); reg=nz(trim(rd(O%'bell_02.ogg'))); lev=nz(trim(rd(M%'MECHLvr_LeverPull_OS_06'),.05)); paper=nz(trim(rd(O%'paper_02.ogg'),.05))
    add('coin',coin,.5); add('cash',room(mix(1.5,(0,.5,lev),(.2,.6,reg),(.3,.6,c2),(.42,.5,coin)),.1),.55)
    sw=lambda n:trim(rd(M%n),.03)
    add('click',sw('MECHSwtch_SwitchSmallOn_OS_02')[:int(.12*SR)],.3); add('tick',sw('MECHSwtch_SwitchSmallOff_OS_02')[:int(.1*SR)],.2); add('open',mix(.4,(0,1,nz(sw('WHSH_WhooshSmall_OS_03'))),(.1,.25,nz(sw('MECHSwtch_SwitchSmallOn_OS_01')))),.3); add('close',mix(.4,(0,1,nz(sw('WHSH_WhooshSmall_OS_01'))),(.08,.25,nz(sw('MECHSwtch_SwitchSmallOff_OS_02')))),.28)
    ch=lambda n,d,r=1.:fade(pitch(nz(sw('UIAlert_MusicTone_OS_0%d'%n)),r)[:int(d*SR)],.002,d*.6); add('ok',mix(.5,(0,1,nz(sw('UIClick_WoodConfirm_OS_01')))),.35); add('good',ch(2,.9),.34,.3); add('bad',sw('UIAlert_WoodError_OS_01'),.42); add('star',ch(5,.6),.3,.2); add('cam',mix(.3,(0,1,nz(sw('MECHSwtch_SwitchSmallOn_OS_01'))[:int(.2*SR)]),(.09,.7,nz(sw('MECHSwtch_SwitchSmallOff_OS_02')))),.38)
    phone=nz(trim(rd(M%'UIAlert_Notification_OS_02'))); vib=filt(np.sign(np.sin(2*np.pi*158*T(.32)))*.5,90,900)*np.interp(T(.32),[0,.02,.29,.32],[0,1,1,0]); add('ping',mix(1.7,(0,.8,phone),(.0,.22,vib),(.46,.22,vib)),.55)
    add('win',mix(2.4,(0,1,nz(trim(rd(M%'UIClick_CasualMusicalConfirm_OS_01')))),(.18,.35,c2),(.5,.3,coin)),.6,.3); bt=nz(rd(M%'UIMisc_BelltreeUp_OS_01',0,3.2)); add('level',mix(3.2,(0,.7,bt),(.42,.9,nz(trim(rd(M%'UIClick_CasualMusicalConfirm_OS_01'))))),.6,.6); add('fail',trim(rd(M%'UIAlert_CasualMusicalError_OS_01')),.5,.3); add('sleep',rd(M%'UIMisc_BelltreeDown_OS_01',0,3.6),.35,1.2)
    hit=nz(rd(O%'bfh1_metal_hit_05.ogg')); hit2=nz(rd(O%'bfh1_metal_hit_04.ogg')); trunk=nz(trim(rd(M%'VEHDoor_CarTrunkClose_OS_01'))); f2=nz(rd(O%'bfh1_metal_falling_02.ogg')); f1=nz(rd(O%'bfh1_metal_falling_01.ogg')); gl=nz(rd(O%'bfh1_glass_falling_02.ogg'))
    add('thud',room(mix(.6,(0,1,trunk),(0,.35,hit)),.12),.65); add('crash',room(mix(2.4,(0,1,trunk),(.01,.8,hit),(.04,.7,f2),(.3,.35,gl),(.55,.5,f1),(.9,.25,hit2)),.25,.6),.9,.3)
    th=rd(E%'3-144891-A-19'); add('thunder',filt(th,28,2400),.85,1.); add('rooster',room(trim(rd(E%'3-149189-A-1'),.05)[:int(2.6*SR)],.2),.5,.2)
    dg=trim(rd(E%'1-100032-A-0'),.05)[:int(1.4*SR)]; add('bark',room(dg,.2),.55,.1); dg=trim(rd(E%'3-155312-A-0'),.05)[:int(1.6*SR)]; add('bark2',room(dg,.2),.5,.1)
    pour=nz(level(filt(rd(E%'1-118559-A-17',.3,2.2),200,5000),.2)); add('pump',mix(2.3,(0,.7,lev),(.25,.35,pour*np.interp(np.arange(len(pour))/SR,[0,.2,1.6,1.9],[0,1,1,0])),(2.05,.6,nz(trim(rd(K%'switch_005'))))),.55)
    fk=nz(rd(O%'fork_on_dish_01.ogg')); f3=nz(rd(O%'fork_on_dish_02.ogg')); cr=nz(filt(rd(O%'Crunch_05.wav'),None,6000)); gulp=nz(rd(O%'swallow-01.flac')); add('eat',mix(1.9,(0,.45,fk),(.3,.55,cr),(.8,.35,f3),(1.0,.45,cr),(1.5,.6,gulp)),.5)
    rt=rd(O%'workshop - ratchet1.wav',0,1.3); ck=nz(trim(rd(O%'workshop - clink.wav'),.04)); add('wrench',mix(2.1,(0,.7,nz(rt)),(1.3,.6,ck)),.5)
    t=T(1.1); add('paint',filt(rng.normal(0,1,len(t)),2500,9000)*np.interp(t,[0,.03,.45,.5,.6,.63,1.05,1.1],[0,1,.9,0,0,1,.9,0]),.25)
    t=T(.8); f=2480+70*np.sin(2*np.pi*31*t+2*np.sin(2*np.pi*7*t)); w=(np.sin(2*np.pi*np.cumsum(f)/SR)*(.7+.3*np.sin(2*np.pi*31*t))+.35*filt(rng.normal(0,1,len(t)),1900,4200))*np.interp(t,[0,.02,.18,.21,.25,.7,.8],[0,1,1,0,1,.9,0]); add('whistle',room(w,.3),.35)
    add('knock',trim(rd(M%[f for f in names if 'DoorKnock' in f][0]),.05)[:int(1.4*SR)],.55,.1); add('door',mix(1.9,(0,.8,nz(trim(rd(M%'DOORGlas_GlassDoorOpen_OS_01'),.03))),(.22,.35,nz(rd(O%'bell_ding1.wav')))),.45,.3)
    spl=sorted(f for f in os.listdir(D+'src/oga') if 'splash' in f); print(spl); add('splash',filt(trim(rd(O%spl[1]),.04),120)[:int(1.2*SR)],.5,.15)
    add('bell',rd(E%'4-150364-A-46',0,4.6),.35,1.5); st=rd(M%[f for f in names if 'ConcreteWalk' in f][0]); add('step',trim(st,.05)[:int(.5*SR)],.35); add('kick',nz(trim(rd(M%'VEHMech_CarShiftStick_OS_01'))),.4)
    o=[];p=0;J={}; g=np.zeros(int(.12*SR))
    for n,y in F.items(): J[n]=[round(p/SR,4),round(len(y)/SR+.03,4)]; o+=[y,g]; p+=len(y)+len(g)
    return np.concatenate(o),J
a,ja=sfx(); save('sfx',a,'112k'); b,jb=peakloops(); save('loops',b,'112k'); json.dump({'sfx':ja,'loops':jb},open(OUT+'/sfx.json','w'),separators=(',',':')); print(len(ja),jb)
