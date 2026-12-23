# Objets du braquage modélisés ici (dimensions en mètres) + armes posées tirées des packs (CC BY) -> assets/decor/objets.glb
import bpy,bmesh,math,sys,os,random
from mathutils import Vector,Matrix
Z=sys.argv[1]
bpy.ops.wm.read_factory_settings(use_empty=True); col=bpy.context.scene.collection
def mat(n,c,r=.5,m=0.,e=0):
    x=bpy.data.materials.new(n); x.use_nodes=True; b=x.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=r; b.inputs['Metallic'].default_value=m
    if e: b.inputs['Emission Color'].default_value=(*c,1); b.inputs['Emission Strength'].default_value=e
    return x
A={k:mat(k,*v) for k,v in {'acier':((.42,.44,.47),.32,1.),'acier_sombre':((.10,.105,.12),.42,.9),'laiton':((.72,.48,.16),.25,1.),'or':((1,.66,.17),.2,1.),'jaune':((.85,.47,.02),.45,0.),'noir':((.018,.018,.02),.6,0.),
 'toile':((.035,.037,.045),.92,0.),'sangle':((.13,.11,.07),.85,0.),'billet':((.33,.47,.36),.8,0.),'bande':((.86,.80,.62),.7,0.),'porcelaine':((.86,.83,.77),.12,0.),'dorure':((.85,.56,.16),.24,1.),'fente':((.008,.008,.01),.9,0.),
 'peinture':((.028,.04,.075),.3,.25),'vitre':((.02,.025,.03),.05,.6),'pneu':((.02,.02,.02),.85,0.),'rouge':((.7,.03,.02),.35,0.,1.5),'vert':((.05,.8,.2),.4,0.,2.),'phare':((1,.93,.8),.2,0.,1.),'bois':((.30,.18,.09),.75,0.),'ecran':((.10,.45,.75),.2,0.,1.2),'chaud':((1,.32,.05),.4,0.,3.),'cuir_vert':((.02,.075,.045),.6,0.),'gris':((.45,.46,.47),.55,.2)}.items()}
cur=[]
def add(bm,m,loc=(0,0,0),rot=(0,0,0),bev=0,seg=2,smooth=True):
    me=bpy.data.meshes.new('m'); 
    if bev: bmesh.ops.bevel(bm,geom=bm.edges[:],offset=bev,segments=seg,affect='EDGES',profile=.6)
    bm.to_mesh(me); bm.free(); me.materials.append(A[m]); o=bpy.data.objects.new('p',me); o.location=loc; o.rotation_euler=rot; col.objects.link(o); cur.append(o)
    if smooth:
        for p in me.polygons: p.use_smooth=True
    return o
def cu(m,sx,sy,sz,x=0,y=0,z=0,bev=.01,rot=(0,0,0)):      # x droite, y profondeur, z haut (Blender)
    b=bmesh.new(); bmesh.ops.create_cube(b,size=1); bmesh.ops.scale(b,vec=(sx,sy,sz),verts=b.verts); return add(b,m,(x,y,z),rot,min(bev,min(sx,sy,sz)*.45))
def cy(m,r,h,x=0,y=0,z=0,ax='z',n=20,r2=None,bev=0):
    b=bmesh.new(); bmesh.ops.create_cone(b,cap_ends=True,segments=n,radius1=r,radius2=r if r2 is None else r2,depth=h); R={'z':(0,0,0),'x':(0,math.pi/2,0),'y':(math.pi/2,0,0)}[ax]; return add(b,m,(x,y,z),R,bev)
def tor(m,R,r,x=0,y=0,z=0,ax='z',n=24,k=8):
    b=bmesh.new(); vs=[[b.verts.new(((R+r*math.cos(2*math.pi*j/k))*math.cos(2*math.pi*i/n),(R+r*math.cos(2*math.pi*j/k))*math.sin(2*math.pi*i/n),r*math.sin(2*math.pi*j/k))) for j in range(k)] for i in range(n)]
    for i in range(n):
        for j in range(k): b.faces.new((vs[i][j],vs[(i+1)%n][j],vs[(i+1)%n][(j+1)%k],vs[i][(j+1)%k]))
    return add(b,m,(x,y,z),{'z':(0,0,0),'x':(0,math.pi/2,0),'y':(math.pi/2,0,0)}[ax])
def done(name):
    global cur
    for o in bpy.data.objects: o.select_set(False)
    for o in cur: o.select_set(True)
    bpy.context.view_layer.objects.active=cur[0]; bpy.ops.object.transform_apply(location=True,rotation=True,scale=True); bpy.ops.object.join(); o=bpy.context.object; o.name=name; o.data.name=name
    bpy.ops.object.origin_set(type='ORIGIN_CURSOR'); 
    try: bpy.ops.object.shade_auto_smooth(angle=math.radians(38))
    except Exception: pass
    cur=[]; return o
# avant = -y Blender = +z du jeu
# ── perceuse thermique : châssis à ventouses magnétiques, moteur, lance ; le foret part vers +y (le coffre)
for x in(-.24,.24):
    cu('acier_sombre',.09,.62,.07,x,0,.06,.015); cy('acier',.035,1.15,x,.12,.62); cy('noir',.07,.05,x,.27,.05); cy('noir',.07,.05,x,-.26,.05)
cu('acier',.62,.1,.07,0,.12,1.17,.015); cu('acier',.56,.09,.06,0,.12,.35,.01)
cu('jaune',.34,.46,.30,0,-.04,.92,.045); cu('noir',.28,.06,.22,0,-.29,.92,.02); cu('ecran',.15,.012,.08,-.04,-.323,.965,.002); cy('rouge',.022,.02,.09,-.325,.99,'y'); cy('vert',.018,.02,.09,-.325,.93,'y')
for i in range(6): cu('noir',.36,.018,.20,0,-.19+i*.05,.93,.004)
cy('acier_sombre',.095,.16,0,.26,.92,'y',24); cy('acier',.07,.12,0,.38,.92,'y',24); cu('acier',.16,.05,.05,.24,-.02,1.0,.01); cu('acier',.16,.05,.05,-.24,-.02,1.0,.01)
for s in(-1,1): cy('noir',.018,.30,s*.22,-.22,1.06,'y',10)
cy('jaune',.075,.42,-.40,-.05,.30,'z',18,bev=.015); cy('acier',.03,.06,-.40,-.05,.54,'z',12); tor('noir',.16,.016,-.27,-.05,.62,'y',20,6)
done('perceuse')
cy('acier',.032,.34,0,.17,0,'y',16); cy('acier_sombre',.05,.05,0,.02,0,'y',16); cy('chaud',.03,.05,0,.355,0,'y',14,.012)
for i in range(5): tor('acier_sombre',.032,.008,0,.06+i*.055,0,'y',14,5)
done('foret')
# ── portes de coffres (charnière à gauche : x=0), façade vers -y
def porte(n,w,h,t,m,roue,trim):
    cu(m,w,t,h,w/2,0,h/2,.018); cu('acier_sombre',w-.16,.02,h-.16,w/2,-t/2-.004,h/2,.008); cu(m,w-.22,.03,h-.22,w/2,-t/2-.012,h/2,.012)
    for z in(.22,h-.22): cy(trim,.035,.16,.02,-t/2,z,'z',12)
    for k in range(4 if h>1.8 else 2): 
        for s in(.13,w-.13): cy(trim,.02,.02,s,-t/2-.03,.2+k*(h-.4)/3,'y',10)
    X=w*.60; Zr=h*.52
    if roue: tor(trim,.17,.018,X,-t/2-.10,Zr,'y',28,8); [cy(trim,.012,.33,X,-t/2-.10,Zr,'y',8).__setattr__('rotation_euler',(0,a,0)) for a in(0,math.pi/3,2*math.pi/3)]; cy(trim,.045,.12,X,-t/2-.06,Zr,'y',16)
    else: cy(trim,.06,.05,X,-t/2-.04,Zr,'y',20); cu(trim,.05,.03,.18,X-.2,-t/2-.05,Zr,.01)
    cu('noir',.12,.02,.17,X,-t/2-.03,Zr+.34,.006); cu('ecran',.09,.01,.03,X,-t/2-.042,Zr+.39,.002)
    for k in range(3): cy('acier',.022,.09,w+.02,0,h*(.25+.25*k),'x',10)
    done(n)
porte('porte_s',1.16,1.86,.10,'gris',False,'acier'); porte('porte_r',1.84,1.92,.16,'acier_sombre',True,'acier'); porte('porte_o',1.44,2.0,.22,'acier_sombre',True,'or')
# ── porte ronde de la chambre forte : centre à l'origine, épaisseur 0,55 ; façade vers -y
cy('acier',1.62,.34,0,.05,0,'y',56,bev=.03); cy('acier_sombre',1.45,.24,0,.27,0,'y',56,1.38); cy('acier_sombre',1.40,.05,0,-.14,0,'y',56); cy('acier',1.12,.07,0,-.17,0,'y',48,bev=.015); tor('laiton',1.27,.045,0,-.16,0,'y',56,8)
for i in range(16):
    a=i*math.pi/8; cy('laiton',.055,.05,1.54*math.cos(a),-.13,1.54*math.sin(a),'y',12); o=cy('acier',.075,.42,0,0,0,'z',14); o.location=(1.52*math.cos(a+.2),.27,1.52*math.sin(a+.2)); o.rotation_euler=(0,math.pi/2-(a+.2),0)
tor('laiton',.46,.035,0,-.40,0,'y',40,10); cy('laiton',.12,.28,0,-.30,0,'y',24,bev=.02)
for i in range(3): o=cy('laiton',.022,.92,0,-.40,0,'z',10); o.rotation_euler=(0,i*math.pi/3,0)
for i in range(8): a=i*math.pi/4; cu('acier_sombre',.09,.06,.55,.75*math.cos(a),-.215,.75*math.sin(a),.012,(0,math.pi/2-a,0))
cu('noir',.24,.05,.34,.78,-.24,.5,.01); cu('ecran',.18,.01,.09,.78,-.27,.58,.002)
done('porte_ronde')
# ── sac de billets et sac d'or
def sac(n,m,bill):
    b=bmesh.new(); bmesh.ops.create_cone(b,cap_ends=True,segments=18,radius1=.19,radius2=.19,depth=.68); 
    bmesh.ops.subdivide_edges(b,edges=[e for e in b.edges if abs(e.verts[0].co.z-e.verts[1].co.z)>.1],cuts=6); rnd=random.Random(4)
    for v in b.verts:
        k=1-.25*(abs(v.co.z)/.34)**4; v.co.x*=k*(1+rnd.uniform(-.05,.05)); v.co.y*=k*(1+rnd.uniform(-.05,.05)); 
        if v.co.x<-.13: v.co.x=-.13-(.02*rnd.random())
    o=add(b,m,(0,0,.14),(0,math.pi/2,0)); o.rotation_euler=(math.pi/2,0,math.pi/2) if 0 else (0,math.pi/2,0)
    for x in(-.17,.17): tor('sangle',.196,.012,x,0,.145,'x',22,6)
    tor('sangle',.13,.014,0,0,.32,'y',18,6); cu('noir',.5,.02,.012,0,0,.335,.003)
    if bill:
        for i in range(5): cu('billet',.13,.07,.02,-.16+i*.08,rnd.uniform(-.03,.03),.335+rnd.random()*.02,.002,(rnd.uniform(-.3,.3),rnd.uniform(-.3,.3),rnd.uniform(-.6,.6)))
    else:
        for i in range(3): cu('or',.2,.07,.05,-.14+i*.14,0,.33,.01,(rnd.uniform(-.3,.3),.2,rnd.uniform(-.4,.4)))
    done(n)
sac('sac','toile',True); sac('sac_or','sangle',False)
cu('billet',.156,.066,.022,0,0,.011,.002); cu('bande',.03,.068,.0235,0,0,.0115,.001); done('liasse')
b=bmesh.new(); bmesh.ops.create_cube(b,size=1)
for v in b.verts: s=.85 if v.co.z>0 else 1; v.co=Vector((v.co.x*.25*s,v.co.y*.08*(.75 if v.co.z>0 else 1),(v.co.z+.5)*.045))
add(b,'or',bev=.005); done('lingot')
for i in range(5):
    for j in range(4):
        for k in range(5): 
            if (i*7+j*3+k*5)%11: cu('billet',.155,.066,.021,-.34+i*.165,-.12+j*.075,.011+k*.022,0)
done('pile')
# ── masque d'opéra (visage vers -y) : coque de porcelaine, fêlure et dorures
def masque(n,larme):
    N,K=60,72; b=bmesh.new(); V={}
    for i in range(N+1):
        for j in range(K+1):
            u=(i/N-.5)*2; v=(j/K-.5)*2; w=.082*(1-.34*max(0,-v)**1.8-.50*max(0,v)**3.4); x=u*w; z=v*.118
            y=-.085*math.sqrt(max(0,1-(u*.93)**2))*(1-.16*abs(v)**3)
            ex=(abs(x)-.031)/.019; ez=(z-.022-(.006 if x>0 else 0))/.0105; eye=ex*ex+ez*ez
            y-=.030*math.exp(-((x/.0115)**2))*math.exp(-(((z+.018)/.030)**2)); y-=.007*math.exp(-((abs(x)-.031)/.022)**2)*math.exp(-((z-.046)/.010)**2); y+=.013*math.exp(-eye*.6)
            y-=.010*math.exp(-((abs(x)-.043)/.02)**2-((z+.022)/.022)**2); mo=math.exp(-(x/.026)**2); y-=.008*mo*(math.exp(-((z+.058)/.006)**2)+math.exp(-((z+.072)/.007)**2)); y-=.008*math.exp(-(x/.02)**2-((z+.104)/.014)**2)
            V[i,j]=(b.verts.new((x,y,z)),eye)
    ey=[]
    for i in range(N):
        for j in range(K):
            q=[V[i,j],V[i+1,j],V[i+1,j+1],V[i,j+1]]
            if sum(t[1]<1.05 for t in q)>=2: ey.append([t[0].co.copy() for t in q]); continue
            b.faces.new([t[0] for t in q])
    b.verts.ensure_lookup_table(); bord={v for g in b.edges if len(g.link_faces)==1 for v in g.verts if abs(v.co.z-.022)<.022 and .008<abs(v.co.x)<.056}
    for v in bord:      # contour des yeux bien net : les points du bord glissent sur l'ovale
        cx=.031 if v.co.x>0 else -.031; cz=.022+(.006 if v.co.x>0 else 0); a=math.atan2((v.co.z-cz)/.0105,(v.co.x-cx)/.019); v.co.x=cx+.0185*math.cos(a); v.co.z=cz+.0100*math.sin(a)*(1+.25*math.cos(a)*(1 if cx>0 else -1))
    b.normal_update(); add(b,'porcelaine'); e=bmesh.new()
    for q in ey: e.faces.new([e.verts.new(c+Vector((0,.006,0))) for c in q])
    add(e,'fente')
    def trait(P,r,m):
        for p,q in zip(P,P[1:]):
            def surf(x,z):
                w=.082*(1-.34*max(0,-z/.118)**1.8); u=x/w; return -.085*math.sqrt(max(0,1-(u*.93)**2))*(1-.16*abs(z/.118)**3)
            a=Vector((p[0],surf(*p)-.0015-(p[2] if len(p)>2 else 0),p[1])) if 0 else Vector((p[0],surf(p[0],p[1])-.002,p[1])); c=Vector((q[0],surf(q[0],q[1])-.002,q[1])); d=c-a; o=cy(m,r,d.length*1.1,0,0,0,'z',6); o.location=(a+c)/2; o.rotation_euler=d.to_track_quat('Z','Y').to_euler()
    trait([(.012,.112),(.022,.092),(.015,.078),(.03,.062),(.052,.058),(.062,.04)],.0011,'dorure'); trait([(.03,.062),(.036,.045)],.0009,'dorure'); trait([(-.05,.10),(-.044,.085),(-.056,.07)],.0009,'fente')
    if larme: trait([(-.031,.004),(-.033,-.02),(-.030,-.045),(-.034,-.06)],.0022,'dorure')
    done(n)
masque('masque',False); masque('masque2',True)
# capuche de la Troupe : remplace la tête (celle du modèle est repliée). Origine = centre du masque, visage vers -y
A['tissu']=mat('tissu',(.010,.016,.042),.95,0.); A['nuit']=mat('nuit',(.006,.006,.008),.95,0.)
def capuche():
    U,Vn=72,40; b=bmesh.new(); G=[]
    def prof(t):      # t de 0 (sommet) à 1 (épaules) : hauteur, demi-largeur, avant, arrière
        P=[(0,.166,.002,.002,.004),(.04,.164,.024,.022,.034),(.10,.156,.052,.046,.072),(.18,.138,.077,.068,.102),(.28,.108,.096,.080,.124),(.42,.055,.107,.084,.136),(.58,-.010,.105,.080,.132),(.70,-.066,.094,.074,.116),(.80,-.112,.080,.064,.096),(.88,-.146,.072,.058,.084),(.94,-.176,.072,.056,.080),(1,-.215,.078,.054,.078)]
        for p,q in zip(P,P[1:]):
            if t<=q[0]:
                k=(t-p[0])/(q[0]-p[0]); k=k*k*(3-2*k) if 0 else k; return [p[i]+(q[i]-p[i])*k for i in range(1,5)]
        return P[-1][1:]
    for j in range(Vn+1):
        t=j/Vn; z,w,av,ar=prof(t); L=[]
        for i in range(U):
            a=2*math.pi*i/U; c,s_=math.sin(a),-math.cos(a)          # a=0 : devant (-y)
            pli=1+.022*math.sin(a*5+t*9)*min(1,t*2)+.016*math.sin(a*11-t*21)*t+.03*math.sin(t*46+math.sin(a*2)*2)*max(0,t-.72)*3
            x=c*w*pli; y=.022+(s_*av if s_<0 else s_*ar)*pli; L.append(b.verts.new((x,y,z)))
        G.append(L)
    trou=lambda v:(v.co.x/.088)**2+((v.co.z-.002)/.122)**2<1 and v.co.y<.02
    for j in range(Vn):
        for i in range(U):
            q=(G[j][i],G[j][(i+1)%U],G[j+1][(i+1)%U],G[j+1][i])
            if not all(trou(v) for v in q): b.faces.new(q)
    b.verts.ensure_lookup_table()
    for v in [v for v in b.verts if not v.link_faces]: b.verts.remove(v)
    # le bord de l'ouverture colle au tour du masque, puis un ourlet
    bord=[v for v in b.verts if any(len(e.link_faces)==1 for e in v.link_edges) and v.co.y<.05 and abs(v.co.z)<.145]
    for v in bord:
        a=math.atan2((v.co.z-.002)/.122,v.co.x/.088); v.co.x=.085*math.cos(a); v.co.z=.002+.120*math.sin(a); v.co.y=-.004-.056*math.sin(a)**2
    bmesh.ops.recalc_face_normals(b,faces=b.faces[:]); add(b,'tissu')
    n=56; o=bmesh.new(); R=[]
    for i in range(n):
        a=2*math.pi*i/n; c=Vector((.087*math.cos(a),-.012-.056*math.sin(a)**2,.002+.120*math.sin(a))); d=Vector((math.cos(a),0,math.sin(a)))
        R.append([o.verts.new(c+d*(.010*math.cos(h))+Vector((0,-.010*math.sin(h),0))) for h in [2*math.pi*k/8 for k in range(8)]])
    for i in range(n):
        for k in range(8): o.faces.new((R[i][k],R[(i+1)%n][k],R[(i+1)%n][(k+1)%8],R[i][(k+1)%8]))
    bmesh.ops.recalc_face_normals(o,faces=o.faces[:]); add(o,'tissu')
    # noir derrière le masque
    f=bmesh.new(); bmesh.ops.create_uvsphere(f,u_segments=20,v_segments=12,radius=1)
    for v in f.verts: v.co=Vector((v.co.x*.080,v.co.y*.040-.022,v.co.z*.112+.002))
    add(f,'nuit'); done('capuche')
capuche()
# casque lourd et bouclier d'intervention
cu('noir',.56,.04,1.0,0,0,.5,.03); cu('vitre',.40,.05,.16,0,-.004,.78,.01); cu('gris',.30,.012,.10,0,-.028,.50,.003); done('bouclier')
# ── fourgon blindé (avant vers -y)
def fourgon():
    cu('peinture',2.0,3.5,1.75,0,.75,1.35,.07); cu('peinture',1.94,1.5,1.05,0,-1.75,1.0,.09); cu('peinture',1.9,1.0,.85,0,-1.35,1.75,.14); cu('noir',2.06,5.2,.16,0,0,.42,.04); cu('acier_sombre',2.06,.16,.30,0,-2.58,.52,.04); cu('noir',1.2,.05,.24,0,-2.5,.86,.01)
    cu('vitre',1.62,.05,.5,0,-1.865,1.80,.03,(-.13,0,0)); 
    for s in(-1,1):
        cu('vitre',.04,.6,.42,s*.945,-1.38,1.78,.02); cu('phare',.3,.05,.16,s*.74,-2.50,.92,.02); cu('rouge',.14,.04,.28,s*.9,2.51,1.1,.01); cu('acier',.02,2.9,.05,s*1.005,.8,1.55,.004); cu('acier',.02,2.9,.05,s*1.005,.8,1.0,.004); cu('noir',.10,.16,.24,s*1.08,-1.72,1.62,.02)
        for y in(-1.65,1.55): cy('pneu',.38,.24,s*.9,y,.38,'x',26,bev=.03); cy('acier',.2,.25,s*.905,y,.38,'x',18,bev=.01)
        cu('acier_sombre',.95,.05,1.5,s*.48,2.51,1.35,.02); cu('acier',.05,.07,.8,s*.12,2.55,1.3,.01)
    cu('laiton',.02,.9,.3,1.012,.75,1.28,.003); cu('laiton',.02,.9,.3,-1.012,.75,1.28,.003); done('fourgon')
fourgon()
# ── chariot, groupe électrogène, brouilleur, bidon, ordinateur, porte-voix, caisse, planches, herse, téléphone
cu('acier_sombre',.8,1.35,.06,0,0,.24,.02)
for s in(-1,1):
    for y in(-.5,.5): cy('pneu',.1,.05,s*.33,y,.1,'x',16)
    cy('acier',.018,.85,s*.36,.62,.66,'z',10)
cy('acier',.018,.74,0,.62,1.08,'x',10); done('chariot')
cu('jaune',.75,1.1,.5,0,0,.5,.06); cu('noir',.8,1.2,.1,0,0,.18,.03); cu('acier_sombre',.5,.05,.3,0,-.56,.52,.01); cy('acier',.05,.3,.25,.35,.85,'z',12); [cy('acier',.02,.7,s*.4,0,.5,'z',8) for s in(-1,1)]; cy('vert',.02,.02,.15,-.59,.6,'y',10); done('groupe')
cu('noir',.26,.17,.07,0,0,.035,.012); cu('ecran',.1,.07,.006,-.04,-.02,.073,.001); [cy('noir',.008,.22,-.1+i*.05,.07,.16,'z',8) for i in range(5)]; cy('vert',.01,.01,.09,-.03,.073,'z',8); cy('rouge',.01,.01,.09,.0,.073,'z',8); done('ecm')
cu('ecran',.26,.16,.34,0,0,.18,.03); cy('noir',.03,.05,.06,0,.37,'z',12); tor('noir',.05,.012,-.05,0,.36,'y',14,6); done('bidon')
cu('noir',.36,.25,.02,0,0,.01,.005); cu('noir',.36,.012,.24,0,.13,.13,.005,(-.25,0,0)); cu('ecran',.32,.004,.20,0,.121,.13,.001,(-.25,0,0)); done('portable')
cu('bois',.95,.7,.6,0,0,.3,.02); [cu('acier_sombre',.98,.05,.05,0,y,z,.01) for y in(-.33,.33) for z in(.06,.54)]; cu('noir',.3,.02,.1,0,-.36,.32,.004); done('caisse')
for i in range(5): cu('bois',2.3,.05,.2,random.Random(i).uniform(-.05,.05),0,.35+i*.42,.008,(0,random.Random(i+9).uniform(-.13,.13),0))
for s in(-1,1): cu('acier_sombre',.09,.07,2.3,s*.85,.05,1.15,.01)
done('barricade')
cu('acier_sombre',.62,.05,.04,0,0,.62,.008); [cu('acier_sombre',2.2,.04,.05,0,0,z,.01) for z in(.25,.95)]; [cu('acier',.03,.03,1.05,-1.05+i*.21,0,.52,.004) for i in range(11)]; [cu('acier_sombre',.06,.6,.04,s*.8,0,.03,.01) for s in(-1,1)]; done('barriere')
cu('noir',.075,.022,.15,0,0,0,.008); cy('noir',.008,.1,.025,0,.12,'z',8); cu('ecran',.05,.004,.04,0,-.012,.035,.001); done('radio')
cu('rideau' if 0 else 'gris',8,.08,3.7,0,0,1.85,.01); [cu('acier_sombre',8,.10,.03,0,0,.12+i*.23,.004) for i in range(16)]; done('volet')
cu('noir',.5,.05,.32,0,0,.16,.012); cu('ecran',.46,.006,.28,0,-.027,.165,.003); done('moniteur')
cy('acier_sombre',.05,.16,0,-.08,0,'y',14); cy('vitre',.035,.02,0,-.165,0,'y',14); cu('acier_sombre',.04,.04,.14,0,.02,.09,.008); cy('rouge',.008,.01,.03,-.165,.03,'y',8); done('camera')
b=bmesh.new(); bmesh.ops.create_uvsphere(b,u_segments=26,v_segments=16,radius=1)
for v in b.verts: v.co=Vector((v.co.x*.95,v.co.y*2.1*(1.0 if v.co.y<0 else .8),v.co.z*.98+(-.0 if v.co.z<0 else 0)))
add(b,'peinture'); cu('vitre',1.5,1.2,.9,0,-1.25,.22,.3); cy('peinture',.32,5.2,0,3.9,.35,'y',16,.12); cu('peinture',.08,.9,1.3,0,6.3,.85,.03); cu('peinture',1.7,.5,.06,0,5.7,.4,.02); cy('acier_sombre',.09,.6,0,0,1.2,'z',12); [cy('noir',.04,3.4,s*.95,-.1,-1.25,'y',8) for s in(-1,1)]; [cy('noir',.03,.7,s*.85,y,-.95,'z',8) for s in(-1,1) for y in(-.9,.8)]; cy('phare',.13,.1,0,-1.95,-.55,'y',12); cy('rouge',.06,.06,0,6.4,1.5,'z',8); done('helico')
[cu('noir',.26,11,.02,0,0,0,.005,(0,0,a)) for a in(0,math.pi/2)]; done('rotor')
cu('bois',1.6,.8,.045,0,0,.74,.01); cu('cuir_vert',.9,.5,.006,0,-.08,.766,.002); [cu('bois',.42,.72,.70,s*.56,0,.36,.01) for s in(-1,1)]; [cu('laiton',.12,.02,.02,s*.56,-.365,.18+i*.22,.004) for s in(-1,1) for i in range(3)]; cu('bois',.8,.03,.5,0,.3,.46,.004); done('bureau')
mine=[o for o in bpy.data.objects]
# ── armes posées (sans bras)
import re
CFG={'m4a1':(1,(-.05,1.42,.2),None),'ak74':(.342,(-.045,.3,.55),None),'spas12':(.4,(-.26,3.45,1.1),None),'scorpion':(1,(-.036,1.48,.3),None),'xd':(1,(-.045,.1,.42),None)}
RX=re.compile(r'arms_arms|arms_0|sleeve|glove|shirt|hardknuckle|mesh_cloths|mesh_body|mesh_watch|hand_mesh|arms|hand',re.I)
for id,(k,c,_) in CFG.items():
    before=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f'{Z}/godot/assets/armes/{id}.glb'); new=[o for o in bpy.data.objects if o not in before]
    arm=next(o for o in new if o.type=='ARMATURE'); acts=[a for a in bpy.data.actions if ('Idle' in a.name) or (id=='m4a1' and a.name.startswith('Fire'))]
    if acts:
        arm.animation_data_create(); arm.animation_data.action=acts[-1]
        try: arm.animation_data.action_slot=acts[-1].slots[0]
        except Exception as e: print(e)
        for t in arm.animation_data.nla_tracks: t.mute=True
    bpy.context.scene.frame_set(1); dg=bpy.context.evaluated_depsgraph_get(); parts=[]
    for o in new:
        if o.type!='MESH': continue
        nm=o.name+'|'+o.data.name+'|'+'|'.join(m.name for m in o.data.materials if m)
        if RX.search(nm) or re.search(r'mag_?2|bullet|Icosphere',nm,re.I): continue
        ev=o.evaluated_get(dg); me=bpy.data.meshes.new_from_object(ev); me.transform(ev.matrix_world); q=bpy.data.objects.new('g',me); col.objects.link(q); parts.append(q); print(id,nm[:80],len(me.polygons),[round(x,2) for x in q.dimensions])
    if not parts: print('RIEN',id); continue
    for o in bpy.data.objects: o.select_set(False)
    for o in parts: o.select_set(True)
    bpy.context.view_layer.objects.active=parts[0]; bpy.ops.object.join(); g=bpy.context.object; g.name='arme_'+id
    # repère du pack (x,y,z) -> Blender (x,-z,y) ; centre à l'origine, canon vers -y
    g.data.transform(Matrix.Scale(k,4)@Matrix.Translation((-c[0],c[2],-c[1])))
    d=g.modifiers.new('d','DECIMATE'); d.ratio=min(1,3200/len(g.data.polygons)); bpy.ops.object.modifier_apply(modifier='d')
    for m in g.data.materials:
        for n in m.node_tree.nodes:
            if n.type=='TEX_IMAGE' and n.image and max(n.image.size)>512: n.image.scale(512,512)
    mine.append(g)
    for o in new: bpy.data.objects.remove(o)
for o in bpy.data.objects: o.select_set(o in mine)
bpy.ops.export_scene.gltf(filepath='assets/decor/objets.glb',use_selection=True,export_animations=False,export_apply=True,export_image_format='WEBP',export_image_quality=75,export_skins=False)
print(os.path.getsize('assets/decor/objets.glb')>>10,'Ko',{o.name:(len(o.data.polygons),[round(x,2) for x in o.dimensions]) for o in mine})
