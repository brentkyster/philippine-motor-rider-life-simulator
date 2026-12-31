# Blender model kit: bikes, rider, Philippine street vehicles and props -> game/map/../models.json
import bpy, bmesh, math, json, base64, sys
import numpy as np
from mathutils import Vector, Matrix
PAL = {}
def slot(name, hexc, rough=.7, metal=0, emis=0, tint=0):
    PAL[name] = [len(PAL), hexc, rough, metal, emis, tint]
for a in [('paint','#d92b2b',.28,.05,0,1),('paint2','#ffffff',.35),('black','#17181a',.55),('rubber','#121212',.9),('seat','#1c1c1e',.8),('steel','#8b8f94',.4,.7),('dark','#2c2f33',.5,.4),
 ('chrome','#dfe4e8',.14,.95),('glass','#1b2a33',.08,.3),('lightF','#fff6da',.2,0,.7),('lightR','#e01919',.3,0,.55),('signal','#ff9414',.3,0,.3),('skin','#a9714b',.7),('shirt','#0b7a75',.8,0,0,1),
 ('shirt2','#ffd23f',.8),('pants','#28324a',.85),('helmet','#f4f4f4',.22,0,0),('helmet2','#d92b2b',.25),('visor','#101820',.06,.4),('shoe','#ececec',.7),('glove','#1a1a1a',.8),('hair','#17110d',.7),
 ('white','#f1efe9',.6),('yellow','#ffc61a',.55),('red','#cf2030',.5),('blue','#1f5fc4',.5),('green','#1c8c4d',.6),('orange','#f37021',.6),('wood','#8a5d3b',.85),('woodD','#5b3b26',.9),('gi','#9aa3a8',.55,.35),
 ('rust','#a3563a',.8),('leaf','#3f7f35',.9),('leaf2','#5c9b3e',.9),('leaf3','#2f6b34',.9),('trunk','#6d5a47',.95),('conc','#b3aea4',.95),('concD','#8a867d',.95),('cloth','#e7ddc6',.9),('dog','#b9854e',.95),
 ('mag','#c2378a',.6),('snack1','#e9b23a',.6),('snack2','#3aa655',.6),('snack3','#d84a3a',.6),('snack4','#3a76d8',.6),('lampglow','#ffe2a0',.4,0,1),('sigR','#ff2a1a',.4,0,.0),('sigY','#ffc400',.4,0,.0),('sigG','#23e06b',.4,0,.0),('bag','#d7263d',.75,0,0,1),('bag2','#fff3dc',.7),('gold','#d9a441',.24,.9),('reflect','#dfe6ea',.35,.2,.22),('denim','#2f4a75',.9),('terra','#b8623a',.9),('fruit1','#ffb21a',.45),('fruit2','#d92f2f',.35),('fruit3','#6fb52e',.5),('dash','#58e0ff',.3,0,.8)]: slot(*a)

LITE=False
class Model:
    def __init__(s, name): s.name=name; s.parts={}; s.piv={}; s.cur='body'
    def part(s, n, piv=(0,0,0)): s.cur=n; s.piv.setdefault(n, piv); s.parts.setdefault(n, []); return s
    def add(s, bm, sl, mir=False, ang=38):
        me=bpy.data.meshes.new('m'); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        for f in bm.faces: f.smooth=True
        bm.to_mesh(me); bm.free(); me.set_sharp_from_angle(angle=math.radians(ang))
        s.parts.setdefault(s.cur,[]).append((me, PAL[sl][0])); 
        if mir:
            m2=me.copy(); m2.transform(Matrix.Scale(-1,4,(1,0,0))); m2.flip_normals(); s.parts[s.cur].append((m2, PAL[sl][0]))
        return s
    def box(s, c, d, sl, bev=.015, seg=1, rx=0, rz=0, ry=0, mir=False, taper=None):
        bm=bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=d, verts=bm.verts)
        if taper:
            for v in bm.verts:
                if v.co.z>0: v.co.x*=taper[0]; v.co.y=v.co.y*taper[1]+(taper[2] if len(taper)>2 else 0)
        if bev: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=min(bev,min(d)*.45), segments=seg, affect='EDGES', profile=.5)
        bm.transform(Matrix.Translation(c)@Matrix.Rotation(rz,4,'Z')@Matrix.Rotation(rx,4,'X')@Matrix.Rotation(ry,4,'Y')); return s.add(bm,sl,mir)
    def cyl(s, a, b, r, sl, r2=None, seg=10, mir=False, caps=True):
        a,b=Vector(a),Vector(b); d=b-a; bm=bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=caps, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=d.length)
        bm.transform(Matrix.Translation((a+b)/2)@d.to_track_quat('Z','Y').to_matrix().to_4x4()); return s.add(bm,sl,mir)
    def tube(s, pts, r, sl, seg=7, mir=False):
        for a,b in zip(pts,pts[1:]): s.cyl(a,b,r,sl,seg=seg,mir=mir)
        for p in pts[1:-1]: s.ball(p,(r,r,r),sl,u=seg,v=4,mir=mir)
        return s
    def ball(s, c, r, sl, u=14, v=9, mir=False, rx=0):
        bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=u,v_segments=v,radius=1); bmesh.ops.scale(bm,vec=r,verts=bm.verts)
        bm.transform(Matrix.Translation(c)@Matrix.Rotation(rx,4,'X')); return s.add(bm,sl,mir,80)
    def blob(s, c, r, sl, sub=2, seed=0, amp=.18):
        import random; R=random.Random(seed); bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=sub,radius=1)
        for v in bm.verts: k=1+R.uniform(-amp,amp); v.co=Vector((v.co.x*r[0]*k,v.co.y*r[1]*k,v.co.z*r[2]*k))
        bm.transform(Matrix.Translation(c)); return s.add(bm,sl,ang=20)
    def loft(s, secs, sl, seg=16, x=0, mir=False, sq=2.4, round=True, ang=50, axis=None):
        # secs: (y, z, halfwidth, halfheight) rings perpendicular to the path in the YZ plane; optional 5th = x
        P=[Vector((q[4] if len(q)>4 else x,q[0],q[1])) for q in secs]; bm=bmesh.new(); rings=[]
        L=[]
        for i,q in enumerate(secs):
            t=(P[min(i+1,len(P)-1)]-P[max(i-1,0)]); t=t.normalized() if t.length>0 else Vector((0,1,0))
            if axis: t=Vector(axis)
            L.append((P[i],t,q[2],q[3]))
        if round:
            p,t,w,h=L[0]; e=min(w,h)*.45; L.insert(0,(p-t*e,t,w*.62,h*.62)); p,t,w,h=L[-1]; e=min(w,h)*.45; L.append((p+t*e,t,w*.62,h*.62))
        for p,t,w,h in L:
            sx=Vector((1,0,0)); sx=(sx-t*sx.dot(t)); sx=sx.normalized() if sx.length>.05 else Vector((0,1,0)); up=sx.cross(t).normalized(); r=[]
            for k in range(seg):
                a=2*math.pi*k/seg; c,sn=math.cos(a),math.sin(a); e=2/sq
                r.append(bm.verts.new(p+sx*(abs(c)**e*math.copysign(1,c)*w)+up*(abs(sn)**e*math.copysign(1,sn)*h)))
            rings.append(r)
        for a,b in zip(rings,rings[1:]):
            for k in range(seg): bm.faces.new((a[k],a[(k+1)%seg],b[(k+1)%seg],b[k]))
        bm.faces.new(rings[0]); bm.faces.new(rings[-1]); return s.add(bm,sl,mir,ang)
    def prof(s, pts, w, sl, x=0, bev=.02, mir=False, seg=2, wtop=None):
        # polygon in (y,z) extruded across x
        bm=bmesh.new(); vs=[bm.verts.new((x-w/2,y,z)) for y,z in pts]; f=bm.faces.new(vs); r=bmesh.ops.extrude_face_region(bm,geom=[f]); bmesh.ops.translate(bm,vec=(w,0,0),verts=[v for v in r['geom'] if isinstance(v,bmesh.types.BMVert)])
        if wtop:
            z0=min(p[1] for p in pts); z1=max(p[1] for p in pts)
            for v in bm.verts: v.co.x=x+(v.co.x-x)*(1+(wtop-1)*max(0,(v.co.z-z0)/(z1-z0)))
        if bev: bmesh.ops.bevel(bm,geom=bm.edges[:],offset=bev,segments=seg,affect='EDGES',profile=.5,clamp_overlap=True)
        return s.add(bm,sl,mir)
    def torus(s, c, R, r, sl, U=26, V=9, sqz=1):
        bm=bmesh.new(); rg=[]
        for i in range(U):
            a=2*math.pi*i/U; o=[]
            for j in range(V):
                b=2*math.pi*j/V; q=R+r*math.cos(b); o.append(bm.verts.new((c[0]+r*sqz*math.sin(b),c[1]+q*math.cos(a),c[2]+q*math.sin(a))))
            rg.append(o)
        for i in range(U):
            for j in range(V): bm.faces.new((rg[i][j],rg[(i+1)%U][j],rg[(i+1)%U][(j+1)%V],rg[i][(j+1)%V]))
        return s.add(bm,sl,ang=80)
    def wheel(s, c, R, w, U=26, V=8, spokes=5, hub='dark'):
        tr=w*.55
        if LITE:
            s.torus(c,R-tr,tr,'rubber',14,5); s.cyl((c[0]-.03,c[1],c[2]),(c[0]+.03,c[1],c[2]),.05,hub,seg=8)
            for i in range(4): a=math.pi*i/2; s.cyl(c,(c[0],c[1]+(R-tr*2)*math.cos(a),c[2]+(R-tr*2)*math.sin(a)),.016,hub,seg=4)
            return s
        s.torus(c,R-tr,tr,'rubber',U+6,V+2); s.torus(c,R-tr*2,.016,hub,U+6,6); s.torus((c[0]+.012,c[1],c[2]),R-tr*1.75,.006,'gold',U+6,4); s.torus((c[0]-.012,c[1],c[2]),R-tr*1.75,.006,'gold',U+6,4)
        s.cyl((c[0]-.05,c[1],c[2]),(c[0]+.05,c[1],c[2]),.04,hub,seg=14); q=R-tr*2.0
        for i in range(spokes):
            a=2*math.pi*i/spokes; P=lambda r,t:(c[0],c[1]+r*math.cos(t),c[2]+r*math.sin(t)); s.cyl(P(.03,a),P(q*.5,a),.016,hub,r2=.012,seg=6); s.cyl(P(q*.48,a),P(q,a+.24),.011,hub,r2=.009,seg=5); s.cyl(P(q*.48,a),P(q,a-.24),.011,hub,r2=.009,seg=5)
        for i in range(18):
            a=2*math.pi*i/18; k=R*.985; s.box((c[0],c[1]+k*math.cos(a),c[2]+k*math.sin(a)),(w*.7,.008,.012),'black',bev=0,rx=a+.7)
        s.torus((c[0]+.052,c[1],c[2]),R*.5,.017,'chrome',22,4,.18); 
        for i in range(5): a=2*math.pi*i/5+.3; s.cyl((c[0]+.05,c[1],c[2]),(c[0]+.052,c[1]+R*.46*math.cos(a),c[2]+R*.46*math.sin(a)),.008,'dark',seg=5)
        return s
    def merge(s, o, off=(0,0,0), into='body'):
        for p,l in o.parts.items():
            for me,sl in l: m=me.copy(); m.transform(Matrix.Translation(off)); s.parts.setdefault(into,[]).append((m,sl)); s.piv.setdefault(into,(0,0,0))
        return s
def export(m, ratio=1):
    out={}
    for pn,l in m.parts.items():
        P=[];N=[];S=[];I=[];idx={}
        for me,sl in l:
            if ratio<1 and len(me.polygons)>75:
                ob=bpy.data.objects.new('t',me); bpy.context.collection.objects.link(ob); md=ob.modifiers.new('d','DECIMATE'); md.ratio=ratio; ev=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()); me=bpy.data.meshes.new_from_object(ev); bpy.data.objects.remove(ob); me.set_sharp_from_angle(angle=math.radians(50))
            me.calc_loop_triangles(); cn=me.corner_normals; vs=me.vertices
            for t in me.loop_triangles:
                if t.area<1e-8: continue
                for li,vi in zip(t.loops,t.vertices):
                    c=vs[vi].co; n=cn[li].vector; pv=m.piv.get(pn,(0,0,0))
                    k=(round((c.x-pv[0])*1000),round((c.y-pv[1])*1000),round((c.z-pv[2])*1000),round(n.x*40),round(n.y*40),round(n.z*40),sl)
                    j=idx.get(k)
                    if j is None:
                        j=idx[k]=len(S); P+=[-k[0],k[2],k[1]]; N+=[int(-n.x*127),int(n.z*127),int(n.y*127)]; S.append(sl)
                    I.append(j)
        b=lambda a,t: base64.b64encode(np.array(a,dtype=t).tobytes()).decode()
        pv=m.piv.get(pn,(0,0,0)); assert len(S)<65536,(m.name,pn,len(S))
        out[pn]={'piv':[-pv[0],pv[2],pv[1]],'p':b(P,'<i2'),'n':b(N,'i1'),'s':b(S,'u1'),'i':b(I,'<u2'),'t':len(I)//3}
    return out

# ---------------- people ----------------
def limb(m,pts,rs,sl,mir=False,seg=9):
    for (a,b),(r,q) in zip(zip(pts,pts[1:]),zip(rs,rs[1:])): m.cyl(a,b,r,sl,r2=q,seg=seg,mir=mir,caps=False)
    for p,r in zip(pts,rs): m.ball(p,(r,r,r),sl,u=seg,v=6,mir=mir)
def rider(name, foot='floor', passenger=False, dy=0, hands=None, up=0):
    m=Model(name); y0=-.24+dy; z0=.88+up; m.part('body')
    # jacket: hips, waist, ribs, shoulders, sloped trapezius
    m.loft([(y0-.035,z0-.07,.168,.125),(y0-.045,z0+.03,.162,.122),(y0-.03,z0+.13,.150,.110),(y0-.005,z0+.24,.166,.118),(y0+.03,z0+.35,.190,.124),(y0+.06,z0+.435,.196,.108),(y0+.08,z0+.49,.150,.084),(y0+.092,z0+.525,.088,.070)],'shirt',seg=22,sq=2.35,ang=70)
    m.loft([(y0-.04,z0-.075,.174,.131),(y0-.045,z0-.035,.173,.130)],'black',seg=22,sq=2.35,round=False)
    m.loft([(y0+.088,z0+.515,.092,.074),(y0+.105,z0+.565,.078,.066)],'shirt2',seg=16,round=False)
    for (y,z,w,h) in ((y0-.140,z0+.19,.115,.085),(y0-.098,z0+.335,.135,.055)): m.box((0,y,z),(w*2,.022,h*2),'shirt2',bev=.01,seg=2,rx=-.23)   # printed back panel
    m.box((0,y0-.153,z0+.185),(.13,.012,.085),'shirt',bev=.004,rx=-.23); m.box((0,y0-.106,z0+.30),(.24,.012,.016),'reflect',bev=0,rx=-.23); m.box((0,y0-.161,z0+.085),(.27,.02,.02),'reflect',bev=0,rx=-.1)
    m.loft([(y0+.085,z0+.02,.012,.014),(y0+.11,z0+.18,.012,.014),(y0+.135,z0+.36,.012,.014)],'black',seg=6)
    sh=(.205,y0+.068,z0+.435); hd=hands or (.31,.385,1.04+up*.5)
    if passenger: hd=(.17,y0+.36,z0+.33)
    el=((sh[0]+hd[0])/2+.075,(sh[1]+hd[1])/2-.055,(sh[2]+hd[2])/2-.105); mid=lambda a,b,t:tuple(a[i]+(b[i]-a[i])*t for i in range(3))
    m.ball(sh,(.078,.080,.078),'shirt',u=14,v=9,mir=True); limb(m,[sh,mid(sh,el,.55),el],[.074,.066,.056],'shirt',True,12); m.cyl(mid(sh,el,.50),mid(sh,el,.60),.0685,'shirt2',r2=.0665,seg=12,mir=True)
    if passenger: limb(m,[el,hd],[.045,.034],'skin',True,10); m.ball(hd,(.04,.05,.04),'skin',u=10,v=7,mir=True)
    else:
        limb(m,[el,mid(el,hd,.45),mid(el,hd,.86)],[.056,.052,.040],'shirt',True,12); m.cyl(mid(el,hd,.80),mid(el,hd,.97),.043,'glove',r2=.038,seg=12,mir=True); m.ball((hd[0],hd[1]+.0,hd[2]+.006),(.052,.052,.040),'glove',u=12,v=8,mir=True)
        for i in range(4): m.ball((hd[0]-.03+i*.02,hd[1]+.045,hd[2]-.004),(.012,.026,.020),'glove',u=7,v=5,mir=True)
    ft={'floor':(.125,.27,.36),'peg':(.2,-.02,.33),'fwd':(.17,.36,.42)}[foot]
    if passenger: ft=(.22,y0+.16,.36)
    kn=(max(.15,ft[0]+.03),(y0+ft[1])/2+(.18 if foot!='peg' else .3)+(.02 if passenger else 0),z0-.05 if foot!='fwd' else z0-.03)
    if passenger: kn=(.23,y0+.36,z0-.08)
    hp=(.095,y0+.0,z0-.03); m.ball((.075,y0-.04,z0-.045),(.105,.115,.095),'pants',u=14,v=9,mir=True); limb(m,[hp,mid(hp,kn,.5),kn],[.100,.088,.070],'pants',True,13); an=(ft[0],ft[1]-.03,ft[2]+.10); limb(m,[kn,mid(kn,an,.35),an],[.068,.066,.046],'pants',True,12)
    m.box((kn[0],kn[1]+.045,kn[2]+.008),(.085,.05,.10),'black',bev=.018,seg=2,rx=.35,mir=True); m.cyl(mid(kn,an,.88),mid(kn,an,1.04),.052,'pants',r2=.054,seg=12,mir=True)
    m.loft([(ft[1]-.085,ft[2]+.045,.040,.050),(ft[1]-.02,ft[2]+.047,.045,.052),(ft[1]+.06,ft[2]+.03,.047,.038),(ft[1]+.14,ft[2]+.018,.044,.026)],'shoe',x=ft[0],mir=True,seg=14); m.box((ft[0],ft[1]+.025,ft[2]-.012),(.092,.25,.022),'white',bev=.008,mir=True)
    hx,hz=y0+.135,z0+.685
    m.cyl((0,y0+.08,z0+.48),(0,hx-.01,hz-.05),.052,'skin',seg=12); m.ball((0,hx,hz),(.083,.098,.118),'skin',u=18,v=13); m.ball((0,hx+.098,hz-.012),(.016,.02,.024),'skin',u=8,v=6); m.ball((.034,hx+.084,hz+.018),(.013,.008,.009),'black',u=8,v=5,mir=True); m.loft([(hx+.082,hz+.038,.018,.004),(hx+.088,hz+.040,.014,.004)],'hair',x=.034,mir=True,seg=6)
    m.part('hair'); m.ball((0,hx-.020,hz+.024),(.093,.105,.117),'hair',u=16,v=12); m.ball((0,hx+.035,hz+.085),(.075,.06,.04),'hair',u=12,v=8)
    m.part('helmet')
    def shell(sc,keep,sl,off=0,ang=80):
        bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=32,v_segments=22,radius=1)
        for v in bm.verts:
            c=v.co
            if c.z<0 and c.y>0: c.y*=1+.13*min(1,-c.z*1.6)     # chin bar pushes forward
            if c.y<0: c.y*=1.05
        bmesh.ops.scale(bm,vec=sc,verts=bm.verts); bmesh.ops.delete(bm,geom=[f for f in bm.faces if not keep(f.calc_center_median())],context='FACES'); bm.transform(Matrix.Translation((0,hx,hz+.015+off))); m.add(bm,sl,ang=ang)
    vis=lambda p:p.y>.045 and -.045<p.z<.062
    shell((.134,.158,.160),lambda p:not vis(p) and p.z>-.128,'helmet'); shell((.1355,.1595,.1615),lambda p:p.y>.035 and -.052<p.z<.07 and not vis(p),'black'); shell((.132,.160,.158),vis,'visor')
    m.loft([(hx-.165,hz+.060,.060,.014),(hx-.13,hz+.112,.075,.016),(hx-.07,hz+.150,.060,.012)],'helmet2',seg=12,sq=3); m.loft([(hx-.09,hz+.158,.030,.010),(hx,hz+.178,.034,.010),(hx+.10,hz+.146,.026,.010)],'helmet2',seg=10,round=False); m.loft([(hx+.02,hz+.165,.010,.012),(hx+.10,hz+.138,.010,.010)],'black',x=.052,mir=True,seg=8)
    m.loft([(hx+.130,hz-.085,.045,.018),(hx+.158,hz-.080,.034,.014)],'black',seg=10); m.cyl((.128,hx+.035,hz+.012),(.140,hx+.035,hz+.012),.024,'helmet2',seg=14,mir=True)
    return m
def person(name='person',she=False):
    m=Model(name); m.part('body')
    m.loft([(0,.88,.15,.1),(0,1.0,.145,.1),(0,1.22,.17,.11),(.01,1.38,.185,.1),(.01,1.44,.12,.07)],'shirt',seg=12,axis=(0,0,1)); m.cyl((0,0,1.42),(0,.01,1.55),.05,'skin',seg=8)
    m.ball((0,.015,1.63),(.082,.095,.115),'skin',u=12,v=9); m.ball((0,-.008,1.655),(.092,.1,.108),'hair',u=12,v=9); m.ball((.03,.088,1.635),(.011,.008,.009),'black',u=6,v=4,mir=True)
    if she: m.loft([(-.06,1.66,.085,.05),(-.10,1.50,.08,.035),(-.095,1.34,.06,.025)],'hair',seg=10); m.loft([(0,.98,.15,.105),(0,.84,.19,.14),(0,.62,.235,.175)],'pants',seg=14,axis=(0,0,1),round=False); m.box((.2,-.02,1.0),(.07,.22,.2),'mag',bev=.02); m.tube([(.17,.02,1.42),(.2,-.02,1.1)],.008,'mag',seg=4)
    else: m.box((0,.10,1.03),(.05,.012,.03),'chrome',bev=0)
    for n,x in (('legL',.085),('legR',-.085)):
        m.part(n,(0,0,.9)); limb(m,[(x,0,.88),(x,.01,.48),(x,-.01,.1)],[.082 if not she else .05,.06 if not she else .045,.045 if not she else .036],'skin' if she else 'pants',seg=8); m.loft([(-.05,.04,.042,.038),(.12,.03,.042,.025)],'shoe',x=x,seg=8)
    for n,x in (('armL',1),('armR',-1)):
        m.part(n,(0,0,1.36)); limb(m,[(x*.205,0,1.37),(x*.235,-.01,1.1)],[.055,.045],'shirt',seg=8); limb(m,[(x*.235,-.01,1.1),(x*.235,.05,.86)],[.036,.03],'skin',seg=8); m.ball((x*.235,.06,.83),(.036,.04,.05),'skin',u=8,v=6)
    return m
# ---------------- motorcycles ----------------
WB=.64
def common(m,R=.285,w=.09,fw=None,style='sc',hz=1.02,drum=False):
    fw=fw or w
    m.part('rwheel',(0,-WB,R)); m.wheel((0,-WB,R),R,w)
    m.part('fwheel',(0,WB,R)); m.wheel((0,WB,R),R,fw)
    top=(0,.40,.90); m.part('steer',top)
    m.cyl((.075,WB,R),(.075,.50,.66),.022,'gold',mir=True); m.cyl((.075,WB+.005,R-.01),(.075,WB-.045,R+.13),.031,'dark',mir=True); m.box((.066,WB-.11,R+.07),(.045,.05,.09),'red',bev=.008,rx=.4); m.cyl((.075,.50,.66),(.06,.44,.80),.028,'dark',mir=True); m.box((0,.48,.70),(.2,.07,.03),'dark')
    m.cyl((0,.47,.70),(0,.40,.95),.028,'dark')
    m.loft([(WB+.24,R+.16,.055,.014),(WB+.13,R+.265,.062,.016),(WB,R+.31,.066,.018),(WB-.15,R+.265,.062,.016),(WB-.25,R+.15,.055,.014)],'paint',seg=12,sq=3)
    m.tube([(0,.40,hz-.07),(.12,.40,hz-.03),(.2,.385,hz)],.013,'dark',mir=True); m.cyl((.2,.385,hz),(.33,.36,hz-.005),.018,'rubber',mir=True); m.cyl((.33,.36,hz-.005),(.345,.357,hz-.005),.02,'steel',mir=True)
    m.tube([(.19,.42,hz),(.26,.45,hz-.005),(.32,.43,hz-.01)],.006,'steel',seg=5,mir=True)
    m.tube([(.21,.40,hz+.01),(.25,.40,hz+.10),(.29,.39,hz+.17)],.006,'black',seg=5,mir=True); m.loft([(.375,hz+.2,.062,.036),(.395,hz+.2,.058,.033)],'black',x=.3,mir=True,seg=12); m.box((.3,.366,hz+.2),(.1,.004,.05),'chrome',bev=0,mir=True)
    return m
def tail(m,y,z,plate=True):
    if plate: m.box((0,y-.09,z-.21),(.2,.008,.11),'white',bev=.004,rx=-.25); m.box((0,y-.05,z-.16),(.05,.12,.03),'black',rx=.5)
def scooter(name,k):
    m=Model(name); R=k.get('R',.285); common(m,R,k.get('w',.095),k.get('fw'),hz=k.get('hz',1.02)); fat=k.get('fat',1); L=k.get('len',0)
    m.part('steer')
    # handlebar cowl with headlight / dash
    m.loft([(.33,k.get('hz',1.02)-.02,.12,.045),(.40,k.get('hz',1.02)-.0,.16,.06),(.47,k.get('hz',1.02)-.025,.12*fat,.05),(.51,k.get('hz',1.02)-.05,.07,.035)],'paint' if not k.get('apronlight') else 'black',seg=16)
    m.box((0,.345,k.get('hz',1.02)+.03),(.14,.06,.02),'glass',rx=.7)
    if not k.get('apronlight'): m.loft([(.49,k.get('hz',1.02)-.04,.075,.04),(.53,k.get('hz',1.02)-.05,.055,.028)],'lightF',seg=14)
    m.part('body')
    # apron (leg shield)
    f=fat; m.loft([(.30,.30,.13*f,.05),(.37,.42,.17*f,.055),(.43,.58,.2*f,.07),(.44,.74,.19*f,.07),(.41,.88,.14*f,.055),(.385,.95,.09,.04)],'paint',seg=20,sq=2.6)
    m.loft([(.27,.33,.115*f,.02),(.345,.5,.165*f,.025),(.365,.72,.165*f,.025),(.35,.88,.12*f,.02)],'black',seg=16,sq=3)
    if k.get('apronlight'):
        m.loft([(.505,.70,.05,.026),(.52,.735,.075,.03),(.50,.775,.06,.02)],'lightF',x=.085*f,mir=True,seg=12); m.loft([(.50,.60,.05,.05),(.535,.68,.045,.06),(.52,.8,.03,.04)],'black',seg=12)
    else: m.loft([(.5,.60,.02,.02),(.49,.70,.03,.022)],'signal',x=.13*f,mir=True,seg=10); m.prof([(.47,.50),(.53,.62),(.525,.80),(.46,.88)],.05,'paint2',bev=.015)
    if k.get('screen'): m.loft([(.47,.98,.14,.006),(.40,1.12,.15,.006),(.34,1.23,.10,.006)],'glass',seg=14,sq=3)
    # floorboard / tunnel
    if k.get('tunnel'): m.loft([(.32,.44,.13,.10),(.12,.50,.12,.12),(-.06,.58,.13,.11)],'black',seg=16,sq=3); m.box((.18,.10,.33),(.12,.52,.035),'black',mir=True)
    else: m.box((0,.13,.325),(.36,.40,.05),'black',bev=.02,seg=2); m.box((.0,.13,.355),(.28,.36,.012),'dark')
    m.loft([(.30,.27,.15,.035),(.10,.265,.16,.035),(-.10,.27,.15,.045)],'black',seg=14,sq=3.5)
    # rear body
    m.loft([(-.02,.42,.13*f,.12),(-.12,.53,.155*f,.16),(-.32,.62,.165*f,.13),(-.56,.70,.15*f,.095),(-.76-L,.77,.10,.06),(-.86-L,.80,.05,.035)],'paint',seg=22,sq=2.7)
    m.loft([(-.10,.45,.012,.05),(-.36,.56,.013,.045),(-.62,.68,.012,.03)],'paint2',x=.165*f,mir=True,seg=10,sq=3)
    m.loft([(.0,.67,.09,.05),(-.10,.745,.135*f,.05),(-.28,.765,.15*f,.055),(-.42,.78,.145*f,.05),(-.52,.825,.14*f,.055),(-.72,.845,.11,.045),(-.82,.85,.06,.025)],'seat',seg=20,sq=2.8)
    m.tube([(.12,-.60,.83),(.135,-.78,.875),(.06,-.90,.885),(0,-.905,.885)],.015,'dark',mir=True)
    m.loft([(-.84-L,.775,.075,.032),(-.885-L,.785,.05,.022)],'lightR',seg=12); m.ball((.10,-.82-L,.745),(.03,.035,.018),'signal',u=9,v=6,mir=True); tail(m,-.86-L,.78)
    m.loft([(-.80,.55,.055,.012),(-.92,.42,.05,.012)],'black',seg=8,sq=4)
    # engine + CVT + exhaust
    m.loft([(-.12,.32,.09,.08),(-.32,.31,.085,.10),(-.55,.30,.055,.09),(-.70,.29,.04,.07)],'dark',x=-.10,seg=14,sq=3); m.cyl((-.19,-.25,.31),(-.205,-.25,.31),.075,'steel',seg=16); m.cyl((0,-.16,.33),(0,-.02,.36),.08,'steel',seg=12)
    m.tube([(.05,-.10,.27),(.13,-.25,.22),(.155,-.42,.25)],.018,'steel',seg=8); m.loft([(-.42,.26,.05,.055),(-.60,.30,.055,.065),(-.84,.37,.05,.058)],'black',x=.17,seg=14); m.box((.222,-.63,.315),(.008,.26,.06),'steel',rx=-.27); m.cyl((.17,-.86,.375),(.17,-.89,.383),.022,'chrome',seg=10)
    m.cyl((-.125,-.60,.33),(-.12,-.52,.62),.026,'steel',seg=9); m.torus((-.122,-.56,.48),.0,.04,'red',U=3,V=6) if False else m.cyl((-.123,-.585,.40),(-.121,-.535,.57),.038,'red',seg=9)
    m.tube([(.0,-.05,.25),(.12,-.08,.10),(.16,-.10,.05)],.01,'steel',seg=5)
    return m
def underbone(name,k):
    m=Model(name); R=.29; sp=k.get('sport'); common(m,R,k.get('w',.075),k.get('fw',.068),hz=k.get('hz',1.0)); hz=k.get('hz',1.0)
    m.part('steer')
    m.loft([(.33,hz-.03,.10,.04),(.41,hz-.01,.14,.06),(.49,hz-.05,.115,.065),(.545,hz-.08,.08,.05)],'paint',seg=16); m.loft([(.515,hz-.06,.085,.05),(.56,hz-.075,.066,.038)],'lightF',seg=14); m.box((0,.35,hz+.03),(.13,.05,.02),'glass',rx=.7)
    m.ball((.15,.47,hz-.05),(.035,.03,.022),'signal',u=9,v=6,mir=True)
    m.part('body')
    # leg shields
    m.loft([(.34,.40,.02,.06),(.40,.60,.028,.10),(.37,.80,.03,.08)],'paint',x=.15,mir=True,seg=12,sq=3); m.loft([(.40,.86,.09,.05),(.44,.74,.12,.055),(.43,.62,.09,.05)],'paint',seg=16)
    m.loft([(.40,.55,.014,.03),(.36,.80,.012,.03)],'paint2',x=.178,mir=True,seg=8,sq=3)
    m.loft([(.40,.80,.05,.05),(.24,.64,.06,.065),(.04,.60,.065,.075),(-.14,.64,.08,.08)],'black' if not sp else 'paint',seg=14,sq=2.8)
    if sp: m.loft([(.36,.84,.07,.05),(.18,.80,.105,.085),(.0,.76,.11,.08),(-.12,.74,.09,.06)],'paint',seg=18); m.loft([(.33,.42,.09,.05),(.18,.33,.10,.06),(.0,.30,.08,.05)],'paint',seg=14)
    up=.05 if sp else 0
    m.loft([(-.10,.60,.09,.08),(-.28,.66,.125,.09),(-.52,.71+up*.6,.115,.075),(-.74,.77+up,.08,.05),(-.90,.82+up*1.6,.035,.03)],'paint',seg=18,sq=2.6)
    m.loft([(-.16,.61,.012,.035),(-.45,.68+up*.6,.012,.03),(-.68,.76+up,.01,.02)],'paint2',x=.122,mir=True,seg=8,sq=3)
    m.loft([(.0,.735,.07,.03),(-.14,.755,.12,.045),(-.34,.765,.13,.045),(-.52,.80+up*.7,.125,.045),(-.74,.83+up,.09,.035)],'seat',seg=18,sq=2.8)
    m.tube([(.11,-.55,.80+up),(.125,-.78,.86+up),(.0,-.88,.87+up)],.013,'steel',mir=True)
    m.loft([(-.89,.80+up*1.5,.05,.028),(-.93,.81+up*1.5,.035,.018)],'lightR',seg=10); m.ball((.09,-.85,.76+up),(.03,.03,.018),'signal',u=9,v=6,mir=True); tail(m,-.90,.79+up)
    m.loft([(-.90,.60,.055,.012),(-.72,.60,.058,.012),(-.52,.55,.058,.012)],'black',seg=8,sq=4)
    # engine
    m.loft([(.16,.42,.055,.06),(.05,.40,.07,.08)],'steel',seg=12,sq=5); 
    for i in range(5): m.box((0,.10+i*.028,.415),(.15,.008,.15),'steel',bev=.002)
    m.loft([(.06,.36,.10,.10),(-.10,.33,.115,.11),(-.22,.34,.10,.09)],'dark',seg=16,sq=3); m.cyl((.115,-.08,.33),(.13,-.08,.33),.085,'steel',seg=18); m.cyl((-.115,-.08,.33),(-.13,-.08,.33),.075,'steel',seg=18)
    m.box((.09,-.42,.31),(.03,.50,.045),'steel',mir=True); m.box((-.115,-.38,.32),(.02,.52,.08),'black')
    m.tube([(.0,.20,.36),(.04,.24,.24),(.12,.05,.19),(.14,-.25,.22)],.018,'steel',seg=8); m.loft([(-.25,.225,.035,.04),(-.45,.28,.045,.05),(-.86,.40,.05,.055)],'black' if not sp else 'steel',x=.165,seg=14); m.cyl((.165,-.86,.40),(.165,-.90,.412),.025,'chrome',seg=10)
    m.cyl((.10,-.58,.33),(.095,-.46,.62),.028,'red' if sp else 'steel',seg=9,mir=True); m.cyl((-.24,-.02,.31),(.24,-.02,.31),.014,'rubber',seg=8); m.cyl((-.23,-.34,.36),(.23,-.34,.36),.014,'rubber',seg=8)
    m.tube([(-.06,-.02,.27),(-.16,-.08,.08)],.01,'steel',seg=5)
    return m
def topboxes():
    a=Model('foodbox'); a.part('body'); a.box((0,-.72,1.12),(.46,.42,.44),'bag',bev=.035,seg=2); a.box((0,-.72,1.345),(.47,.43,.03),'bag2',bev=.012); a.box((0,-.72,.905),(.47,.43,.03),'black',bev=.01)
    a.box((0,-.935,1.12),(.30,.01,.24),'bag2',bev=.004); a.box((.232,-.72,1.12),(.01,.28,.22),'bag2',bev=.004,mir=True); a.box((0,-.72,.875),(.26,.32,.02),'dark')
    b=Model('topbox'); b.part('body'); b.loft([(-.52,1.0,.19,.12),(-.70,1.0,.225,.15),(-.90,1.0,.20,.135)],'black',seg=20,sq=4); b.loft([(-.53,1.04,.17,.10),(-.70,1.05,.205,.12),(-.88,1.045,.18,.11)],'dark',seg=20,sq=4); b.box((0,-.965,.99),(.30,.02,.035),'lightR',bev=.008); b.box((0,-.70,.875),(.26,.32,.02),'dark')
    return [a,b]
# ---------------- four wheels (origin = centre on ground, forward +Y) ----------------
def wheels4(m,x,yf,yr,R=.32,w=.22):
    for y in (yf,yr): m.cyl((x-w/2,y,R),(x+w/2,y,R),R,'rubber',seg=16,mir=True); m.cyl((x+w/2,y,R),(x+w/2+.01,y,R),R*.6,'steel',seg=12,mir=True)
def lights(m,x,z,yf,yr,s=(.3,.03,.14)): m.box((x,yf,z),s,'lightF',bev=.01,mir=True); m.box((x,yr,z),s,'lightR',bev=.01,mir=True); m.box((0,yf+.0,z-.28),(.45,.02,.11),'white',bev=0); m.box((0,yr-.0,z-.2),(.45,.02,.11),'white',bev=0)
def car(name,kind):
    m=Model(name); m.part('body')
    if kind=='sedan': L,H=4.3,1.45; low=[(2.12,.28),(2.15,.58),(1.95,.74),(1.05,.88),(-1.45,.92),(-2.05,.86),(-2.14,.55),(-2.1,.28)]; cab=[(1.15,.85),(.40,1.42),(-.85,1.46),(-1.65,.9)]
    elif kind=='suv': L,H=4.6,1.8; low=[(2.25,.32),(2.28,.75),(2.1,.95),(1.15,1.05),(-2.2,1.08),(-2.28,.7),(-2.25,.32)]; cab=[(1.2,1.0),(.55,1.72),(-1.95,1.78),(-2.2,1.05)]
    else: L,H=4.7,2.0; low=[(2.3,.35),(2.32,.8),(2.15,1.05),(1.5,1.15),(-2.3,1.12),(-2.34,.7),(-2.3,.35)]; cab=[(1.75,1.1),(.95,1.9),(-2.15,1.98),(-2.3,1.1)]
    m.prof(low,1.76,'paint',bev=.07,seg=2); m.prof([(y,z) for y,z in cab],1.58,'glass',bev=.05,wtop=.84)
    ys=[p[0] for p in cab]; m.prof([(cab[1][0]-.03,cab[1][1]-.045),(cab[1][0]-.1,cab[1][1]+.02),(cab[2][0]+.1,cab[2][1]+.02),(cab[2][0]+.03,cab[2][1]-.045)],1.36,'paint',bev=.02)
    for t in ((.1,)if kind=='sedan' else (.1,-1.05)): m.box((.70,t-.35,(cab[0][1]+cab[1][1])/2),(.13,.07,cab[1][1]-cab[0][1]),'paint',bev=.01,ry=-.2,mir=True)
    m.box((0,L/2-.02,.45),(1.5,.06,.16),'black',bev=.02); lights(m,.62,low[1][1]+.03,L/2-.05,-L/2+.03); wheels4(m,.78,1.35,-1.35,.33); m.ball((.95,.75,low[3][1]+.1),(.1,.06,.07),'paint',u=8,v=6,mir=True)
    if name=='taxi': m.box((0,-.1,1.55),(.5,.2,.15),'lampglow',bev=.03); m.box((.885,-.1,.62),(.01,1.5,.18),'yellow',bev=0,mir=True)
    if name=='uv': m.box((0,1.55,1.32),(.7,.02,.12),'yellow',bev=0,rx=-.8)
    return m
def jeepney():
    m=Model('jeepney'); m.part('body')
    m.box((0,1.0,.72),(1.5,4.9,.18),'black'); m.prof([(3.15,.62),(3.18,1.28),(3.0,1.42),(1.75,1.52),(1.75,.62)],1.35,'chrome',bev=.05); m.prof([(3.12,1.3),(3.0,1.47),(1.75,1.58),(1.75,1.3)],1.1,'paint',bev=.03)
    m.box((0,3.2,1.0),(1.0,.05,.5),'chrome',bev=.01)
    for i in range(7): m.box((-.42+i*.14,3.23,1.0),(.05,.03,.46),'dark',bev=0)
    m.cyl((.56,3.12,1.12),(.56,3.25,1.12),.13,'chrome',seg=14,mir=True); m.cyl((.56,3.25,1.12),(.56,3.27,1.12),.105,'lightF',seg=14,mir=True)
    m.box((0,3.32,.62),(1.8,.12,.18),'chrome',bev=.04); m.prof([(3.1,.72),(2.95,1.05),(2.2,1.08),(1.85,.75),(1.85,.65),(3.1,.65)],.3,'paint',x=.82,bev=.04,mir=True)
    # cab + long passenger body
    m.box((.93,-.75,1.12),(.05,5.0,.62),'paint',bev=.01,mir=True); m.box((.965,-.75,1.28),(.02,4.9,.09),'yellow',bev=0,mir=True); m.box((.965,-.75,1.02),(.02,4.9,.12),'red',bev=0,mir=True); m.box((.965,-.75,.88),(.02,4.9,.05),'chrome',bev=0,mir=True)
    m.box((.968,.2,1.15),(.02,.8,.22),'blue',bev=0,mir=True); m.box((.968,-1.6,1.15),(.02,.9,.22),'mag',bev=0,mir=True)
    m.box((0,-.75,.80),(1.86,5.0,.06),'dark'); m.box((.68,-1.1,1.12),(.42,3.9,.1),'red',mir=True); m.box((.86,-1.1,1.4),(.07,3.9,.42),'red',mir=True)
    for y in (1.7,.85,-.0,-.85,-1.7,-2.5,-3.2): m.box((.93,y,1.78),(.05,.06,.75),'chrome',bev=0,mir=True)
    m.prof([(1.75,2.12),(1.85,2.2),(1.75,2.34),(-3.2,2.34),(-3.32,2.2),(-3.25,2.12)],1.98,'paint',bev=.05); m.box((0,1.82,2.27),(1.5,.06,.26),'yellow',bev=.02); m.box((.0,1.86,2.27),(1.3,.02,.16),'white',bev=0); m.box((1.0,-.75,2.2),(.02,4.8,.1),'yellow',bev=0,mir=True)
    m.box((0,1.74,1.8),(1.7,.03,.56),'glass',bev=0); m.box((0,1.77,1.55),(.8,.02,.1),'white',bev=0)
    for x in (-.8,-.27,.27,.8): m.box((x,-.9,2.43),(.03,4.2,.03),'chrome',bev=0)
    for y in (1.0,-.2,-1.5,-2.8): m.box((0,y,2.45),(1.66,.03,.03),'chrome',bev=0)
    m.box((0,-3.3,.62),(1.1,.4,.08),'chrome'); m.box((.75,-3.28,1.0),(.2,.04,.12),'lightR',bev=0,mir=True)
    m.loft([(2.6,1.58,.03,.05),(2.65,1.72,.03,.07),(2.75,1.8,.02,.04)],'chrome',seg=8); m.tube([(.6,3.0,1.45),(.7,3.0,1.9)],.012,'chrome',seg=5,mir=True)
    wheels4(m,.78,2.45,-2.0,.38,.24); return m
def bus():
    m=Model('bus'); m.part('body'); m.box((0,0,1.75),(2.5,11,2.6),'paint',bev=.12,seg=2); m.box((1.255,-.3,2.15),(.02,9.6,.95),'glass',bev=0,mir=True); m.box((0,5.49,2.0),(2.2,.05,1.35),'glass',bev=.02); m.box((0,5.52,2.85),(1.6,.03,.25),'lampglow',bev=0); m.box((0,-5.49,2.3),(2.0,.05,.8),'glass',bev=.02)
    m.box((1.26,0,1.2),(.02,10.6,.22),'white',bev=0,mir=True); m.box((1.262,0,.98),(.02,10.6,.12),'yellow',bev=0,mir=True); m.box((0,-1,3.15),(1.7,3,.25),'white',bev=.05); lights(m,.9,.85,5.5,-5.5,(.35,.04,.2)); wheels4(m,1.12,3.6,-3.2,.48,.28); return m
def truck():
    m=Model('truck'); m.part('body'); m.prof([(2.9,.5),(2.95,1.2),(2.6,2.05),(1.5,2.1),(1.5,.5)],1.95,'white',bev=.07); m.prof([(2.93,1.28),(2.66,1.9),(2.6,1.9),(2.85,1.28)],1.7,'glass',bev=0); m.box((.98,2.15,1.6),(.02,.75,.5),'glass',bev=0,mir=True); m.box((0,-.85,1.75),(2.1,4.4,2.2),'paint',bev=.03); m.box((1.056,-.85,1.8),(.01,3.6,1.2),'white',bev=0,mir=True); m.box((0,-.6,.55),(.9,5,.2),'black'); lights(m,.75,.8,2.93,-3.05); wheels4(m,.85,2.1,-1.9,.42,.26); return m
def tricycle():
    m=Model('tricycle'); b=underbone('t',{}); r=rider('r','peg'); m.part('body').merge(b).merge(r)
    x=.95; m.prof([(1.0,.35),(1.05,.7),(.65,1.0),(.45,1.0),(.45,.35)],.95,'paint',x=x,bev=.05); m.box((x,-.35,.42),(.95,1.7,.1),'paint'); m.box((x,-1.15,.95),(.95,.06,1.0),'paint'); m.box((x+.46,-.35,.72),(.04,1.6,.55),'paint'); m.box((x+.485,-.35,.8),(.01,1.5,.12),'yellow',bev=0); m.box((x,-.85,.72),(.85,.5,.14),'red',bev=.04); m.box((x,-1.05,1.0),(.85,.12,.5),'red',bev=.04)
    m.prof([(1.0,1.62),(.9,1.74),(-1.1,1.74),(-1.22,1.62)],1.1,'paint',x=x,bev=.03); 
    for y in (.75,-1.15): m.box((x+.46,y,1.3),(.04,.04,.7),'chrome',bev=0); m.box((x-.46,y,1.2),(.04,.04,.9),'chrome',bev=0)
    m.box((x,.68,1.3),(.88,.02,.55),'glass',bev=0,rx=.15); m.box((x,.95,1.68),(.7,.03,.12),'yellow',bev=0); m.wheel((x+.3,-.35,.28),.28,.08,16,6,0); m.box((.3,.1,.4),(.5,.05,.05),'steel',bev=0); m.box((.3,-.5,.4),(.5,.05,.05),'steel',bev=0); m.cyl((x-.2,1.05,.75),(x-.2,1.1,.75),.08,'lightF',seg=10); return m
def moto():
    m=Model('moto'); m.part('body').merge(scooter('s',{})).merge(rider('r')); return m
# ---------------- props ----------------
def props():
    o=[]
    m=Model('pole'); m.part('body'); m.cyl((0,0,0),(0,0,9),.16,'conc',r2=.1,seg=8); m.box((0,0,8.3),(1.9,.1,.1),'conc',bev=0); m.box((0,0,7.5),(1.3,.1,.1),'conc',bev=0); m.cyl((.38,0,6.3),(.38,0,7.2),.24,'gi',seg=10)
    for x in (-.85,-.45,.45,.85): m.cyl((x,0,8.35),(x,0,8.52),.045,'woodD',seg=6)
    m.box((.0,.18,2.2),(.34,.12,.42),'gi'); m.torus((0,.0,5.6),.2,.035,'rubber',10,4); m.torus((0,.05,5.35),.24,.03,'rubber',10,4); o.append(m)
    m=Model('lamp'); m.part('body'); m.cyl((0,0,0),(0,0,7),.08,'gi',r2=.05,seg=7); m.tube([(0,0,7),(0,.5,7.5),(0,1.5,7.6)],.035,'gi',seg=5); m.box((0,1.7,7.58),(.18,.5,.08),'gi'); m.box((0,1.7,7.53),(.14,.42,.03),'lampglow',bev=0); o.append(m)
    m=Model('tree'); m.part('body'); m.cyl((0,0,0),(.1,0,2.4),.22,'trunk',r2=.15,seg=7); m.cyl((.1,0,2.3),(1.1,.4,3.9),.12,'trunk',r2=.05,seg=6); m.cyl((.1,0,2.3),(-.9,-.5,3.9),.12,'trunk',r2=.05,seg=6)
    for i,(c,r) in enumerate([((0,0,4.6),(2.0,2.0,1.3)),((1.5,.6,4.2),(1.5,1.4,.95)),((-1.3,-.7,4.3),(1.5,1.5,1.0)),((-.3,1.4,4.1),(1.3,1.2,.85)),((.4,-1.3,4.3),(1.2,1.3,.9))]): m.blob(c,r,['leaf','leaf2','leaf3','leaf2','leaf'][i],2 if i==0 else 1,i,.12)
    o.append(m)
    m=Model('acacia'); m.part('body'); m.cyl((0,0,0),(0,0,3),.32,'trunk',r2=.22,seg=8)
    for i in range(6):
        a=i*math.pi/3; e=(math.cos(a)*2.9,math.sin(a)*2.9,5.6+.3*(i%2)); m.cyl((0,0,2.8),e,.15,'trunk',r2=.05,seg=5); m.blob((e[0],e[1],e[2]+.4),(2.0,2.0,.8),['leaf','leaf2','leaf3'][i%3],1,i+9,.12)
    m.blob((0,0,6.8),(2.6,2.6,.95),'leaf2',2,3,.1); o.append(m)
    m=Model('palm'); m.part('body'); pts=[(0,0,0),(.15,0,2),(.45,0,4.2),(.95,0,6.4)]
    for i,(a,b) in enumerate(zip(pts,pts[1:])): m.cyl(a,b,.17-.03*i,'trunk',r2=.14-.03*i,seg=7)
    for i in range(10):
        a=i*2*math.pi/10+.2*(i%2); bm=bmesh.new(); prev=None
        for k in range(6):
            t=k/5; r=2.7*t; z=6.45+.9*math.sin(t*2.2)-1.9*t*t+(.25 if i%2 else 0); w=.34*math.sin(math.pi*min(1,t*.85+.12)); c=Vector((.95+math.cos(a)*r,math.sin(a)*r,z)); s=Vector((-math.sin(a),math.cos(a),0))*w
            q=(bm.verts.new(c+s-Vector((0,0,w*.5))),bm.verts.new(c),bm.verts.new(c-s-Vector((0,0,w*.5))))
            if prev:
                bm.faces.new((prev[0],q[0],q[1],prev[1])); bm.faces.new((prev[1],q[1],q[2],prev[2]))
            prev=q
        bm2=bm.copy(); m.add(bm,['leaf','leaf2'][i%2],ang=80); bmesh.ops.reverse_faces(bm2,faces=bm2.faces); me=bpy.data.meshes.new('b'); bm2.to_mesh(me); m.parts['body'].append((me,PAL['leaf3'][0]))
    for i in range(4): m.ball((.95+.2*math.cos(i*1.57),.2*math.sin(i*1.57),6.25),(.13,.13,.16),'leaf2',u=7,v=5)
    o.append(m)
    m=Model('pine'); m.part('body'); m.cyl((0,0,0),(0,0,9),.2,'trunk',r2=.05,seg=6)
    for i in range(6): m.cyl((0,0,2.6+i*1.15),(0,0,4.6+i*1.15),1.9-i*.27,['leaf3','leaf'][i%2],r2=.12,seg=9)
    o.append(m)
    m=Model('bush'); m.part('body'); m.blob((0,0,.45),(.8,.7,.55),'leaf2',1,1); m.blob((.6,.2,.35),(.5,.5,.4),'leaf',1,2)
    for i in range(7): a=i*.9; m.ball((.55*math.cos(a),.5*math.sin(a),.75+.1*(i%2)),(.08,.08,.07),'mag',u=5,v=4)
    o.append(m)
    m=Model('signalpost'); m.part('body'); m.cyl((0,0,0),(0,0,5.4),.09,'gi',r2=.07,seg=8); m.cyl((0,0,5.2),(2.6,0,5.6),.05,'gi',seg=6); m.box((2.5,.0,5.25),(.34,.26,1.0),'black',bev=.03); m.box((0,.0,3.2),(.34,.26,1.0),'black',bev=.03)
    o.append(m)
    m=Model('sarisari'); m.part('body'); m.box((0,-1.2,1.3),(3.4,2.4,2.6),'cloth',bev=.02); m.box((0,.02,.45),(3.42,.08,.9),'green',bev=.01); m.box((0,-.02,1.55),(3.0,.12,1.15),'black',bev=0); m.box((0,.12,.95),(3.1,.34,.06),'wood')
    m.box((0,.55,2.42),(3.7,1.3,.05),'gi',rx=.22,bev=0); m.box((0,.07,2.62),(3.2,.08,.5),'red',bev=.02); m.box((0,.12,2.62),(2.7,.03,.3),'white',bev=0)
    for i in range(16):
        x=-1.35+i*.18; m.box((x,.08,1.98-.05*(i%2)),(.13,.02,.24),['snack1','snack2','snack3','snack4','mag'][i%5],bev=0); m.box((x,.02,1.60),(.13,.03,.2),['snack3','snack1','mag','snack2','snack4'][i%5],bev=0)
    for i in range(9): m.cyl((-1.3+i*.3,.12,.98),(-1.3+i*.3,.12,1.16),.055,['snack1','snack4','snack3'][i%3],seg=8)
    for i in range(13): m.box((-1.5+i*.25,.10,1.55),(.012,.012,1.15),'dark',bev=0)
    m.box((1.0,.75,.42),(1.2,.3,.06),'wood'); m.box((1.0,.75,.2),(1.0,.2,.4),'woodD',bev=0); o.append(m)
    m=Model('carinderia'); m.part('body'); m.box((0,-1.6,1.35),(4.6,.1,2.7),'cloth',bev=0); m.box((2.25,-.4,1.35),(.1,2.4,2.7),'cloth',bev=0,mir=True); m.box((0,.1,2.75),(5.0,3.8,.05),'red',rx=.12,bev=0); m.box((0,1.94,2.42),(5.0,.03,.35),'yellow',bev=0)
    m.box((0,.1,.45),(3.6,.6,.9),'orange',bev=.02); m.box((0,.1,.93),(3.7,.7,.05),'chrome',bev=.01); m.box((0,.35,1.2),(3.4,.02,.45),'glass',bev=0)
    for i in range(6): m.cyl((-1.45+i*.58,.05,.95),(-1.45+i*.58,.05,1.09),.2,'steel',seg=12); m.cyl((-1.45+i*.58,.05,1.07),(-1.45+i*.58,.05,1.10),.17,['rust','snack1','leaf','red','woodD','orange'][i],seg=12)
    for x in (-1.3,1.3):
        m.box((x,1.5,.72),(1.3,.65,.05),'white'); m.box((x,1.5,.36),(.1,.4,.7),'steel',bev=0)
        for dx in (-.4,.4): m.cyl((x+dx,2.1,0),(x+dx,2.1,.45),.16,'red',r2=.13,seg=8)
    o.append(m)
    m=Model('vulcan'); m.part('body'); m.box((0,-1.0,1.2),(3.0,.1,2.4),'gi',bev=0); m.box((1.45,-.3,1.2),(.1,1.5,2.4),'gi',bev=0,mir=True); m.box((0,.1,2.5),(3.4,2.6,.05),'rust',rx=.1,bev=0); m.box((0,1.0,2.7),(2.6,.06,.45),'yellow',bev=.01); m.box((0,1.04,2.7),(2.2,.02,.2),'red',bev=0)
    for i in range(4): m.torus((-1.0,.6,.1+i*.17),.24,.085,'rubber',14,6)
    for i in range(3): m.torus((-.3+i*.6,-.85,1.6),.24,.07,'rubber',14,6)
    m.cyl((.5,.2,.45),(1.2,.2,.45),.22,'red',seg=12); m.box((.85,.2,.74),(.3,.2,.2),'dark'); m.box((.85,.2,.12),(.6,.3,.2),'dark',bev=0); o.append(m)
    m=Model('gas'); m.part('body'); m.box((0,0,4.7),(9,6.5,.55),'white',bev=.04); m.box((0,0,4.62),(9.06,6.56,.22),'paint',bev=.02); m.box((2.9,0,2.2),(.4,.4,4.4),'white',mir=True); 
    for x in (-2.9,2.9): m.box((x,0,.08),(1.3,3.6,.16),'concD'); m.box((x,1.0,.95),(.6,.45,1.6),'paint',bev=.04); m.box((x,1.23,1.35),(.42,.02,.4),'glass',bev=0); m.box((x,-1.0,.95),(.6,.45,1.6),'paint',bev=.04); m.box((x,-1.23,1.35),(.42,.02,.4),'glass',bev=0)
    m.box((0,0,4.41),(6,.5,.03),'lampglow',bev=0); m.box((5.6,2.5,2.6),(.3,1.3,5.2),'paint',bev=.04); m.box((5.6,2.5,4.0),(.34,1.1,1.4),'white',bev=0); o.append(m)
    m=Model('hoop'); m.part('body'); m.cyl((0,0,0),(0,0,3.2),.07,'dark',seg=7); m.box((0,.35,3.3),(1.5,.05,1.0),'white'); m.box((0,.385,3.15),(.5,.01,.38),'red',bev=0); m.cyl((0,0,3.1),(0,.35,3.2),.04,'dark',seg=5); m.torus((0,.65,2.95),.0,.01,'orange',3,3)
    bm=bmesh.new(); [bm.verts.new((.23*math.cos(i*math.pi/6),.65+.23*math.sin(i*math.pi/6),2.95)) for i in range(12)]; bm.free()
    for i in range(12): a,b=i*math.pi/6,(i+1)*math.pi/6; m.cyl((.23*math.cos(a),.65+.23*math.sin(a),2.95),(.23*math.cos(b),.65+.23*math.sin(b),2.95),.013,'orange',seg=4)
    o.append(m)
    m=Model('shed'); m.part('body'); m.box((0,-.7,1.2),(4,.08,2.2),'blue',bev=0); m.box((0,.1,2.5),(4.4,2.2,.08),'gi',rx=.08); m.box((1.95,.7,1.2),(.09,.09,2.5),'gi',bev=0,mir=True); m.box((0,-.35,.5),(3.4,.4,.08),'wood'); m.box((0,-.64,1.9),(3.2,.03,.4),'white',bev=0); o.append(m)
    m=Model('cone'); m.part('body'); m.box((0,0,.03),(.4,.4,.05),'orange'); m.cyl((0,0,.05),(0,0,.7),.15,'orange',r2=.03,seg=10); m.cyl((0,0,.32),(0,0,.45),.105,'white',r2=.08,seg=10); o.append(m)
    m=Model('barrier'); m.part('body'); m.prof([(-.3,0),(-.3,.12),(-.1,.4),(-.08,.95),(.08,.95),(.1,.4),(.3,.12),(.3,0)],2.0,'orange',bev=.02); m.box((0,0,.7),(1.6,.18,.14),'white',bev=0); o.append(m)
    m=Model('dog'); m.part('body'); m.loft([(-.3,.42,.08,.09),(0,.42,.09,.1),(.25,.45,.1,.12)],'dog',seg=10); m.loft([(.28,.55,.05,.06),(.38,.63,.07,.07),(.52,.6,.035,.035)],'dog',seg=10); m.cyl((-.32,-.0,.46),(-.32,-.0,.46001),.01,'dog',seg=3); m.tube([(0,-.3,.46),(0,-.45,.62),(0,-.42,.75)],.025,'dog',seg=5)
    for y in (.22,-.25): m.cyl((.06,y,.4),(.06,y,0),.032,'dog',r2=.022,seg=6,mir=True)
    m.prof([(.36,.68),(.33,.79),(.39,.72)],.02,'woodD',x=.05,bev=0,mir=True); o.append(m)
    m=Model('cart'); m.part('body'); m.box((0,0,.75),(1.5,.75,.5),'red',bev=.02); m.box((0,0,1.02),(1.6,.85,.05),'steel'); m.box((0,0,.72),(1.52,.77,.12),'yellow',bev=0); m.cyl((.3,0,1.04),(.3,0,1.14),.24,'dark',seg=12); m.cyl((.3,0,1.12),(.3,0,1.15),.2,'snack1',seg=12)
    for i in range(4): m.cyl((-.55+i*.17,.1,1.04),(-.55+i*.17,.1,1.26),.05,['snack3','snack1','woodD','white'][i],seg=8)
    m.cyl((.7,-.3,1),(.7,-.3,2.2),.02,'gi',seg=5); m.cyl((.0,0,2.15),(0,0,2.55),1.15,'snack4',r2=.03,seg=8); m.cyl((0,0,1),(0,0,2.4),.02,'gi',seg=5); m.torus((.5,0,.28),.25,.03,'rubber',14,5); m.torus((-.5,0,.28),.25,.03,'rubber',14,5); o.append(m)
    m=Model('parol'); m.part('body')
    for i in range(5):
        a=math.pi/2+i*2*math.pi/5; c=math.pi/5; p=lambda r,t:(r*math.cos(t),0,r*math.sin(t))
        bm=bmesh.new(); v=[bm.verts.new(q) for q in (p(.55,a),p(.22,a-c),(0,.12,0),p(.22,a+c),(0,-.12,0))]; [bm.faces.new((v[i0],v[j0],v[k0])) for i0,j0,k0 in ((0,1,2),(0,2,3),(0,4,1),(0,3,4))]; m.add(bm,['lampglow','sigR'][0] if i%2 else 'snack3',ang=10)
    m.torus((0,0,0),.6,.02,'lampglow',20,4); o.append(m)
    m=Model('checkpoint'); m.part('body'); m.box((0,0,1.0),(1.6,.06,.9),'white'); m.box((0,.035,1.25),(1.5,.01,.3),'red',bev=0); m.box((0,.035,.85),(1.3,.01,.2),'blue',bev=0); m.box((.6,0,.3),(.05,.4,.6),'steel',bev=0,mir=True); o.append(m)
    return o
def parked():
    m=Model('parked'); m.part('body')
    for y in(.62,-.62): m.torus((0,y,.29),.24,.05,'rubber',12,4); m.cyl((-.03,y,.29),(.03,y,.29),.13,'steel',seg=7)
    m.cyl((.07,.62,.29),(.05,.42,.85),.022,'steel',seg=4,mir=True); m.loft([(.86,.45,.05,.01),(.62,.62,.06,.015),(.42,.5,.05,.01)],'paint',seg=6,round=False)
    m.loft([(.34,.34,.14,.05),(.44,.62,.18,.06),(.38,.94,.10,.05)],'paint',seg=8); m.loft([(.50,.96,.10,.05),(.36,1.0,.13,.06)],'black',seg=7); m.ball((0,.52,.93),(.08,.05,.06),'lightF',u=7,v=4)
    m.loft([(.36,.33,.13,.04),(-.1,.33,.13,.05)],'black',seg=6); m.loft([(-.02,.48,.12,.13),(-.35,.62,.15,.11),(-.85,.76,.05,.04)],'paint',seg=8); m.loft([(.02,.72,.10,.04),(-.3,.77,.14,.045),(-.72,.84,.09,.035)],'seat',seg=8); m.loft([(-.1,.31,.1,.1),(-.6,.3,.07,.08)],'dark',seg=6); m.loft([(-.4,.27,.04,.05),(-.85,.36,.045,.05)],'steel',x=.16,seg=6)
    m.cyl((0,.38,1.02),(.33,.34,1.02),.016,'rubber',seg=4,mir=True); m.cyl((.22,.38,1.02),(.29,.37,1.18),.007,'black',seg=3,mir=True); m.ball((.3,.37,1.2),(.055,.015,.035),'black',u=6,v=4,mir=True); m.ball((0,-.86,.75),(.06,.03,.03),'lightR',u=6,v=4); m.box((0,-.88,.58),(.18,.01,.1),'white',bev=0)
    return m
def clutter():
    o=[]
    m=Model('plants'); m.part('body')
    for i,(x,y,r) in enumerate([(-.7,0,.16),(-.28,.08,.13),(.12,-.02,.18),(.58,.05,.14)]):
        m.cyl((x,y,0),(x,y,r*1.7),r*.75,['terra','snack4','white','red'][i],r2=r,seg=10)
        for k in range(9):
            a=k*2.4+i; h=.35+.12*(k%3)+r; bm=bmesh.new(); c=Vector((x,y,r*1.6)); t=Vector((x+math.cos(a)*(.12+.05*(k%3)+r*.5),y+math.sin(a)*(.12+.05*(k%3)+r*.5),h+r)); s2=Vector((-math.sin(a),math.cos(a),0))*.05; md=(c+t)/2+Vector((0,0,.05)); v=[bm.verts.new(q) for q in (c,md+s2,t,md-s2)]; bm.faces.new(v); me2=bm.copy(); m.add(bm,['leaf','leaf2','leaf3'][k%3]); bmesh.ops.reverse_faces(me2,faces=me2.faces); me=bpy.data.meshes.new('b'); me2.to_mesh(me); m.parts['body'].append((me,PAL['leaf2'][0]))
        if i%2==0:
            for k in range(5): a=k*1.3; m.ball((x+.14*math.cos(a),y+.14*math.sin(a),.62+.06*(k%2)),(.045,.045,.04),['mag','fruit1'][i//2],u=6,v=4)
    o.append(m)
    m=Model('stools'); m.part('body'); m.box((0,0,.72),(.75,.75,.035),'white',bev=.012); [m.cyl((x*.31,y*.31,0),(x*.27,y*.27,.71),.022,'white',seg=6) for x in(-1,1) for y in(-1,1)]
    for i,(x,y) in enumerate(((.62,.1),(-.62,-.1),(.05,.65))): m.cyl((x,y,0),(x,y,.44),.17,['red','blue','red'][i],r2=.13,seg=10); m.cyl((x,y,.44),(x,y,.46),.145,['red','blue','red'][i],seg=10)
    m.cyl((.1,.05,.74),(.1,.05,.95),.035,'woodD',r2=.028,seg=8); m.cyl((-.14,-.1,.74),(-.14,-.1,.78),.1,'white',r2=.12,seg=12); m.cyl((-.14,-.1,.775),(-.14,-.1,.79),.1,'fruit1',seg=12); o.append(m)
    m=Model('crates'); m.part('body')
    for i,(x,z,c) in enumerate(((-.3,0,'red'),(.2,0,'yellow'),(-.3,.3,'red'),(.22,.3,'blue'),(-.27,.6,'green'))):
        m.box((x,0,z+.14),(.44,.36,.27),c,bev=.012); m.box((x,.183,z+.15),(.26,.01,.09),'white',bev=0)
        for k in range(8): m.cyl((x-.15+.1*(k%4),-.08+.16*(k//4),z+.24),(x-.15+.1*(k%4),-.08+.16*(k//4),z+.31),.03,'woodD',r2=.015,seg=6) if i in(3,4,1) else None
    o.append(m)
    m=Model('fruit'); m.part('body'); m.box((0,0,.42),(1.7,.8,.06),'wood',rx=.0); [m.box((x,y,.2),(.06,.06,.42),'woodD',bev=0) for x in(-.75,.75) for y in(-.3,.3)]; m.box((0,.41,.34),(1.7,.03,.2),'green',bev=0)
    for i in range(5):
        x=-.66+i*.33; c=['fruit1','fruit2','fruit3','yellow','fruit2'][i]
        for a in range(3):
            for b in range(2): m.ball((x-.1+a*.1,-.18+b*.24,.53+.03*((a+b)%2)),(.07,.09,.06),c,u=5,v=3)
        m.ball((x,0,.62),(.07,.07,.06),c,u=7,v=5); m.box((x,.30,.62),(.2,.01,.11),'yellow',bev=0)
    m.cyl((0,-.3,.4),(0,-.3,2.25),.025,'gi',seg=6)
    for k in range(8): 
        a,b=k*math.pi/4,(k+1)*math.pi/4; bm=bmesh.new(); f=lambda r,t,z:bm.verts.new((r*math.cos(t),-.3+r*math.sin(t),z)); bm.faces.new((f(0,0,2.55),f(1.35,a,2.05),f(1.35,b,2.05))); bm2=bm.copy(); m.add(bm,['red','yellow'][k%2]); bmesh.ops.reverse_faces(bm2,faces=bm2.faces); me=bpy.data.meshes.new('b'); bm2.to_mesh(me); m.parts['body'].append((me,PAL[['red','yellow'][k%2]][0]))
    o.append(m)
    m=Model('drum'); m.part('body'); m.cyl((0,0,0),(0,0,.85),.28,'blue',seg=16); [m.torus_z if False else m.cyl((0,0,z),(0,0,z+.03),.295,'blue',seg=16) for z in(.28,.56,.82)]; m.cyl((0,0,.83),(0,0,.835),.25,'dark',seg=16); m.box((.5,.05,.18),(.4,.35,.36),'wood',bev=.02); m.ball((.48,.08,.45),(.22,.2,.18),'black',u=10,v=7); o.append(m)
    m=Model('payong'); m.part('body')
    for k in range(8):
        a,b=k*math.pi/4,(k+1)*math.pi/4; bm=bmesh.new(); f=lambda r,t,z:bm.verts.new((r*math.cos(t)+.18,.12+r*math.sin(t),z)); p=(f(0,0,2.12),f(.34,a,2.05),f(.34,b,2.05),f(.58,a,1.88),f(.58,b,1.88)); bm.faces.new(p[:3]); bm.faces.new((p[1],p[3],p[4],p[2])); bm2=bm.copy(); m.add(bm,'paint' if k%2 else 'white'); bmesh.ops.reverse_faces(bm2,faces=bm2.faces); me=bpy.data.meshes.new('b'); bm2.to_mesh(me); m.parts['body'].append((me,PAL['paint'][0]))
    m.cyl((.18,.12,1.1),(.18,.12,2.1),.01,'steel',seg=5); o.append(m)
    m=Model('bird'); m.part('body'); 
    for x in(1,-1): bm=bmesh.new(); bm.faces.new([bm.verts.new(q) for q in((0,.1,0),(x*.32,-.02,.12),(0,-.08,0))]); bm2=bm.copy(); m.add(bm,'dark'); bmesh.ops.reverse_faces(bm2,faces=bm2.faces); me=bpy.data.meshes.new('b'); bm2.to_mesh(me); m.parts['body'].append((me,PAL['dark'][0]))
    o.append(m); return o
bpy.ops.wm.read_factory_settings(use_empty=True)
out={}; stats=[]
def go(m,ratio=1):
    out[m.name]=export(m,ratio); stats.append(f"{m.name}:{sum(p['t'] for p in out[m.name].values())}")
go(underbone('alon',{})); go(underbone('bilis',{'sport':1,'w':.095,'fw':.08,'hz':.97})); go(scooter('munti',{'R':.27,'w':.085,'fat':.92})); go(scooter('klik',{'apronlight':1,'R':.285,'w':.1,'fat':1})); go(scooter('maxi',{'apronlight':1,'tunnel':1,'screen':1,'fat':1.22,'w':.14,'fw':.12,'len':.06,'hz':1.06})); go(scooter('ekuryente',{'R':.25,'w':.09,'fat':.85}))
go(rider('rider_floor')); go(rider('rider_peg','peg')); go(rider('rider_fwd','fwd')); go(rider('passenger','floor',True,-.34)); go(person()); go(person('ate',True))
for b in topboxes(): go(b)
for n,k in (('sedan','sedan'),('taxi','sedan'),('suv','suv'),('uv','van')): go(car(n,k),.6)
LITE=True; go(jeepney(),.7); go(bus(),.6); go(truck(),.6); go(tricycle(),.2); go(moto(),.2); go(parked())
for p in props()+clutter(): go(p)
pal=[v[1:] +[k] for k,v in sorted(PAL.items(),key=lambda a:a[1][0])]
json.dump({'pal':pal,'models':out},open('../game/models.json','w'),separators=(',',':')); print(' '.join(stats)); import os; print(os.path.getsize('../game/models.json')/1e6,'MB')
