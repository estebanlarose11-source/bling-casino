# Les masques de la Troupe : têtes complètes (la tête du modèle est repliée), texture peinte par calcul -> assets/decor/masques.glb
# Origine = centre du visage, visage vers -y (Blender). Usage : python3 tools/art/masques.py [nom…]
import bpy,bmesh,math,sys,os,random,io
import numpy as np
from mathutils import Vector,Matrix
from PIL import Image
src=open('tools/art/objets.py').read(); Z=''
i=src.index('bpy.ops.wm.read_factory'); j=src.index('# ── perceuse thermique'); exec(src[i:j])          # mêmes outils que objets.py
k=src.index("def masque(n,larme):"); l=src.index("masque('masque',False)"); exec(src[k:l].replace("def masque(n,larme):","def masque(n,larme,peau='porcelaine',trait_=\"dorure\"):").replace("add(b,'porcelaine')","add(b,peau)").replace("'dorure')","trait_)"))
TX=512
P_=np.array([(0,.166,.002,.002,.004),(.04,.164,.024,.022,.034),(.10,.156,.052,.046,.072),(.18,.138,.071,.064,.098),(.28,.108,.083,.080,.118),(.42,.055,.088,.090,.126),(.58,-.010,.084,.090,.118),(.70,-.066,.075,.084,.098),(.80,-.112,.064,.066,.078),(.88,-.146,.058,.050,.068),(.94,-.176,.060,.048,.068),(1,-.215,.070,.050,.072)])
def base(a,t,g=1.):
    z,w,av,ar=[np.interp(t,P_[:,0],P_[:,i]) for i in range(1,5)]; c=np.cos(a); s=np.sin(a)
    return s*w*g,.018-np.where(c>0,av,ar)*c*g,z*(1 if g==1 else 1+(g-1)*.6)
G=lambda x,s:np.exp(-(x/s)**2)
def visage(X,Y,Zz,a,nez=1.,creux=1.):      # relief d'un visage sous un tissu
    f=np.clip(np.cos(a),0,1)**.5
    d=.021*nez*G(X,.012)*np.where(Zz>-.018,G(Zz+.018,.040),G(Zz+.018,.012))+.007*G(np.abs(X)-.028,.026)*G(Zz-.048,.012)-.011*creux*G(np.abs(X)-.031,.017)*G(Zz-.022,.013)+.006*G(X,.024)*(G(Zz+.052,.007)+G(Zz+.066,.008))+.008*G(X,.02)*G(Zz+.098,.014)
    return d*f
COU=lambda *c:np.array(c,float)
def lin(c): return tuple((x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x in c)
class T:                                     # la peinture : positions 3D de chaque point de la texture
    def __init__(s,fond,a,X,Y,Zz): s.c=np.ones((*X.shape,3))*COU(*fond); s.X,s.Y,s.Z,s.a=X,Y,Zz,a; s.av=np.cos(a)>0; s.r=np.random.default_rng(3)
    def met(s,m,c,op=1.): m=np.clip(m,0,1)[...,None]*op; s.c=s.c*(1-m)+COU(*c)*m; return s
    def ell(s,x,z,rx,rz,doux=.12,rot=0.,sym=False):
        X=np.abs(s.X) if sym else s.X; dx,dz=X-x,s.Z-z; c,q=math.cos(rot),math.sin(rot); dx,dz=dx*c+dz*q,-dx*q+dz*c
        return np.clip((1-np.hypot(dx/rx,dz/rz))/doux+.5,0,1)*s.av
    def trait(s,pts,e):                       # ligne brisée dans le plan du visage
        d=np.full(s.X.shape,9.)
        for (x0,z0),(x1,z1) in zip(pts,pts[1:]):
            vx,vz=x1-x0,z1-z0; k=np.clip(((s.X-x0)*vx+(s.Z-z0)*vz)/(vx*vx+vz*vz+1e-12),0,1); d=np.minimum(d,np.hypot(s.X-x0-k*vx,s.Z-z0-k*vz))
        return np.clip((e-d)/.0009+.5,0,1)*s.av
    def bruit(s,f=8,k=.12):
        n=np.zeros((TX,TX)); 
        for o in range(3): q=s.r.random((f*2**o,f*2**o)); n+=np.asarray(Image.fromarray(np.uint8(q*255)).resize((TX,TX),Image.BICUBIC),float)/255/2**o
        n=n/1.75-.5; s.c=s.c*(1+n[...,None]*k*2); return s
def matt(n,c,r,m=0.):                         # matière avec texture
    im=bpy.data.images.new(n,TX,TX); a=np.ones((TX,TX,4),np.float32); a[...,:3]=np.clip(c,0,1)[::-1]; im.pixels.foreach_set(a.ravel()); im.pack()
    x=bpy.data.materials.new(n); x.use_nodes=True; b=x.node_tree.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=r; b.inputs['Metallic'].default_value=m
    t=x.node_tree.nodes.new('ShaderNodeTexImage'); t.image=im; x.node_tree.links.new(b.inputs['Base Color'],t.outputs['Color']); A[n]=x
def tete(n,fond,peint,relief=None,r=.8,g=1.,U=60,V=46,m=0.,forme=None):
    relief=relief or (lambda X,Y,Zz,a:visage(X,Y,Zz,a)); f=forme or (lambda a,t:base(a,t,g))
    def pos(a,t):
        X,Y,Zz=f(a,t); d=relief(X,Y,Zz,a); d=d if isinstance(d,tuple) else (0,-d,0); return X+d[0],Y+d[1],Zz+d[2]
    a=(np.arange(TX)+.5)/TX*2*math.pi-math.pi; t=(np.arange(TX)+.5)/TX; Ta,Tt=np.meshgrid(a,t); X,Y,Zz=f(Ta,Tt); p=T(fond,Ta,X,Y,Zz); p.t=Tt; peint(p); matt(n+'_t',p.c,r,m)
    a=np.arange(U+1)/U*2*math.pi-math.pi; t=(np.arange(V+1)/V)**.93; Ga,Gt=np.meshgrid(a,t); X,Y,Zz=pos(Ga,Gt); b=bmesh.new(); uv=b.loops.layers.uv.new('UVMap'); W=[[b.verts.new((X[j,i],Y[j,i],Zz[j,i])) for i in range(U)] for j in range(V+1)]
    for j in range(V):
        for i in range(U):
            q=b.faces.new((W[j][i],W[j+1][i],W[j+1][(i+1)%U],W[j][(i+1)%U]))
            for lo,(jj,ii) in zip(q.loops,((j,i),(j+1,i),(j+1,i+1),(j,i+1))): lo[uv].uv=(ii/U,1-t[jj])
    bmesh.ops.recalc_face_normals(b,faces=b.faces[:]); add(b,n+'_t')
def boule(m,x,y,z,rx,ry=None,rz=None,rot=(0,0,0),n=14):
    b=bmesh.new(); bmesh.ops.create_uvsphere(b,u_segments=n,v_segments=max(6,n*2//3),radius=1); bmesh.ops.scale(b,vec=(rx,ry or rx,rz or rx),verts=b.verts); return add(b,m,(x,y,z),rot)
def corne(m,P,R,n=10):                        # tube effilé le long de points
    b=bmesh.new(); L=[]; P=[Vector(p) for p in P]
    for i,p in enumerate(P):
        d=(P[min(i+1,len(P)-1)]-P[max(i-1,0)]).normalized(); u=d.orthogonal().normalized(); v=d.cross(u); L.append([b.verts.new(p+(u*math.cos(2*math.pi*k/n)+v*math.sin(2*math.pi*k/n))*R[i]) for k in range(n)])
    for a,c in zip(L,L[1:]):
        for k in range(n): b.faces.new((a[k],a[(k+1)%n],c[(k+1)%n],c[k]))
    b.faces.new(L[0][::-1]); b.faces.new(L[-1]); bmesh.ops.recalc_face_normals(b,faces=b.faces[:]); add(b,m)
def oreille(m,mi,x,z,l,h,rot,y=.02,pli=.35):       # oreille plate et creuse, des deux côtés
    for s in (-1,1):
        for mm,k,dy in ((m,1.,0),(mi,.66,-.006)):
            b=bmesh.new(); bmesh.ops.create_uvsphere(b,u_segments=12,v_segments=10,radius=1)
            for v in b.verts: v.co=Vector((v.co.x*l*k*(1-.35*max(0,v.co.z)**2),v.co.y*.010*k+dy+pli*.02*(v.co.x**2),v.co.z*h*k+h*.75))
            o=add(b,mm); o.rotation_euler=(-.12,s*rot,0); o.location=(s*x,y,z)
def yeux(x=.031,z=.022,y=-.078,r=.0115,iris='iris'):
    for s in (-1,1): boule('oeil',s*x,y+.004,z,r,n=12); boule(iris,s*x,y+.004-r*.62,z,r*.52,n=10)
for q,v in {'oeil':((.80,.78,.74),.12),'iris':((.03,.02,.012),.08),'iris_j':((.75,.42,.02),.1),'truffe':((.012,.010,.010),.25),'dent':((.82,.76,.62),.3),'laine':((.05,.05,.055),.95),'laine_r':((.42,.02,.02),.95),'blanc':((.82,.82,.80),.9),'rose':((.75,.26,.28),.7),'orange':((.80,.20,.02),.8),'bleu':((.03,.14,.55),.8),'verte':((.03,.26,.06),.85),'nezr':((.65,.015,.01),.2),'corne':((.10,.06,.04),.45),'bois_r':((.16,.085,.035),.8),'chair':((.55,.30,.20),.6),'plast':((.02,.02,.022),.4),'visiere':((.01,.012,.018),.04),'gris_f':((.10,.095,.09),.95),'carotte':((.80,.22,.02),.6),'filtre':((.06,.065,.05),.55),'or_':((1,.62,.16),.22),'pelage':((.17,.15,.14),.95),'brun':((.11,.055,.025),.95),'noir_p':((.02,.02,.02),.95),'roux':((.55,.17,.03),.95),'citr':((.70,.20,.01),.45),'tige':((.10,.13,.03),.8),'rouge_m':((.40,.01,.01),.4)}.items():
    A[q]=mat(q,v[0],v[1],1. if q=='or_' else 0.)
M={}
def fait(f): M[f.__name__]=f; return f
def grille(p,per=.0040,k=.10): p.c*=(1-k+k*np.sin(p.Z*2*math.pi/per))[...,None]*(1-.05+.05*np.sin(p.a*150))[...,None]
YN=(.010,.010,.012)
# ───── sacs en papier : une boîte de kraft froissé, un visage au feutre
def sac(n,dessin):
    r=random.Random(n)
    def forme(a,t):
        c,s=np.cos(a),np.sin(a); e=6.; k=(np.abs(c)**e+np.abs(s)**e)**(-1/e); z=.185-t*.36; h=np.clip(t*22,0,1)**.6; pl=1+.03*np.sin(a*3+t*11)*np.sin(t*17+1)+.018*np.sin(a*7-t*23)+.05*np.clip(t-.8,0,1)*np.sin(a*9)
        return s*k*.108*h*pl,.018-c*k*.112*h*pl,z+.006*np.sin(a*4+t*3)*h
    def peint(p):
        p.bruit(10,.10); x=np.abs(np.abs(p.a)-math.pi/4); p.c*=(1-.22*G(x,.05)-.18*G(np.abs(p.a)-3*math.pi/4,.05))[...,None]; p.c*=(1-.10*G(np.sin(p.t*26+p.a*2),.12)-.08*G(np.sin(p.t*15-p.a*3),.1))[...,None]; dessin(p)
        p.met(p.ell(.034,.026,.0135,.0125,sym=True),YN)
    tete(n,(.62,.46,.29),peint,lambda X,Y,Zz,a:0*X,.92,forme=forme,U=56,V=34); done(n)
FE=(.035,.03,.04)
@fait
def papier1(): sac('papier1',lambda p:(p.met(p.trait([(-.05,-.045),(-.035,-.068),(-.012,-.080),(.012,-.080),(.035,-.068),(.05,-.045)],.0036),FE),p.met(p.ell(.062,-.03,.014,.010,sym=True),(.78,.25,.25),.7)))
@fait
def papier2(): sac('papier2',lambda p:(p.met(p.trait([(-.042,-.082),(-.025,-.064),(0,-.058),(.025,-.064),(.042,-.082)],.0034),FE),p.met(p.trait([(-.055,.060),(-.018,.048)],.003),FE),p.met(p.trait([(.055,.060),(.018,.048)],.003),FE),p.met(p.ell(-.036,-.012,.006,.012),(.15,.35,.75))))
@fait
def papier3(): sac('papier3',lambda p:(p.met(p.trait([(-.06,.046),(-.018,.062)],.0045),FE),p.met(p.trait([(.06,.046),(.018,.062)],.0045),FE),p.met(np.maximum(p.ell(-.022,-.040,.026,.012,rot=.35),p.ell(.022,-.040,.026,.012,rot=-.35)),FE),p.met(p.trait([(-.02,-.075),(.02,-.075)],.003),FE)))
@fait
def papier4(): sac('papier4',lambda p:[p.met(p.trait(q,.0036),FE) for q in ([(-.045,-.06),(-.03,-.075),(-.015,-.06),(0,-.075),(.015,-.06),(.03,-.075),(.045,-.06)],[(-.02,.115),(-.014,.13),(.008,.13),(.014,.115),(0,.10),(0,.088)],[(0,.073),(.0005,.072)])])
# ───── cagoules
def cagoule(n,fond,motif=None,pompon=None,un=False):
    def peint(p):
        if motif: motif(p)
        grille(p); p.bruit(12,.10); o=p.ell(0,.022,.054,.0165) if un else p.ell(.030,.022,.0205,.0135,sym=True)
        b=p.ell(0,.022,.060,.0215) if un else p.ell(.030,.022,.0262,.0182,sym=True); p.met(b,tuple(np.array(fond)*.55)); p.met(o,(.70,.50,.39)); p.met(p.ell(.031,.022,.0135,.0070,sym=True),(.05,.03,.03)); p.met(np.maximum(p.trait([(-.044,.034),(-.018,.031)],.0014),p.trait([(.044,.034),(.018,.031)],.0014)),(.12,.07,.05))
        if not un: p.met(p.ell(0,-.058,.024,.0085),tuple(np.array(fond)*.5)); p.met(p.ell(0,-.058,.019,.0045),(.42,.18,.16))
    tete(n,fond,peint,lambda X,Y,Zz,a:visage(X,Y,Zz,a)+.0015*np.sin(Zz*1571),.95); yeux(z=.022,y=-.0735,r=.0100)
    if pompon: boule(pompon,0,.02,.185,.030,n=16)
    done(n)
@fait
def cagoule1(): cagoule('cagoule1',(.045,.045,.05))
@fait
def cagoule2(): cagoule('cagoule2',(.20,.22,.12),un=True)
@fait
def cagoule3(): cagoule('cagoule3',(.50,.05,.05),lambda p:p.met(np.clip((np.sin(p.Z*2*math.pi/.05)*4+.5),0,1),(.80,.78,.74)))
@fait
def cagoule4(): cagoule('cagoule4',(.08,.13,.30),lambda p:(p.met(np.clip((p.Z-.095)/.001,0,1),(.80,.30,.05)),p.met(np.clip(1-np.abs(p.Z-.095)/.007+.5,0,1),(.85,.83,.78))),'orange')
@fait
def cagoule5(): cagoule('cagoule5',(.70,.22,.42),un=True,pompon='blanc')
# ───── porcelaines
def porc(n,larme,peau,tr): masque(n,larme,peau,tr)
A['p_noir']=mat('p_noir',(.012,.012,.014),.10); A['p_rouge']=mat('p_rouge',(.33,.010,.012),.12); A['p_or']=mat('p_or',(.95,.60,.17),.22,1.)
@fait
def porc3(): porc('porc3',False,'p_noir','dorure')
@fait
def porc4(): porc('porc4',True,'p_rouge','dorure')
@fait
def porc5(): porc('porc5',False,'p_or','fente')
# ───── animaux
def museau(X,Zz,a,A_,sx,z0,sz): return A_*G(X,sx)*G(Zz-z0,sz)*np.clip(np.cos(a),0,1)
B_=np.array([(0,.172,.002,.002,.004),(.04,.170,.030,.028,.034),(.10,.160,.064,.056,.072),(.18,.140,.092,.076,.100),(.28,.106,.110,.090,.122),(.42,.050,.120,.098,.132),(.58,-.014,.116,.098,.126),(.70,-.068,.100,.090,.108),(.80,-.110,.082,.074,.090),(.88,-.142,.076,.064,.082),(.94,-.172,.080,.062,.082),(1,-.215,.094,.066,.088)])
def bete(a,t):
    z,w,av,ar=[np.interp(t,B_[:,0],B_[:,i]) for i in range(1,5)]; w,av,ar=[np.where(t>0,v,v) for v in (w,av,ar)]; c=np.cos(a); return np.sin(a)*w,.018-np.where(c>0,av,ar)*c,z
def poils(p,k=.22): n=p.r.random((TX,TX)); q=np.asarray(Image.fromarray(np.uint8(n*255)).resize((TX,TX//14)).resize((TX,TX),Image.BICUBIC),float)/255-.5; p.c*=(1+q*k*2)[...,None]; p.bruit(8,.10)
@fait
def lapin():
    tete('lapin',(.80,.78,.75),lambda p:(p.met(p.ell(0,-.03,.042,.034,.5),(.93,.92,.90)),poils(p,.10),p.met(p.ell(.044,.034,.020,.022,sym=True),YN),p.met(p.trait([(0,-.028),(0,-.044),(-.016,-.052)],.0014),FE),p.met(p.trait([(0,-.044),(.016,-.052)],.0014),FE)),lambda X,Y,Zz,a:museau(X,Zz,a,.044,.042,-.030,.034)+.012*G(np.abs(X)-.022,.016)*G(Zz+.038,.016),.9,forme=bete)
    boule('rose',0,-.148,-.018,.009,.007,.006); cu('dent',.020,.005,.024,0,-.130,-.066,.003); yeux(.044,.034,-.086,.0145); oreille('blanc','rose',.044,.150,.032,.115,.13); done('lapin')
@fait
def cochon():
    tete('cochon',(.80,.45,.42),lambda p:(p.bruit(8,.10),p.met(p.ell(.044,.036,.017,.017,sym=True),YN),p.met(p.ell(.050,-.02,.018,.014,.7,sym=True),(.85,.30,.32),.5),p.met(p.trait([(-.028,-.068),(-.012,-.077),(.012,-.077),(.028,-.068)],.0018),(.35,.08,.09))),lambda X,Y,Zz,a:museau(X,Zz,a,.034,.044,-.022,.034)+.006*G(np.abs(X)-.04,.02)*G(Zz+.03,.03),.45,forme=bete)
    o=cy('rose',.036,.044,0,-.142,-.020,'y',20,.025,.004); [boule('truffe',s*.014,-.165,-.019,.0065,.003,.0100) for s in (-1,1)]; yeux(.044,.036,-.087,.012); oreille('rose','rose',.082,.118,.032,.040,.55); done('cochon')
@fait
def loup():
    tete('loup',(.23,.21,.21),lambda p:(p.met(p.ell(0,-.035,.040,.034,.6),(.60,.57,.53)),p.met(p.ell(.044,.056,.026,.011,.5,sym=True),(.62,.60,.56)),p.met(np.clip((-.085-p.Z)/.03,0,1)*p.av,(.55,.52,.48)),poils(p,.32),p.met(p.ell(.042,.032,.0195,.0125,sym=True,rot=.35),YN)),lambda X,Y,Zz,a:museau(X,Zz,a,.082,.036,-.030,.034)+.010*G(np.abs(X)-.03,.016)*G(Zz-.050,.012),.95,forme=bete)
    boule('truffe',0,-.181,-.018,.013,.010,.010); [corne('dent',[(s*x,-.146+x*1.2,-.056),(s*x,-.148+x*1.2,-.078)],[.0042,.0006],8) for s in (-1,1) for x in (.012,.024)]; yeux(.042,.032,-.087,.0115,'iris_j'); oreille('pelage','gris_f',.070,.135,.034,.056,.30); done('loup')
def _ours(n,fond,mu,yn,or_,ory):
    tete(n,fond,lambda p:(p.met(p.ell(0,-.034,.036,.028,.5),mu),yn(p),poils(p,.24),p.met(p.ell(.040,.034,.015,.015,sym=True),YN),p.met(p.trait([(0,-.030),(0,-.046),(-.014,-.054)],.0016),FE),p.met(p.trait([(0,-.046),(.014,-.054)],.0016),FE)),lambda X,Y,Zz,a:museau(X,Zz,a,.050,.044,-.030,.036)+.010*G(np.abs(X)-.035,.02)*G(Zz-.055,.014),.95,1.,forme=bete)
    boule('truffe',0,-.153,-.014,.018,.011,.012); yeux(.040,.034,-.090,.0115); oreille(or_,ory,.086,.118,.036,.032,.50); done(n)
@fait
def ours(): _ours('ours',(.27,.15,.075),(.52,.36,.22),lambda p:0,'brun','bois_r')
@fait
def panda(): _ours('panda',(.82,.81,.78),(.86,.85,.82),lambda p:p.met(p.ell(.045,.028,.028,.034,.2,rot=.5,sym=True),(.03,.03,.03)),'noir_p','noir_p')
@fait
def renard():
    tete('renard',(.66,.25,.07),lambda p:(p.met(np.clip((.012-p.Z-np.abs(p.X)*.35+.006)/.004,0,1)*p.av*np.clip((np.abs(p.X)-.004+ (p.Z<-.045))/.004,0,1),(.86,.83,.78)),poils(p,.20),p.met(p.ell(.042,.032,.019,.012,sym=True,rot=.4),YN)),lambda X,Y,Zz,a:museau(X,Zz,a,.080,.030,-.030,.029),.95,forme=bete)
    boule('truffe',0,-.177,-.022,.010,.008,.008); yeux(.042,.032,-.087,.0110,'iris_j'); oreille('roux','noir_p',.068,.130,.036,.062,.30); done('renard')
# ───── clowns
def clown(n,fond,cheveux,yeuxc,bouche,triste=False,nez='nezr',sinistre=False):
    def peint(p):
        p.bruit(9,.05)
        for s in (-1,1): p.met(p.ell(s*.031,.034,.021,.030 if not sinistre else .024,.15),yeuxc)
        p.met(p.ell(.031,.022,.0155,.0095,sym=True),YN)
        if triste: p.met(p.ell(0,-.070,.040,.020),bouche); p.met(p.ell(0,-.082,.034,.020),fond); p.met(p.ell(.031,-.008,.005,.012,sym=True),(.12,.35,.75))
        else: p.met(p.ell(0,-.050,.052,.028),bouche); p.met(p.ell(0,-.036,.050,.022),fond); p.met(p.trait([(-.040,-.052),(-.018,-.067),(.018,-.067),(.040,-.052)],.0022),(.05,.01,.01))
        if sinistre:
            for x in (-.030,-.018,-.006,.006,.018,.030): p.met(p.trait([(x,-.060),(x,-.075)],.0012),(.05,.01,.01))
            p.met(p.trait([(.031,.05),(.031,-.02)],.0016),(.02,.02,.02)); p.met(p.trait([(-.031,.05),(-.031,-.02)],.0016),(.02,.02,.02))
        p.met(np.maximum(p.trait([(-.050,.075),(-.030,.086),(-.014,.076)],.0022),p.trait([(.050,.075),(.030,.086),(.014,.076)],.0022)),(.05,.03,.03))
    tete(n,fond,peint,lambda X,Y,Zz,a:visage(X,Y,Zz,a,.7)+.012*G(np.abs(X)-.040,.018)*G(Zz+.022,.018),.35)
    boule(nez,0,-.112,-.010,.0165,n=16); r=random.Random(n)
    for s in (-1,1):
        for q in range(16): boule(cheveux,s*(.080+r.random()*.034),.012+r.uniform(-.028,.065),.075+r.uniform(-.050,.055),.020+r.random()*.010,n=8)
    done(n)
@fait
def clown1(): clown('clown1',(.86,.84,.80),'orange',(.10,.28,.62),(.66,.05,.05))
@fait
def clown2(): clown('clown2',(.86,.84,.80),'bleu',(.85,.60,.08),(.70,.06,.12))
@fait
def clown3(): clown('clown3',(.84,.83,.82),'verte',(.16,.16,.20),(.60,.05,.08),True)
@fait
def clown4(): clown('clown4',(.70,.69,.62),'rouge_m',(.05,.045,.05),(.35,.02,.02),sinistre=True)
# ───── cauchemars
@fait
def crane():
    def peint(p):
        p.bruit(10,.16); p.met(p.ell(.031,.020,.0215,.0215,.15,sym=True),YN); p.met(p.ell(.006,-.018,.0065,.014,.2,rot=-.3,sym=True),YN); p.met(np.clip((-.105-p.Z)/.02,0,1),(.05,.05,.05)); p.met(p.ell(.062,-.05,.014,.024,.7,sym=True),(.20,.17,.13),.8)
        for x in np.linspace(-.036,.036,9): p.met(p.trait([(x,-.050),(x,-.078)],.0011),(.10,.08,.06))
        p.met(p.trait([(-.040,-.063),(0,-.066),(.040,-.063)],.0014),(.06,.05,.04)); p.met(p.trait([(.02,.13),(.014,.11),(.024,.095),(.018,.08)],.0010),(.12,.10,.08))
    tete('crane',(.78,.72,.60),peint,lambda X,Y,Zz,a:np.clip(np.cos(a),0,1)**.5*(-.022*G(np.abs(X)-.031,.017)*G(Zz-.020,.017)-.012*G(X,.010)*G(Zz+.018,.013)+.010*G(np.abs(X)-.048,.016)*G(Zz+.006,.012)-.012*G(np.abs(X)-.056,.016)*G(Zz+.045,.022)+.008*G(X,.040)*G(Zz+.062,.020)),.5); done('crane')
@fait
def citrouille():
    def forme(a,t):
        h=t*math.pi*.93; cot=1-.10*np.abs(np.sin(a*4.5)); r=np.sin(h)**.72*cot; return np.sin(a)*r*.150,.018-np.cos(a)*r*.142,.010+np.cos(h)*.150-.022*G(np.sin(h),.28)*(t<.5)
    def tri(p,x,z,l,h_): return np.clip((h_*(1-np.abs(p.X-x)/l)-(p.Z-z))/.0015,0,1)*np.clip((p.Z-z)/.0015,0,1)*p.av
    def peint(p):
        p.c*=(1-.35*G(np.sin(p.a*4.5),.22))[...,None]; p.bruit(8,.14); L=(1.,.62,.10)
        for q,op in (((.10,.03,.0),1),): 
            for m in (tri(p,-.046,.018,.031,.050),tri(p,.046,.018,.031,.050),tri(p,0,-.022,.014,.024)): p.met(m,L)
            g=np.clip((.080-np.abs(p.X))/.002,0,1)*np.clip((p.Z-(-.098+.9*p.X**2*4))/.002,0,1)*np.clip(((-.052+3.2*p.X**2)-p.Z)/.002,0,1)*p.av; d=((np.abs(p.X)%.036<.014)&(p.Z>-.072)); p.met(g*(~d),L)
    tete('citrouille',(.78,.32,.04),peint,lambda X,Y,Zz,a:0*X,.45,forme=forme,U=80,V=34); corne('tige',[(0,.02,.125),(.004,.022,.160),(.022,.02,.185)],[.022,.013,.012],8); done('citrouille')
@fait
def diable():
    tete('diable',(.52,.035,.025),lambda p:(p.bruit(9,.16),p.met(p.ell(.032,.022,.017,.0095,sym=True,rot=.4),YN),p.met(np.maximum(p.trait([(-.054,.056),(-.012,.036)],.0045),p.trait([(.054,.056),(.012,.036)],.0045)),(.03,.01,.01)),p.met(p.ell(0,-.060,.036,.010),(.06,.01,.01)),p.met(p.trait([(-.030,-.058),(.030,-.058)],.0022),(.80,.74,.58)),p.met(p.ell(0,-.104,.014,.020,.4),(.03,.02,.02))),lambda X,Y,Zz,a:visage(X,Y,Zz,a,1.5,1.2)+.012*G(np.abs(X)-.045,.016)*G(Zz+.004,.014)+.016*G(X,.013)*G(Zz+.108,.016),.35)
    [corne('corne',[(s*.036,-.030,.135),(s*.056,-.040,.170),(s*.066,-.026,.205),(s*.058,-.004,.232)],[.016,.012,.007,.001]) for s in (-1,1)]; yeux(.032,.022,-.074,.0085,'iris_j'); done('diable')
@fait
def fantome():       # un fantôme de dessin animé : tout rond, vert d'eau, bouche ronde et joues roses (jamais de pointe : on dirait une cagoule)
    def forme(a,t):
        k=np.clip(t/.42,0,1)*math.pi/2; r=np.sin(k)*(1+.05*np.clip(t-.55,0,1)*np.sin(a*7)*4); return np.sin(a)*r*.106,.018-np.cos(a)*r*.112,np.where(t<.42,.046+.106*np.cos(k),.046-(t-.42)*.33)
    tete('fantome',(.62,.86,.80),lambda p:(p.bruit(7,.05),p.c.__imul__((1-.14*G(np.sin(p.a*7),.35)*np.clip(p.t*2-.8,0,1))[...,None]),p.met(p.ell(.034,.030,.020,.028,sym=True),YN),p.met(p.ell(.040,.040,.006,.008,sym=True),(1,1,1)),p.met(p.ell(.060,-.016,.016,.010,.6,sym=True),(.95,.50,.55),.8),p.met(p.ell(0,-.050,.020,.024),YN),p.met(p.ell(0,-.062,.012,.010),(.85,.25,.30))),lambda X,Y,Zz,a:0*X,.92,forme=forme,V=40); done('fantome')
# ───── métal et plastique
@fait
def hockey():
    def peint(p):
        p.bruit(9,.10); p.met(p.ell(.031,.022,.0195,.0135,sym=True),YN)
        for z in (.105,.085,.065):
            for x in (-.030,-.010,.010,.030): p.met(p.ell(x,z+(.006 if abs(x)<.02 else 0),.0035,.0035,.4),YN)
        for z in (-.045,-.063,-.081):
            for x in (-.036,-.018,0,.018,.036): p.met(p.ell(x,z,.0035,.0035,.4),YN)
        p.met(p.trait([(-.012,.140),(0,.110),(.012,.140)],.0050),(.55,.03,.03)); [p.met(p.ell(s*.060,-.018,.012,.007,.15,rot=-s*.7),(.55,.03,.03)) for s in (-1,1)]; p.met(np.clip((np.abs(p.a)-1.55)/.02,0,1),(.05,.05,.055)); p.met(np.clip((np.abs(p.a)-1.55)/.02,0,1)*np.clip((.010-np.abs(p.Z-.03))/.001,0,1),(.12,.10,.08)); p.met(np.clip((-.115-p.Z)/.002,0,1),(.05,.05,.055))
    tete('hockey',(.80,.78,.70),peint,lambda X,Y,Zz,a:visage(X,Y,Zz,a,.9,.6)+.006*(np.abs(a)<1.5)*(Zz>-.115),.35,1.02); done('hockey')
@fait
def soudeur():
    tete('soudeur',(.05,.05,.055),lambda p:0,lambda X,Y,Zz,a:0*X,.95,.97,40,24)
    b=bmesh.new(); W=[]; 
    for j in range(13):
        t=j/12; z=.165-t*.315; w=.100-.018*t; av=.128+.012*math.sin(t*math.pi)-.02*t; W.append([b.verts.new((math.sin(q)*w*1.12,.030-math.cos(q)**.75*av if math.cos(q)>0 else .030,z)) for q in np.linspace(-math.pi/2,math.pi/2,25)])
    for c,d in zip(W,W[1:]):
        for i in range(24): b.faces.new((c[i],d[i],d[i+1],c[i+1]))
    b.faces.new([v for v in W[0]][::-1]); bmesh.ops.recalc_face_normals(b,faces=b.faces[:]); add(b,'plast')
    cu('gris',.118,.012,.062,0,-.109,.034,.006); cu('visiere',.100,.010,.046,0,-.114,.034,.003); [cy('gris',.014,.012,s*.110,.026,.055,'x',14) for s in (-1,1)]; [cu('rouge_m',.007,.004,.085,s*.030,-.112,-.075,.002,(0,s*.25,0)) for s in (-1,1)]; done('soudeur')
@fait
def gaz():
    tete('gaz',(.10,.115,.075),lambda p:(p.bruit(9,.14),p.met(np.clip((np.abs(p.a)-1.35)/.03,0,1),(.035,.035,.04))),lambda X,Y,Zz,a:visage(X,Y,Zz,a,.7,.2)+.022*G(X,.030)*G(Zz+.045,.028),.6,1.03)
    for s in (-1,1): cy('plast',.029,.018,s*.034,-.088,.026,'y',22,.026); cy('visiere',.0245,.006,s*.034,-.099,.026,'y',22); cy('filtre',.030,.042,s*.056,-.105,-.066,'y',18,.028,.003).rotation_euler=(math.pi/2,0,s*.65); cu('plast',.010,.150,.016,s*.088,.03,.060,.003)
    cy('gris',.018,.020,0,-.116,-.044,'y',16); done('gaz')
@fait
def moto():
    def forme(a,t): h=t*math.pi*.78; r=np.sin(h)**.62; return np.sin(a)*r*.124,.014-np.cos(a)*r*np.where(np.cos(a)>0,.138,.142),.020+np.cos(h)*.158
    tete('moto',(.03,.03,.034),lambda p:(p.met(np.clip((.035-np.abs(p.a*np.sin(p.t*2.45)))/.002,0,1)*(p.Z>.07),(.70,.05,.03)),p.met(np.clip((.012-np.abs(np.abs(p.a)-.12-.0))/.004,0,1)*(p.Z>.07),(.80,.78,.74))),lambda X,Y,Zz,a:.016*G(X,.05)*G(Zz+.070,.030),.12,forme=forme,U=56,V=34)
    b=bmesh.new(); W=[]
    for j in range(9): h=1.02+j*.085; r=math.sin(h)**.62; W.append([b.verts.new((math.sin(q)*r*.129,.014-math.cos(q)*r*.146,.020+math.cos(h)*.158)) for q in np.linspace(-1.35,1.35,25)])
    for c,d in zip(W,W[1:]):
        for i in range(24): b.faces.new((c[i],d[i],d[i+1],c[i+1]))
    bmesh.ops.recalc_face_normals(b,faces=b.faces[:]); add(b,'visiere'); [cy('gris',.013,.010,s*.126,-.012,.052,'x',14) for s in (-1,1)]; done('moto')
# ───── Noël
def bonnet(m,bord,pomp='blanc',pt=((0,.02,.110),(.004,.03,.165),(.030,.050,.215),(.075,.060,.225),(.105,.062,.180))): corne(m,pt,[.100,.080,.045,.022,.012],18); tor(bord,.090,.021,0,.018,.105,'z',30,10); boule(pomp,*[a+b for a,b in zip(pt[-1],(.004,0,-.012))],.024)
PEAU=(.72,.46,.35)
def humain(p,sourc=(.80,.80,.78),joue=True): p.bruit(8,.05); p.met(p.ell(.031,.022,.0135,.0085,sym=True),YN); p.met(np.maximum(p.trait([(-.046,.046),(-.018,.044)],.0045),p.trait([(.046,.046),(.018,.044)],.0045)),sourc); joue and p.met(p.ell(.045,-.012,.019,.015,.8,sym=True),(.80,.22,.20),.55)
@fait
def perenoel():
    tete('perenoel',PEAU,lambda p:humain(p),None,.55); boule('chair',0,-.104,-.014,.012,.011,.010); r=random.Random(4); bonnet('laine_r','blanc')
    for q in range(60): 
        a=r.uniform(-1.45,1.45); z=r.uniform(-.185,-.050); w=1-.5*max(0,(-z-.10)/.09); boule('blanc',math.sin(a)*.084*w,.010-math.cos(a)*(.092+.018*r.random())*max(.6,w),z+.035*abs(math.sin(a)),.021*r.uniform(.8,1.2),n=8)
    [boule('blanc',s*.022,-.108,-.034,.025,.011,.010,(0,s*.35,0)) for s in (-1,1)]; done('perenoel')
@fait
def lutin():
    tete('lutin',PEAU,lambda p:(humain(p,(.30,.12,.04)),p.met(p.trait([(-.032,-.050),(-.014,-.064),(.014,-.064),(.032,-.050)],.0022),(.45,.06,.07)),[p.met(p.ell(s*x,-.006+z,.0018,.0018,.5),(.45,.22,.14)) for s in (-1,1) for x,z in ((.03,0),(.038,.006),(.044,-.004))]),None,.55); bonnet('verte','laine_r','or_'); [corne('chair',[(s*.080,.02,.010),(s*.108,.022,.030),(s*.140,.028,.058)],[.020,.014,.001]) for s in (-1,1)]; done('lutin')
@fait
def neige():
    def forme(a,t): h=t*math.pi*.92; r=np.sin(h)**.75; return np.sin(a)*r*.128,.018-np.cos(a)*r*.126,.010+np.cos(h)*.150
    tete('neige',(.86,.88,.92),lambda p:p.bruit(10,.05),lambda X,Y,Zz,a:0*X,.75,forme=forme,V=34); corne('carotte',[(0,-.095,.000),(0,-.150,.002),(.004,-.200,-.004)],[.016,.010,.001]); [boule('truffe',s*.038,-.096,.040,.012,.007,.012) for s in (-1,1)]; [boule('truffe',.052*math.sin(a),-.100+.012*abs(a),-.036-.022*math.cos(a),.0065,n=8) for a in (-1,-.5,0,.5,1)]; cy('noir_p',.120,.012,0,.018,.128,'z',28); cy('noir_p',.078,.100,0,.018,.180,'z',28); cy('laine_r',.080,.022,0,.018,.146,'z',28); done('neige')
@fait
def renne():
    tete('renne',(.36,.20,.10),lambda p:(p.met(p.ell(0,-.036,.036,.030,.5),(.58,.42,.28)),poils(p,.18),p.met(p.ell(.044,.032,.018,.018,sym=True),YN)),lambda X,Y,Zz,a:museau(X,Zz,a,.064,.040,-.032,.034),.95,forme=bete); boule('nezr',0,-.170,-.020,.017); yeux(.044,.032,-.087,.0130); oreille('bois_r','rose',.094,.090,.022,.038,1.05)
    for s in (-1,1): corne('bois_r',[(s*.034,.0,.135),(s*.050,.0,.180),(s*.082,.0,.215),(s*.092,.0,.262)],[.011,.010,.008,.003],8); corne('bois_r',[(s*.050,.0,.180),(s*.036,-.004,.222)],[.008,.002],8); corne('bois_r',[(s*.080,.0,.214),(s*.120,-.004,.234)],[.007,.002],8)
    done('renne')
# ───── lutteurs
def lutte(n,fond,c2,c3,motif):
    def peint(p):
        motif(p); p.met(p.ell(.031,.022,.0265,.0185,sym=True,rot=.25),c3); p.met(p.ell(.031,.022,.0185,.0110,sym=True,rot=.25),YN); p.met(p.ell(0,-.058,.031,.0150),c3); p.met(p.ell(0,-.058,.022,.0075),(.45,.18,.16)); p.met(np.clip((.0035-np.abs(p.Z+.150))/.001,0,1),c3); p.met(np.clip((np.abs(np.abs(p.a)-math.pi)<.05)*1.,0,1)*(p.Z<.10),c3); p.bruit(12,.04)
    tete(n,fond,peint,lambda X,Y,Zz,a:visage(X,Y,Zz,a,1.),.32); yeux(z=.022,y=-.0725,r=.0085); done(n)
def flamme(p,c): p.met(np.clip(((np.abs(p.X)*1.1+.020*np.sin(p.Z*90)-.030)-(.02-p.Z)*.10)/.0015,0,1)*p.av+(~p.av),c)
def etoile(p,c): r=np.hypot(p.X,p.Z-.095); an=np.arctan2(p.X,p.Z-.095); p.met(np.clip((.026*(1+.42*np.cos(an*5))-r)/.001,0,1)*p.av,c)
@fait
def lutteur1(): lutte('lutteur1',(.62,.03,.05),0,(.86,.66,.14),lambda p:(flamme(p,(.05,.05,.06)),etoile(p,(.86,.66,.14))))
@fait
def lutteur2(): lutte('lutteur2',(.04,.20,.60),0,(.84,.84,.86),lambda p:(p.met(np.clip((.026-np.abs(p.X))/.001,0,1)*(p.Z>.02)*p.av,(.84,.84,.86)),p.met(np.clip((.012-np.abs(p.X))/.001,0,1)*(p.Z>.04)*p.av,(.70,.05,.06))))
@fait
def lutteur3(): lutte('lutteur3',(.07,.42,.16),0,(.90,.55,.05),lambda p:p.met(np.clip(np.sin((p.Z+np.abs(p.X)*1.6)*2*math.pi/.045)*6,0,1),(.02,.12,.05)))
@fait
def lutteur4(): lutte('lutteur4',(.80,.62,.10),0,(.05,.05,.05),lambda p:(p.met(np.clip((np.sin(p.X*170+p.Z*70)*np.sin(p.Z*150-p.X*60)-.45)*8,0,1),(.10,.05,.02))))
L=sys.argv[1:] or list(M)
out=[]
for n in L: random.seed(n); np.random.seed(5); M[n](); out.append(bpy.data.objects[n])
for o in bpy.data.objects: o.select_set(o in out)
F='godot/assets/decor/masques.glb' if len(L)==len(M) else '/tmp/masques_essai.glb'
bpy.ops.export_scene.gltf(filepath=F,use_selection=True,export_animations=False,export_apply=True,export_image_format='WEBP',export_image_quality=85)
print(len(out),'masques',os.path.getsize(F)>>10,'Ko',sum(len(o.data.polygons) for o in out),'faces')
