# list loose pieces of a packed bike part, or drop some: comps.py bike part [min_y] [drop id,id]
import json,sys,numpy as np
D='/home/user/pasada/game/pack/'; J=json.load(open(D+'pack.json')); B=bytearray(open('/home/user/pasada/tools/work/pack.bin','rb').read())
n,pt=sys.argv[1:3]; my=float(sys.argv[3]) if len(sys.argv)>3 else 0; drop=set(map(int,sys.argv[4].split(','))) if len(sys.argv)>4 else set()
m=J[n]; p=m['parts'][pt]; o=m['at']; P=np.frombuffer(B,'i2',p['nv']*3,o+p['p']).reshape(-1,3)/2000+p['piv']; I=np.frombuffer(B,'u2',p['ni'],o+p['i']).astype(int)
_,g=np.unique(np.round(P/.004).astype(int),axis=0,return_inverse=True); g=g.ravel(); F=np.arange(g.max()+1)
def f(a):
    while F[a]!=a: F[a]=F[F[a]]; a=F[a]
    return a
for a,b,c in g[I].reshape(-1,3): r=f(a); F[f(b)]=r; F[f(c)]=r
C=np.array([f(x) for x in g]); T=C[I[::3]]; keep=np.ones(len(T),bool)
for k,c in enumerate(sorted(set(T),key=lambda c:-(T==c).sum())):
    q=P[C==c]; lo,hi=q.min(0),q.max(0)
    if hi[1]>=my and (T==c).sum()>3: print(k,(T==c).sum(),lo.round(2),hi.round(2),'DROP' if k in drop else '')
    if k in drop: keep&=T!=c
if drop:
    I=I.reshape(-1,3); I[~keep]=0; I=np.concatenate([I[keep],I[~keep]]).ravel().astype('u2'); B[o+p['i']:o+p['i']+len(I)*2]=I.tobytes(); p['ni']=int(keep.sum()*3); open('/home/user/pasada/tools/work/pack.bin','wb').write(B); json.dump(J,open(D+'pack.json','w'),separators=(',',':'))
