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
TX={'marbre':('marbre',2),'moquette':('moquette',1.5),'tapis':('tapis',1.6),'technique':('granit',2),'beton':('beton',4),'granit':('granit',2),'granit_mur':('granit',2),'coffre_sol':('coffre_sol',2),
 'pierre':('pierre',2),'platre':('platre',4),'boiserie':('boiserie',1.1),'comptoir':('bois',1.6),'plateau':('marbre_noir',2.5),'colonne':('marbre_mur',3),'cuir':('cuir',1),'metal':('blinde',2),'blinde':('blinde',2),
 'laiton':(None,1,(.55,.37,.13)),'plafond':('plafond',3),'plafond_hall':('plafond',3),'beton_plafond':('beton',4),'beton_mur':('beton',4),'brique':('brique',2.2),'asphalte':('asphalte',4),'marbre_mur':('marbre_mur',3),
 'immeuble':('immeuble',18),'lampe':(None,1,(1,1,1)),'noir':(None,1,(.03,.03,.035)),'bande':(None,1,(.75,.72,.66)),'jaune':(None,1,(.8,.5,.04)),'bleu':(None,1,(.02,.035,.11)),'rideau':('rideau',2)}
geo=[{},{}]                      # groupe -> matière -> liste de faces [(4 points, normale)]
def quad(g,m,pts,uv=None): geo[g].setdefault(m,[]).append((pts,uv))
def cube(g,m,x0,y0,z0,x1,y1,z1,skip=''):
    F={'d':[(x0,y0,z1),(x0,y0,z0),(x1,y0,z0),(x1,y0,z1)],'u':[(x0,y1,z0),(x0,y1,z1),(x1,y1,z1),(x1,y1,z0)],'n':[(x1,y0,z0),(x0,y0,z0),(x0,y1,z0),(x1,y1,z0)],
       's':[(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)],'w':[(x0,y0,z0),(x0,y0,z1),(x0,y1,z1),(x0,y1,z0)],'e':[(x1,y0,z1),(x1,y0,z0),(x1,y1,z0),(x1,y1,z1)]}
    for k,p in F.items():
        if k not in skip: quad(g,m,p)
def cyl(g,m,x,z,r0,r1,y0,y1,n=20,flute=0):
    for i in range(n):
        a,b=2*math.pi*i/n,2*math.pi*(i+1)/n; ra=r0*(1-flute*(i%2)); rb=r0*(1-flute*((i+1)%2)); k=r1/r0
        quad(g,m,[(x+ra*math.sin(a),y0,z+ra*math.cos(a)),(x+rb*math.sin(b),y0,z+rb*math.cos(b)),(x+rb*k*math.sin(b),y1,z+rb*k*math.cos(b)),(x+ra*k*math.sin(a),y1,z+ra*k*math.cos(a))])
def grp(y,x=0,z=0): return 1 if y<-.4 else 0
MM={'verre':None,'grille':None,'rien':None}
for b in M['boxes']:
    m=b['m']; g=grp(b['y0'])
    if m in MM: continue
    x0,y0,z0,x1,y1,z1=[b[k] for k in('x0','y0','z0','x1','y1','z1')]
    if m=='colonne':
        x,z=(x0+x1)/2,(z0+z1)/2; cube(g,'plateau',x-.62,0,z-.62,x+.62,.34,z+.62,'d'); cyl(g,'laiton',x,z,.56,.5,.34,.5); cyl(g,'colonne',x,z,.47,.41,.5,8.05,24,.05); cyl(g,'laiton',x,z,.43,.6,8.05,8.4); cube(g,'colonne',x-.68,8.4,z-.68,x+.68,9,z+.68,'u'); continue
    if m=='comptoir':
        cube(g,m,x0+.05,y0,z0+.05,x1-.05,y1-.07,z1-.05,'d'); cube(g,'plateau',x0-.04,y1-.07,z0-.04,x1+.04,y1,z1+.04); cube(g,'laiton',x0+.03,y0,z0+.03,x1-.03,y0+.12,z1-.03,'du')
        continue
    if m=='cuir':
        cube(g,'bois' if 0 else 'comptoir',x0+.05,0,z0+.05,x1-.05,.16,z1-.05,'d')
        n=3
        for i in range(n): cube(g,m,x0+(x1-x0)*i/n+.012,.16,z0,x0+(x1-x0)*(i+1)/n-.012,.48,z1)
        continue
    cube(g,{'beton':'beton_mur'}.get(m,m),x0,y0,z0,x1,y1,z1,'d' if b['t']=='mur' and y0 in(0,-5) else '')
for f in M['floors']:
    y=f['y']; quad(grp(y),f['m'],[(f['x0'],y,f['z0']),(f['x0'],y,f['z1']),(f['x1'],y,f['z1']),(f['x1'],y,f['z0'])])
    if y==4.6: quad(0,'plafond',[(f['x0'],4.32,f['z0']),(f['x1'],4.32,f['z0']),(f['x1'],4.32,f['z1']),(f['x0'],4.32,f['z1'])]); 
for f in M['ceils']:
    y=f['y']; g=grp(y); quad(g,f['m'],[(f['x0'],y,f['z0']),(f['x1'],y,f['z0']),(f['x1'],y,f['z1']),(f['x0'],y,f['z1'])])
cube(0,'pierre',-14,4.3,-1,14,4.6,-.9); cube(0,'marbre_mur',-14.2,4.25,-1.15,14.2,4.62,-.98)
# plafond à caissons du hall, corniches, plinthes, bandeau de laiton, emblème
for x in range(-14,15,4): cube(0,'plafond_hall',x-.18,8.45,-4,x+.18,9,20,'u')
for z in range(-4,21,4): cube(0,'plafond_hall',-14,8.45,z-.18,14,9,z+.18,'u')
for s in(-1,1):
    X=13.85*s; cube(0,'marbre_mur',X-.1,8.1,-4,X+.1,8.5,20); 
    for a,b in [(-1,1),(3.6,10.9),(13.1,20)] if s<0 else [(-1,1),(3.6,11.25),(12.75,20)]:
        cube(0,'boiserie',X-.05,0,a,X+.05,1.15,b,'d'); cube(0,'laiton',X-.07,1.15,a,X+.07,1.21,b)
cube(0,'laiton',-9,4.62,-.88,9,4.66,-.86)
cyl(0,'plateau',0,9,2.0,2.0,0,.16,40); quad(0,'plateau',[(-1.4,.16,7.6),(-1.4,.16,10.4),(1.4,.16,10.4),(1.4,.16,7.6)])
for r,y0,y1,m in[(.5,.75,.95,'laiton'),(.42,.95,1.1,'plateau')]: cyl(0,m,0,9,r,r*.85,y0,y1)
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
for a in range(24):
    t0,t1=2*math.pi*a/24,2*math.pi*(a+1)/24
    for r0,r1,x in((1.72,2.05,-3.5),):
        q=lambda r,t:(x,-3.28+r*math.sin(t),5+r*math.cos(t))
        if max(q(r1,t0)[1],q(r1,t1)[1])>-.7 or min(q(r0,t0)[1],q(r0,t1)[1])<-4.98: continue
        quad(1,'laiton',[q(r1,t0),q(r1,t1),q(r0,t1),q(r0,t0)])
# parvis et immeubles
for x0,z0,x1,z1,h in[(-60,58,-34,70,22),(-32,60,-12,72,28),(-10,62,14,74,19),(16,60,38,72,31),(40,58,60,70,24),(-60,20,-44,56,20),(44,20,60,56,23)]: cube(0,'immeuble',x0,0,z0,x1,h,z1,'d')
cube(0,'pierre',-26,0,20.3,26,.12,24,'d'); cube(0,'pierre',-26,9,-22,26,9.9,20.6)
for x in(-24,-15.5,-3,3,15.5,24): cube(0,'pierre',x-.5,0,20.2,x+.5,9,20.8,'d')
for x in range(-40,41,8): cube(0,'bande',x-1.5,.004,41.9,x+1.5,.008,42.1)
for z0,z1,x in((-44,-22,4),(-44,-22,20)): cube(1,'beton_mur',x-.2,-5,z0,x+.2,0,z1,'d')
cube(1,'beton_mur',4,-5,-44.4,20,0,-44,'d')
# lampes
for l in M['lamps']:
    g=grp(l['y']); y=l['y']; x,z,w,d=l['x'],l['z'],l['w']/2,l['d']/2
    cube(g,'laiton' if g==0 and y>8 else 'noir',x-w-.05,y-.02,z-d-.05,x+w+.05,y+.05,z+d+.05); quad(g,'lampe',[(x-w,y-.03,z-d),(x+w,y-.03,z-d),(x+w,y-.03,z+d),(x-w,y-.03,z+d)])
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
    vs=[];fs=[];mi=[];uv=[]; names=sorted(geo[g])
    for j,m in enumerate(names):
        s=TX[m][1]
        for pts,_ in geo[g][m]:
            a,b,c=[Vector(p) for p in pts[:3]]; n=(b-a).cross(c-a); ax=max(range(3),key=lambda i:abs(n[i]))
            i=len(vs); vs+= [B(p) for p in pts]; fs.append((i,i+1,i+2,i+3)); mi.append(j)
            for p in pts:
                u=(p[0],-p[2]) if ax==1 else (p[2],p[1]) if ax==0 else (p[0],p[1])
                oy={4.6:4.6,-5:-5}.get(0,0); uv.append(((u[0])/s,(u[1]-(0 if ax==1 else (-5 if g else 0)))/s))
    me=bpy.data.meshes.new(f'g{g}'); me.from_pydata(vs,[],fs); 
    for m in names: me.materials.append(mats[m])
    me.polygons.foreach_set('material_index',mi); u0=me.uv_layers.new(name='uv0'); u0.data.foreach_set('uv',np.array(uv,dtype=np.float32).ravel()); me.uv_layers.new(name='lm')
    o=bpy.data.objects.new(f'g{g}',me); sc.collection.objects.link(o); objs.append(o); print('groupe',g,len(fs),'faces')
# meubles invisibles qui font de l'ombre
sv=[];sf=[]
for b in M['boxes']:
    if b['m']=='rien' and b['t']!='coffre':
        e=.12; x0,x1,z0,z1=b['x0']+e,b['x1']-e,b['z0']+e,b['z1']-e; y0,y1=b['y0']+(.1 if b['t']=='fourgon' else .02),b['y1']; i=len(sv); sv+=[B(p) for p in[(x0,y0,z0),(x1,y0,z0),(x1,y0,z1),(x0,y0,z1),(x0,y1,z0),(x1,y1,z0),(x1,y1,z1),(x0,y1,z1)]]; sf+=[tuple(i+k for k in f) for f in[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)]]
me=bpy.data.meshes.new('ombres'); me.from_pydata(sv,[],sf); om=bpy.data.objects.new('ombres',me); sc.collection.objects.link(om)
# UV de lumière : chaque face = un rectangle à sa taille réelle, rangés par étagères
def pack(o):
    me=o.data; P=[];
    for p in me.polygons:
        v=[me.vertices[i].co for i in p.vertices]; w=((v[1]-v[0]).length+(v[2]-v[3]).length)/2; h=((v[3]-v[0]).length+(v[2]-v[1]).length)/2; k=.35 if me.materials[p.material_index].name in('immeuble','asphalte') else (.12 if me.materials[p.material_index].name=='lampe' else 1); k*=.5 if max(w,h)>20 and me.materials[p.material_index].name=='pierre' else 1; P.append([w*k,h*k,p.index])
    lo,hi=2,200
    def tryp(d):
        R=[]
        for w,h,i in P: a,b=max(2,round(w*d))+2,max(2,round(h*d))+2; R.append((a,b,i,0) if b<=a else (b,a,i,1))
        R.sort(key=lambda r:(-r[1],-r[0])); x=y=0; sh=0; out={}
        shelves=[]
        for a,b,i,rot in R:
            if a>SZ: return None
            for s in shelves:
                if s[0]+a<=SZ and b<=s[2]: out[i]=(s[0],s[1],a,b,rot); s[0]+=a; break
            else:
                if y+b>SZ: return None
                shelves.append([a,y,b]); out[i]=(0,y,a,b,rot); y+=b
        return out
    for _ in range(14):
        mid=(lo+hi)/2; r=tryp(mid)
        if r: lo=mid; best=r
        else: hi=mid
    L=me.uv_layers['lm'].data
    for p in me.polygons:
        x,y,a,b,rot=best[p.index]; x0,x1,y0,y1=(x+1.)/SZ,(x+a-1.)/SZ,(y+1.)/SZ,(y+b-1.)/SZ
        c=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)] if not rot else [(x0,y0),(x0,y1),(x1,y1),(x1,y0)]
        for l,q in zip(p.loop_indices,c): L[l].uv=q
    print(o.name,'texels/m',round(lo,1))
for o in objs: pack(o)
sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=SPP; sc.cycles.max_bounces=7; sc.cycles.diffuse_bounces=6; sc.cycles.sample_clamp_indirect=6; sc.cycles.use_adaptive_sampling=False
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.36,.48,.78,1); w.node_tree.nodes['Background'].inputs[1].default_value=1.1
s=bpy.data.lights.new('sol','SUN'); s.energy=9; s.color=(1,.70,.42); s.angle=.02; so=bpy.data.objects.new('sol',s); sc.collection.objects.link(so); so.rotation_euler=Vector((.42,.80,-.46)).to_track_quat('-Z','Y').to_euler()
for l in M['lamps']:
    a=bpy.data.lights.new('l','AREA'); a.shape='RECTANGLE'; a.size=l['w']; a.size_y=l['d']; a.energy=l['e']*(2.2 if l['y']<8 else 2.8); a.color=l['c']; a.spread=math.pi*.95; ob=bpy.data.objects.new('l',a); ob.location=(l['x'],-l['z'],l['y']-.05); sc.collection.objects.link(ob)
from scipy.ndimage import median_filter
for g in ONLY:
    o=objs[g]; im=bpy.data.images.new(f'lum{g}',SZ,SZ,float_buffer=True)
    for m in o.data.materials:
        n=m.node_tree.nodes.new('ShaderNodeTexImage'); n.image=im; m.node_tree.nodes.active=n; n.select=True
        u=m.node_tree.nodes.new('ShaderNodeUVMap'); u.uv_map='lm'; m.node_tree.links.new(u.outputs[0],n.inputs[0])
    for x in bpy.data.objects: x.select_set(False)
    o.select_set(True); bpy.context.view_layer.objects.active=o; o.data.uv_layers.active=o.data.uv_layers['lm']
    sc.render.bake.use_pass_direct=True; sc.render.bake.use_pass_indirect=True; sc.render.bake.use_pass_color=False; sc.render.bake.margin=2; sc.render.bake.margin_type='EXTEND'
    bpy.ops.object.bake(type='DIFFUSE',margin=2)
    a=np.empty(SZ*SZ*4,dtype=np.float32); im.pixels.foreach_get(a); a=a.reshape(SZ,SZ,4)[::-1,:,:3]
    md=np.dstack([median_filter(a[...,i],3) for i in range(3)]); lum=a.mean(2); ml=md.mean(2); bad=(lum>ml*1.6+.02)|(lum<ml*.5); a=np.where(bad[...,None],md,a*.4+md*.6)
    print('lum',g,'moy',a.mean(),'max',a.max(),'p50',np.median(a),'p95',np.percentile(a,95))
    np.save(f'/tmp/lum{g}.npy',a.astype(np.float16)); e=np.clip(a/K,0,1)**(1/2.2); Image.fromarray(np.uint8(e*255+.5)).save(f'{O}lum{g}.webp',quality=90)
    for m in o.data.materials:
        for n in [n for n in m.node_tree.nodes if n.type=='TEX_IMAGE' and n.image==im]: m.node_tree.nodes.remove(n)
for m in list(mats.values()):
    for n in [n for n in m.node_tree.nodes if n.type in('TEX_IMAGE','UVMAP')]: m.node_tree.nodes.remove(n)
for x in list(bpy.data.objects): x.select_set(x in objs)
for o in objs: o.data.uv_layers.active=o.data.uv_layers['uv0']; o.data.uv_layers['uv0'].active_render=True
bpy.ops.export_scene.gltf(filepath=O+'banque.glb',use_selection=True,export_lights=False,export_animations=False,export_yup=True)
print(os.path.getsize(O+'banque.glb')>>10,'Ko')
