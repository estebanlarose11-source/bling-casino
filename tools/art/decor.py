# Le décor : lit /tmp/map.json (tools/plan.mjs), construit la banque, calcule la lumière (Cycles) et écrit
# assets/decor/banque.glb (2 jeux d'UV) + lum0.webp (rez-de-chaussée, étage, parvis) / lum1.webp (sous-sol).
# python3 decor.py <taille lumière> <échantillons> [groupe]
import bpy,bmesh,json,math,sys,os
import numpy as np
from mathutils import Vector
from PIL import Image
SZ,SPP=int(sys.argv[1]),int(sys.argv[2]); ONLY=[int(sys.argv[3])] if len(sys.argv)>3 else [0,1]
M=json.load(open('/tmp/map.json')); O='assets/decor/'; K=4.0
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
TX={'marbre':('marbre',2),'moquette':('moquette',2),'tapis':('tapis',1.6),'technique':('granit',2),'beton':('beton',4),'granit':('granit',2),'granit_mur':('granit',2),'coffre_sol':('coffre_sol',2),
 'pierre':('pierre',2.4),'platre':('platre',4),'boiserie':('boiserie',1.1),'comptoir':('bois',1.6),'plateau':('marbre_noir',2.5),'colonne':('marbre_mur',3),'cuir':('cuir',1),'metal':('metal',1.6),'blinde':('blinde',2),
 'laiton':('laiton',1),'plafond':('plafond',3),'plafond_hall':('plafond',3),'beton_plafond':('beton',4),'beton_mur':('beton',4),'brique':('brique',2.2),'asphalte':('asphalte',4),'marbre_mur':('marbre_mur',3),
 'immeuble':('immeuble',18),'lampe':(None,1,(1,1,1)),'noir':(None,1,(.03,.03,.035)),'bande':(None,1,(.75,.72,.66)),'jaune':(None,1,(.8,.5,.04)),'bleu':(None,1,(.02,.035,.11)),'rideau':('rideau',2),
 'livres':('livres',1),'tableaux':('tableaux',1),'cadran':('cadran',1),'rosace':('rosace',1),'etendard':('etendard',1),'feuille':('feuille',1),'danger':('danger',1.2),'ecrans':('ecrans',1),'eau':(None,1,(.01,.02,.03)),'rouge':(None,1,(.24,.012,.014)),'zinc':(None,1,(.13,.15,.17)),
 'vert':(None,1,(.01,.10,.05)),'globe':(None,1,(1,.8,.5)),'carton':(None,1,(.30,.20,.11)),'marbre_blanc':(None,1,(.62,.58,.52)),'buis':(None,1,(.03,.075,.02)),'verre_perle':(None,1,(.8,.8,.82)),'caoutchouc':(None,1,(.015,.015,.016))}
from PIL import ImageFile
geo=[{},{}]                      # groupe -> matière -> morceaux : (points en grille, normales ou None, uv ou None)
def patch(g,m,V,N=None,uv=None): geo[g].setdefault(m,[]).append((np.asarray(V,dtype=float),N,uv))
def quad(g,m,p,uv=None): patch(g,m,[[p[0],p[1]],[p[3],p[2]]],None,None if uv is None else np.array([[uv[0],uv[1]],[uv[3],uv[2]]],dtype=float))
def cube(g,m,x0,y0,z0,x1,y1,z1,skip=''):
    F={'d':[(x0,y0,z1),(x0,y0,z0),(x1,y0,z0),(x1,y0,z1)],'u':[(x0,y1,z0),(x0,y1,z1),(x1,y1,z1),(x1,y1,z0)],'n':[(x1,y0,z0),(x0,y0,z0),(x0,y1,z0),(x1,y1,z0)],
       's':[(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)],'w':[(x0,y0,z0),(x0,y0,z1),(x0,y1,z1),(x0,y1,z0)],'e':[(x1,y0,z1),(x1,y0,z0),(x1,y1,z0),(x1,y1,z1)]}
    for k,p in F.items():
        if k not in skip: quad(g,m,p)
def normales(V,tour):
    du=np.roll(V[:,:-1],-1,1)-np.roll(V[:,:-1],1,1) if tour else np.gradient(V,axis=1); du=np.concatenate([du,du[:,:1]],1) if tour else du; dv=np.gradient(V,axis=0); n=np.cross(du,dv); l=np.linalg.norm(n,axis=2)
    for j in range(len(V)):
        if l[j].max()<1e-7: k=1 if j==0 else j-1; n[j]=n[k]; l[j]=l[k]
    return n/np.maximum(l,1e-9)[...,None]
AXE={'y':lambda r,h,a:(r*np.sin(a),h,r*np.cos(a)),'x':lambda r,h,a:(h,r*np.cos(a),r*np.sin(a)),'z':lambda r,h,a:(r*np.cos(a),r*np.sin(a),h)}
def tour(g,m,c,prof,n=24,axe='y',cann=0,a0=0,a1=2*math.pi,uv=None,deform=None):
    """tournage : profil [(rayon, hauteur)] de bas en haut ; coupé aux angles vifs ; cann = nombre de cannelures"""
    seg=[[prof[0]]]
    for i in range(1,len(prof)):
        seg[-1].append(prof[i])
        if i<len(prof)-1:
            u=np.subtract(prof[i],prof[i-1]); v=np.subtract(prof[i+1],prof[i]); 
            if np.dot(u,v)<.80*np.linalg.norm(u)*np.linalg.norm(v): seg.append([prof[i]])
    plein=abs(a1-a0-2*math.pi)<1e-6
    for s in seg:
        N_=cann*5 if cann else n; a=np.linspace(a0,a1,N_+1); R=np.array([p[0] for p in s])[:,None]*np.ones(N_+1); H=np.array([p[1] for p in s])[:,None]*np.ones(N_+1)
        if cann: k=np.arange(N_+1)%5; R=R*(1-.075*np.array([0,.0,.8,1.,.8])[k])
        x,y,z=AXE[axe](R,H,a[None,:]); V=np.dstack([x+c[0],y+c[1],z+c[2]]); 
        if deform: V=deform(V)
        patch(g,m,V,normales(V,plein),uv(V) if uv else None)
def tube(g,m,P,r,n=8):
    P=np.array(P,dtype=float); T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; ref=np.array((0,1.,0)) if abs(T[0][1])<.9 else np.array((1.,0,0)); V=[]; r=np.ones(len(P))*r
    for p,t,q in zip(P,T,r):
        b=np.cross(t,ref); b/=np.linalg.norm(b); u=np.cross(b,t); ref=u; a=np.linspace(0,2*math.pi,n+1)[:,None]; V.append(p+q*(np.cos(a)*b+np.sin(a)*u))
    V=np.array(V); V=V[:,::-1]; N=normales(V,True); c=V.mean(1); 
    if np.sum((V[0,0]-c[0])*N[0,0])<0: V=V[:,::-1]; N=normales(V,True)
    patch(g,m,V,N)
def moulure(g,m,A,B,prof):
    """moulure droite de A à B (vue de face, A à gauche) : profil [(avancée, hauteur)] de bas en haut"""
    A,B=np.array(A,dtype=float),np.array(B,dtype=float); d=(B-A)/np.linalg.norm(B-A); o=np.cross(d,(0,1,0)); o=-o if 0 else o
    P=[A+o*p+np.array((0,h,0)) for p,h in prof]; Q=[B+o*p+np.array((0,h,0)) for p,h in prof]
    for i in range(len(prof)-1): quad(g,m,[P[i],Q[i],Q[i+1],P[i+1]])
def tableau(g,c,n,w,h,i,m='tableaux',cadre='laiton',e=.09):
    c=np.array(c,dtype=float); n=np.array(n,dtype=float); u=np.cross((0,1,0),n); v=np.array((0,1.,0)); q=lambda a,b,p:tuple(c+u*a+v*b+n*p)
    a,b=w/2,h/2; U=(0,1,0,1) if m!='tableaux' else (i%4/4+.004,(i%4+1)/4-.004,1-(i//4+1)/2+.004,1-(i//4)/2-.004); quad(g,m,[q(-a,-b,.02),q(a,-b,.02),q(a,b,.02),q(-a,b,.02)],[(U[0],U[2]),(U[1],U[2]),(U[1],U[3]),(U[0],U[3])])
    co=[(-1,-1),(1,-1),(1,1),(-1,1)]
    for k in range(4):
        s,t=co[k],co[(k+1)%4]
        for (d0,p0),(d1,p1) in (((0,.02),(.25,.05)),((.25,.05),(.7,.075)),((.7,.075),(1,.04)),((1,.04),(1,0))): quad(g,cadre,[q(t[0]*(a+e*d0),t[1]*(b+e*d0),p0),q(s[0]*(a+e*d0),s[1]*(b+e*d0),p0),q(s[0]*(a+e*d1),s[1]*(b+e*d1),p1),q(t[0]*(a+e*d1),t[1]*(b+e*d1),p1)])
class Repere:
    """petit repère tourné pour poser un meuble"""
    def __init__(s,g,x,y,z,r): s.g,s.o,s.c,s.s=g,(x,y,z),math.cos(r),math.sin(r)
    def p(s,V): V=np.asarray(V,dtype=float); return np.stack([s.o[0]+V[...,0]*s.c+V[...,2]*s.s,s.o[1]+V[...,1],s.o[2]-V[...,0]*s.s+V[...,2]*s.c],-1)
    def fin(s,k0):
        for m,l in geo[s.g].items():
            for i in range(k0.get(m,0),len(l)): V,N,uv=l[i]; W=s.p(V); l[i]=(W,None if N is None else s.p(N)-np.array(s.o),uv if uv is not None else auto_uv(V,m) )
def compte(g): return {m:len(l) for m,l in geo[g].items()}
def auto_uv(V,m):
    n=np.cross(V[0,-1]-V[0,0],V[-1,0]-V[0,0]) if V.shape[0]*V.shape[1]==4 else None; k=TX[m][1]
    if n is None:
        du=np.concatenate([np.zeros((V.shape[0],1)),np.cumsum(np.linalg.norm(np.diff(V,axis=1),axis=2),1)],1).max(0)[None,:]*np.ones((V.shape[0],1)); dv=np.concatenate([np.zeros((1,V.shape[1])),np.cumsum(np.linalg.norm(np.diff(V,axis=0),axis=2),0)],0).max(1)[:,None]*np.ones((1,V.shape[1])); return np.dstack([du,dv])/k
    ax=int(np.argmax(np.abs(n))); u,v=((V[...,0],-V[...,2]) if ax==1 else (V[...,2],V[...,1]) if ax==0 else (V[...,0],V[...,1])); return np.dstack([u,v])/k
def coussin(g,m,x0,y0,z0,x1,y1,z1,r=.06):
    """boîte rembourrée : bords arrondis"""
    n=10; a=np.linspace(0,2*math.pi,n*4+1); cx,cy,cz=(x0+x1)/2,(y0+y1)/2,(z0+z1)/2; hx,hy,hz=(x1-x0)/2,(y1-y0)/2,(z1-z0)/2; b=np.linspace(-math.pi/2,math.pi/2,9); q=lambda c,p:np.sign(c)*np.abs(c)**p
    X=cx+hx*q(np.sin(a),.28)[None,:]*q(np.cos(b),.28)[:,None]; Z=cz+hz*q(np.cos(a),.28)[None,:]*q(np.cos(b),.28)[:,None]; Y=cy+hy*q(np.sin(b),.35)[:,None]*np.ones(len(a)); V=np.dstack([X,Y,Z]); patch(g,m,V,normales(V,True))
def grp(y,x=0,z=0): return 1 if y<-.4 else 0
PONCT=[]
exec(open('tools/art/pieces.py').read())
MM={'verre':None,'grille':None,'rien':None}
for b in M['boxes']:
    m=b['m']; g=grp(b['y0'])
    if m in MM: continue
    x0,y0,z0,x1,y1,z1=[b[k] for k in('x0','y0','z0','x1','y1','z1')]
    if m=='colonne':
        x,z=(x0+x1)/2,(z0+z1)/2; colonne(g,x,z); continue
    if m=='comptoir':
        cube(g,m,x0+.05,y0,z0+.05,x1-.05,y1-.07,z1-.05,'d'); cube(g,'plateau',x0-.04,y1-.07,z0-.04,x1+.04,y1,z1+.04); cube(g,'laiton',x0+.03,y0,z0+.03,x1-.03,y0+.12,z1-.03,'du')
        continue
    if m=='cuir':
        cube(g,'bois' if 0 else 'comptoir',x0+.05,0,z0+.05,x1-.05,.16,z1-.05,'d')
        n=3
        for i in range(n): cube(g,m,x0+(x1-x0)*i/n+.012,.16,z0,x0+(x1-x0)*(i+1)/n-.012,.48,z1)
        continue
    if m=='laiton' and b['t']=='verre' and y1-y0>.9: balustrade(g,x0,y0,z0,x1,y1,z1); continue
    if m=='deco': continue
    cube(g,{'beton':'beton_mur'}.get(m,m),x0,y0,z0,x1,y1,z1,('d' if b['t']=='mur' and y0 in(0,-5) else '')+('u' if y1 in(4.6,4.3) and y0>=0 else ''))
    if m in('platre','boiserie') and b['t']=='mur' and y1-y0>2 and y0 in(0,4.6): plinthe(g,b)
for f in M['floors']:
    y=f['y']; quad(grp(y),f['m'],[(f['x0'],y,f['z0']),(f['x0'],y,f['z1']),(f['x1'],y,f['z1']),(f['x1'],y,f['z0'])])
    if y==4.6: quad(0,'plafond',[(f['x0'],4.32,f['z0']),(f['x1'],4.32,f['z0']),(f['x1'],4.32,f['z1']),(f['x0'],4.32,f['z1'])]); 
for f in M['ceils']:
    y=f['y']; g=grp(y); quad(g,f['m'],[(f['x0'],y,f['z0']),(f['x1'],y,f['z0']),(f['x1'],y,f['z1']),(f['x0'],y,f['z1'])])
cube(0,'pierre',-14,4.3,-1,14,4.6,-.9); cube(0,'marbre_mur',-14.2,4.25,-1.15,14.2,4.62,-.98)
# encadrements des portes
for d in M['doors']:
    if d['w']>5 or d['y']+d['h']>9: continue
    g=grp(d['y']); m='laiton' if g==0 and d['y']==0 and d['w']>2 else ('comptoir' if g==0 else 'noir'); t=d['th']/2+.035; w=.09
    for s in(-1,1):
        e=d['ce']+s*(d['w']/2+w/2-.03); a=(e-w/2,e+w/2)
        cube(g,m,*( (a[0],d['y'],d['c']-t,a[1],d['y']+d['h']+w,d['c']+t) if d['axis']=='x' else (d['c']-t,d['y'],a[0],d['c']+t,d['y']+d['h']+w,a[1]) ),'d')
    a=(d['ce']-d['w']/2-.05,d['ce']+d['w']/2+.05); cube(g,m,*((a[0],d['y']+d['h']-.03,d['c']-t,a[1],d['y']+d['h']+w,d['c']+t) if d['axis']=='x' else (d['c']-t,d['y']+d['h']-.03,a[0],d['c']+t,d['y']+d['h']+w,a[1])))
# escaliers
for r in M['ramps']:
    n=round(abs(r['y1']-r['y0'])/.18); up=r['y1']>r['y0']; g=grp(min(r['y0'],r['y1'])); lo=min(r['y0'],r['y1'])
    for i in range(n):
        a=i/n; b=(i+1)/n; xa=r['x0']+(r['x1']-r['x0'])*a; xb=r['x0']+(r['x1']-r['x0'])*b; h=r['y0']+(r['y1']-r['y0'])*((a if not up else b)); h=max(r['y0']+(r['y1']-r['y0'])*a,r['y0']+(r['y1']-r['y0'])*b)
        cube(g,'marbre_mur' if g==0 else 'granit',xa,max(lo,h-.4),r['z0'],xb,h-.0,r['z1'],'n s'); 
# meneaux de façade
for x0,x1 in[(-12.8,-8.2),(-7.2,-3.2),(3.2,7.2),(8.2,12.8)]:
    for x in np.linspace(x0,x1,4): cube(0,'laiton',x-.04,0,19.85,x+.04,5.6,20.15)
    for y in(.05,2.8,5.5): cube(0,'laiton',x0,y-.04,19.87,x1,y+.04,20.13)
# coffres : meubles ouverts devant (les portes sont des objets du jeu)
for c in M['coffres']:
    k=c['k']; w,h,d={'s':(1.42,2.2,1.0),'r':(2.1,2.25,1.0),'o':(1.7,2.35,1.15)}[k]; ca,sa=round(math.cos(c['r'])),round(math.sin(c['r']))
    def P(x,y,z): return (c['x']+x*ca+z*sa, c['y']+y, c['z']-x*sa+z*ca)
    def rcube(m,x0,y0,z0,x1,y1,z1,skip=''):
        a=P(x0,y0,z0); b=P(x1,y1,z1); cube(1,m,min(a[0],b[0]),min(a[1],b[1]),min(a[2],b[2]),max(a[0],b[0]),max(a[1],b[1]),max(a[2],b[2]),skip)
    W=w/2; D=d/2
    rcube('metal',-W,0,-D,-W+.13,h,D,'d'); rcube('metal',W-.13,0,-D,W,h,D,'d'); rcube('metal',-W+.13,h-.16,-D,W-.13,h,D); rcube('metal',-W+.13,0,-D,W-.13,.16,D,'d'); rcube('noir',-W+.13,.16,-D,W-.13,h-.16,-D+.08)
    for y in(.8,1.45): rcube('noir',-W+.13,y,-D+.08,W-.13,y+.03,D-.25)
    if k=='o': rcube('laiton',-W-.03,h,-D,W+.03,h+.06,D+.03)
# marquages du quai, tuyaux, porte ronde (huisserie), vitrine
for x in(8.2,11.4,13,16.2): cube(1,'jaune',x-.06,-4.995,-20,x+.06,-4.99,-13)
for z in(-20.5,): cube(1,'bande',8,-4.995,z-.05,16,-4.99,z+.05)
for y,z in((-1.2,-4.35),(-1.5,-4.4)): cube(1,'metal',-2,y-.07,z-.07,26,y+.07,z+.07)
for x in(6.3,9.7): cube(1,'metal',x-.06,-2.5,10,x+.06,-2.38,60)
# parvis et immeubles
for x0,z0,x1,z1,h in[(-60,58,-34,70,22),(-32,60,-12,72,28),(-10,62,14,74,19),(16,60,38,72,31),(40,58,60,70,24),(-60,20,-44,56,20),(44,20,60,56,23)]: immeuble(x0,z0,x1,z1,h)
cube(0,'pierre',-26,0,20.3,26,.12,24,'d'); cube(0,'pierre',-26,9,-22,26,9.9,20.6)
for x in range(-40,41,8): cube(0,'bande',x-1.5,.004,41.9,x+1.5,.008,42.1)
for z0,z1,x in((-44,-22,4),(-44,-22,20)): cube(1,'beton_mur',x-.2,-5,z0,x+.2,0,z1,'d')
cube(1,'beton_mur',4,-5,-44.4,20,0,-44,'d')
# lampes
for l in M['lamps']:
    g=grp(l['y']); y=l['y']; x,z,w,d=l['x'],l['z'],l['w']/2,l['d']/2
    cadre_lampe(g,x,y,z,w,d); quad(g,'lampe',[(x-w,y-.03,z-d),(x+w,y-.03,z-d),(x+w,y-.03,z+d),(x-w,y-.03,z+d)])
    if y>8:
        for k in(-1/3,1/3): cube(g,'laiton',x+w*k-.025,y-.10,z-d,x+w*k+.025,y-.03,z+d); cube(g,'laiton',x-w,y-.10,z+d*k-.025,x+w,y-.03,z+d*k+.025)
exec(open('tools/art/decor_riche.py').read())
B=lambda p:(p[0],-p[2],p[1])
def img(n): 
    i=bpy.data.images.load(os.path.abspath(f'assets/tex/{n}.webp'),check_existing=True); return i
mats={}
for k,v in TX.items():
    m=bpy.data.materials.new(k); m.use_nodes=True; bs=m.node_tree.nodes['Principled BSDF']; bs.inputs['Roughness'].default_value=1
    try: bs.inputs['Specular IOR Level'].default_value=0
    except: pass
    if v[0]:
        t=m.node_tree.nodes.new('ShaderNodeTexImage'); t.image=img(v[0]); uvn=m.node_tree.nodes.new('ShaderNodeUVMap'); uvn.uv_map='uv0'; m.node_tree.links.new(uvn.outputs[0],t.inputs[0]); m.node_tree.links.new(t.outputs[0],bs.inputs['Base Color'])
    else: bs.inputs['Base Color'].default_value=(*v[2],1)
    if k=='lampe': bs.inputs['Emission Color'].default_value=(1,.95,.88,1); bs.inputs['Emission Strength'].default_value=0
    mats[k]=m
objs=[]
for g in(0,1):
    vs=[];fs=[];mi=[];uv=[];no=[]; names=sorted(geo[g]); PA=[]
    for j,m in enumerate(names):
        for V,N,U in geo[g][m]:
            h,w=V.shape[0]-1,V.shape[1]-1; i0=len(vs); f0=len(fs); plat=N is None
            if U is None: U=auto_uv(V,m)
            vs+=[B(p) for p in V.reshape(-1,3)]
            for a in range(h):
                for b in range(w):
                    q=[(a,b),(a,b+1),(a+1,b+1),(a+1,b)]; fs.append(tuple(i0+y*(w+1)+x for y,x in q)); mi.append(j)
                    if plat: n=np.cross(V[a,b+1]-V[a,b],V[a+1,b+1]-V[a,b]); n=n if np.linalg.norm(n)>1e-9 else np.cross(V[a+1,b+1]-V[a,b],V[a+1,b]-V[a,b]); n=n/max(1e-9,np.linalg.norm(n)); no+=[B(n)]*4
                    else: no+=[B(N[y,x]) for y,x in q]
                    uv+=[tuple(U[y,x]) for y,x in q]
            PA.append((f0,h,w,np.linalg.norm(np.diff(V,axis=1),axis=2).sum(1).max(),np.linalg.norm(np.diff(V,axis=0),axis=2).sum(0).max(),m))
    me=bpy.data.meshes.new(f'g{g}'); me.from_pydata(vs,[],fs)
    for m in names: me.materials.append(mats[m])
    me.polygons.foreach_set('material_index',mi); u0=me.uv_layers.new(name='uv0'); u0.data.foreach_set('uv',np.array(uv,dtype=np.float32).ravel()); me.uv_layers.new(name='lm')
    me.polygons.foreach_set('use_smooth',[True]*len(fs)); me.normals_split_custom_set([tuple(float(c) for c in n) for n in no])
    o=bpy.data.objects.new(f'g{g}',me); sc.collection.objects.link(o); o['x']=1; objs.append(o); o_PA=globals().setdefault('PAT',{}); o_PA[g]=PA; print('groupe',g,len(PA),'morceaux',len(fs),'faces')
# meubles invisibles qui font de l'ombre
sv=[];sf=[]
for b in M['boxes']:
    if b['m']=='rien' and b['t']!='coffre':
        e=.12; x0,x1,z0,z1=b['x0']+e,b['x1']-e,b['z0']+e,b['z1']-e; y0,y1=b['y0']+(.1 if b['t']=='fourgon' else .02),b['y1']; i=len(sv); sv+=[B(p) for p in[(x0,y0,z0),(x1,y0,z0),(x1,y0,z1),(x0,y0,z1),(x0,y1,z0),(x1,y1,z0),(x1,y1,z1),(x0,y1,z1)]]; sf+=[tuple(i+k for k in f) for f in[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)]]
me=bpy.data.meshes.new('ombres'); me.from_pydata(sv,[],sf); om=bpy.data.objects.new('ombres',me); sc.collection.objects.link(om)
# UV de lumière : chaque morceau = un rectangle à sa taille réelle, rangés par étagères
DENS={'immeuble':.16,'asphalte':.25,'lampe':.06,'globe':.3,'pierre':.6,'plafond':.45,'beton_plafond':.5,'brique':.6,'zinc':.2,'bande':.3,'livres':.7,'platre':.8,'eau':.4}
def pack(g,SZ):
    P=[]
    for i,(f0,h,w,a,b,m) in enumerate(PAT[g]): k=DENS.get(m,1); P.append((a*k,b*k,i,w,h))
    def tryp(d):
        R=[]
        for a,b,i,w,h in P: x,y=max(2,round(a*d),min(w,round(a*d*3)+1))+2,max(2,round(b*d),min(h,round(b*d*3)+1))+2; R.append((x,y,i,0) if y<=x else (y,x,i,1))
        R.sort(key=lambda r:(-r[1],-r[0])); y=0; out={}; sh=[]
        for a,b,i,rot in R:
            if a>SZ: return None
            for s in sh[-12:]:
                if s[0]+a<=SZ and b<=s[2]: out[i]=(s[0],s[1],a,b,rot); s[0]+=a; break
            else:
                if y+b>SZ: return None
                sh.append([a,y,b]); out[i]=(0,y,a,b,rot); y+=b
        return out
    lo,hi=2,200
    for _ in range(12):
        mid=(lo+hi)/2; r=tryp(mid)
        if r: lo=mid; best=r
        else: hi=mid
    L=np.zeros((len(objs[g].data.loops),2),dtype=np.float32)
    for i,(f0,h,w,_,_,_) in enumerate(PAT[g]):
        x,y,a,b,rot=best[i]; x0,x1,y0,y1=(x+1.)/SZ,(x+a-1.)/SZ,(y+1.)/SZ,(y+b-1.)/SZ
        if h*w==1: S=np.array([[0.,1.]]); T=np.array([[0.],[1.]])
        else: S=np.linspace(0,1,w+1)[None,:]; T=np.linspace(0,1,h+1)[:,None]
        S=S*np.ones((h+1,1)); T=T*np.ones((1,w+1))
        X,Y=(x0+(x1-x0)*S,y0+(y1-y0)*T) if not rot else (x0+(x1-x0)*T,y0+(y1-y0)*S); G=np.dstack([X,Y]); k=f0*4
        for r in range(h):
            for c in range(w): L[k:k+4]=(G[r,c],G[r,c+1],G[r+1,c+1],G[r+1,c]); k+=4
    objs[g].data.uv_layers['lm'].data.foreach_set('uv',L.ravel()); print('g',g,'texels/m',round(lo,1),flush=True)
TAILLE=[SZ*2,SZ]
for g in(0,1): pack(g,TAILLE[g])
if SPP==0: ONLY=[]
sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=SPP; sc.cycles.max_bounces=7; sc.cycles.diffuse_bounces=6; sc.cycles.sample_clamp_indirect=6; sc.cycles.use_adaptive_sampling=False
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.36,.48,.78,1); w.node_tree.nodes['Background'].inputs[1].default_value=1.1
s=bpy.data.lights.new('sol','SUN'); s.energy=9; s.color=(1,.70,.42); s.angle=.02; so=bpy.data.objects.new('sol',s); sc.collection.objects.link(so); so.rotation_euler=Vector((.42,.80,-.46)).to_track_quat('-Z','Y').to_euler()
for l in M['lamps']:
    a=bpy.data.lights.new('l','AREA'); a.shape='RECTANGLE'; a.size=l['w']; a.size_y=l['d']; a.energy=l['e']*(3.8 if l['y']<-.4 else 2.4 if l['y']<8 else 2.8); a.color=l['c']; a.spread=math.pi*.95; ob=bpy.data.objects.new('l',a); ob.location=(l['x'],-l['z'],l['y']-.05); sc.collection.objects.link(ob)
for x,y,z,e,c,r in PONCT:
    a=bpy.data.lights.new('p','POINT'); a.energy=e; a.color=c; a.shadow_soft_size=r; ob=bpy.data.objects.new('p',a); ob.location=(x,-z,y); sc.collection.objects.link(ob)
from scipy.ndimage import median_filter
def debruite(a):
    # débruiteur d'Intel (celui de Blender) sur l'image de lumière
    try:
        s=bpy.data.scenes.new('d'); h,w=a.shape[:2]; im=bpy.data.images.new('d',w,h,float_buffer=True,alpha=False); im.colorspace_settings.name='Non-Color' if 'Non-Color' in [] else im.colorspace_settings.name; b=np.ones((h,w,4),np.float32); b[...,:3]=a[::-1]; im.pixels.foreach_set(b.ravel()); im.update()
        t=bpy.data.node_groups.new('c','CompositorNodeTree'); s.compositing_node_group=t; t.interface.new_socket('Image',in_out='OUTPUT',socket_type='NodeSocketColor'); i=t.nodes.new('CompositorNodeImage'); i.image=im; d=t.nodes.new('CompositorNodeDenoise'); o=t.nodes.new('NodeGroupOutput'); t.links.new(i.outputs[0],d.inputs[0]); t.links.new(d.outputs[0],o.inputs[0])
        s.render.resolution_x=w; s.render.resolution_y=h; s.render.resolution_percentage=100; s.render.engine='BLENDER_WORKBENCH' if 0 else 'CYCLES'; s.cycles.samples=1; s.render.image_settings.file_format='OPEN_EXR'; s.render.filepath='/tmp/deb.exr'; cd=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cd); s.collection.objects.link(co); s.camera=co
        bpy.ops.render.render(write_still=True,scene='d'); r=bpy.data.images.load('/tmp/deb.exr',check_existing=False); q=np.empty(w*h*4,np.float32); r.pixels.foreach_get(q); bpy.data.scenes.remove(s); return q.reshape(h,w,4)[::-1,:,:3].copy()
    except Exception as e: print('débruitage impossible',e); return a
for g in ONLY:
    SZ=TAILLE[g]
    o=objs[g]; im=bpy.data.images.new(f'lum{g}',SZ,SZ,float_buffer=True)
    for m in o.data.materials:
        n=m.node_tree.nodes.new('ShaderNodeTexImage'); n.image=im; m.node_tree.nodes.active=n; n.select=True
        u=m.node_tree.nodes.new('ShaderNodeUVMap'); u.uv_map='lm'; m.node_tree.links.new(u.outputs[0],n.inputs[0])
    for x in bpy.data.objects: x.select_set(False)
    o.select_set(True); bpy.context.view_layer.objects.active=o; o.data.uv_layers.active=o.data.uv_layers['lm']
    sc.render.bake.use_pass_direct=True; sc.render.bake.use_pass_indirect=True; sc.render.bake.use_pass_color=False; sc.render.bake.margin=2; sc.render.bake.margin_type='EXTEND'
    bpy.ops.object.bake(type='DIFFUSE',margin=2)
    lire=lambda:(lambda a:(im.pixels.foreach_get(a),a.reshape(SZ,SZ,4)[::-1,:,:3].copy())[1])(np.empty(SZ*SZ*4,dtype=np.float32))
    a=lire()
    # le soleil direct est retiré : le jeu le calcule en vrai (ombres des personnages, rayons), seuls ses rebonds restent
    cach=[x for x in bpy.data.objects if x.type=='LIGHT' and x.name!='sol']; bg=w.node_tree.nodes['Background'].inputs[1]; b0=bg.default_value
    for x in cach: x.hide_render=True
    bg.default_value=0; sc.render.bake.use_pass_indirect=False; sc.cycles.samples=16; bpy.ops.object.bake(type='DIFFUSE',margin=2); a=np.maximum(0,a-lire()); bg.default_value=b0; sc.cycles.samples=SPP
    for x in cach: x.hide_render=False
    np.save(f'/tmp/brut{g}.npy',a.astype(np.float16)); lum=a.mean(2); ml=median_filter(lum,3); bad=(lum>ml*2.5+.05); a[bad]=np.dstack([median_filter(a[...,i],3) for i in range(3)])[bad]; a=np.maximum(0,debruite(a))
    print('lum',g,'moy',a.mean(),'max',a.max(),'p50',np.median(a),'p95',np.percentile(a,95))
    np.save(f'/tmp/lum{g}.npy',a.astype(np.float16)); e=np.clip(a/K,0,1)**(1/2.2); Image.fromarray(np.uint8(e*255+.5)).save(f'{O}lum{g}.webp',quality=92)
    for m in o.data.materials:
        for n in [n for n in m.node_tree.nodes if n.type=='TEX_IMAGE' and n.image==im]: m.node_tree.nodes.remove(n)
for m in list(mats.values()):
    for n in [n for n in m.node_tree.nodes if n.type in('TEX_IMAGE','UVMAP')]: m.node_tree.nodes.remove(n)
for x in list(bpy.data.objects): x.select_set(x in objs)
for o in objs: o.data.uv_layers.active=o.data.uv_layers['uv0']; o.data.uv_layers['uv0'].active_render=True
bpy.ops.export_scene.gltf(filepath=O+'banque.glb',use_selection=True,export_lights=False,export_animations=False,export_yup=True)
print(os.path.getsize(O+'banque.glb')>>10,'Ko')
