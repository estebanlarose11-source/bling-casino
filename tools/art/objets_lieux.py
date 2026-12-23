# Objets de la planque et des commerces, modélisés ici (mètres) -> godot/assets/decor/lieux.glb   python3 tools/art/objets_lieux.py
import sys,math,random; sys.argv=['x','']
exec(open('tools/art/objets.py').read().split('# avant = -y')[0])
from math import pi,sin,cos
for k,v in {'argent':((.80,.82,.85),.16,1.),'diamant':((.80,.92,1.),.03,.25),'rubis':((.60,.01,.05),.05,.35),'saphir':((.02,.10,.62),.05,.35),'emeraude':((.01,.42,.18),.05,.35),'velours':((.018,.028,.075),.95,0.),'ecrin':((.62,.58,.52),.85,0.),'cadran':((.02,.05,.10),.12,.4),'blanc':((.78,.77,.74),.45,0.),'cuir_n':((.03,.022,.02),.5,0.),'vernis':((.012,.012,.014),.10,0.),
 'vert_coffre':((.045,.10,.085),.38,.25),'gris_coffre':((.20,.22,.24),.40,.35),'noir_coffre':((.03,.032,.038),.28,.45),'alcool':((.42,.16,.02),.05,.1),'bouteille':((.02,.10,.04),.05,.1),'etiquette':((.82,.76,.62),.7,0.),'carton_r':((.55,.03,.03),.5,0.),'carton_b':((.03,.10,.40),.5,0.),'led':((.1,1.,.35),.3,0.,3.),'afficheur':((.15,.9,.55),.3,0.,1.6)}.items(): A[k]=mat(k,*v)
def gem(m,r,x,y,z,rot=(0,0,0)):       # taille brillant simplifiée
    b=bmesh.new(); n=8; T=[b.verts.new((r*.55*cos(2*pi*(i+.5)/n),r*.55*sin(2*pi*(i+.5)/n),r*.35)) for i in range(n)]; C=[b.verts.new((r*cos(2*pi*i/n),r*sin(2*pi*i/n),0)) for i in range(n)]; c=b.verts.new((0,0,-r*.85)); b.faces.new(T)
    for i in range(n): j=(i+1)%n; b.faces.new((C[i],C[j],T[i])); b.faces.new((C[j],T[j],T[i])); b.faces.new((c,C[j],C[i]))
    return add(b,m,(x,y,z),rot,smooth=False)
def rev(m,P,n=24,x=0,y=0,z=0,rot=(0,0,0)):      # tournage : P = [(rayon, hauteur)]
    b=bmesh.new(); R=[[b.verts.new((max(r,1e-4)*cos(2*pi*i/n),max(r,1e-4)*sin(2*pi*i/n),h)) for i in range(n)] for r,h in P]
    for a,c in zip(R,R[1:]):
        for i in range(n): b.faces.new((a[i],a[(i+1)%n],c[(i+1)%n],c[i]))
    return add(b,m,(x,y,z),rot)
# ── bijoux (posés au sol de l'objet : z = 0)
def buste(): rev('velours',[(0,0),(.055,0),(.058,.012),(.03,.03),(.028,.05),(.07,.085),(.085,.12),(.075,.155),(.035,.185),(.026,.215),(.024,.235),(0,.24)],24)
def pose_collier(metal,pierre,gros):
    buste(); n=22
    for i in range(n):
        a=pi*(.12+.76*i/(n-1)); t=(i/(n-1)-.5)*2; rr=.030+.045*(1-t*t)**.6; h=.215-.105*(1-t*t)**.55; x=(.032+.040*(1-t*t)**.5)*cos(a)*1.15; y=-(.030+.062*(1-t*t)**.45)*max(.25,sin(a)); k=.0045+.0035*(1-abs(t))
        gem(pierre if i%2 else 'diamant',k*1.25,x,y-.004,h,(pi/2,0,0)); cy(metal,k*1.15,.004,x,y,h,'y',10)
    gem(pierre,gros,0,-.105,.098,(pi/2,0,0)); tor(metal,gros*1.05,.0022,0,-.103,.098,'y',18,6)
pose_collier('argent','diamant',.013); done('collier')
pose_collier('or','rubis',.016); done('collier_rubis')
def ecrin(w=.075,d=.075,h=.028): cu('cuir_n',w,d,h*.6,0,0,h*.3,.004); cu('ecrin',w*.88,d*.88,h*.55,0,0,h*.72,.006)
def bague(metal,pierre,r):
    ecrin(); tor(metal,.0125,.0019,0,0,.044,'y',26,8); gem(pierre,r,0,0,.060+r*.4); [cy(metal,.0009,.006,.0045*cos(a),.0045*sin(a),.058,'z',6) for a in(pi/4,3*pi/4,5*pi/4,7*pi/4)]
bague('argent','diamant',.0075); done('bague'); bague('or','saphir',.0085); done('bague_saphir'); bague('or','emeraude',.0085); done('bague_emeraude')
def montre(metal,bracelet):
    cu('ecrin',.07,.085,.05,0,0,.025,.012); rev(bracelet,[(.040,-.011),(.0425,-.009),(.0425,.009),(.040,.011),(.0385,.009),(.0385,-.009),(.040,-.011)],28,0,0,.045,(0,pi/2,0)).scale=(1,.78,1)
    for z,r,h,m in((.080,.021,.009,metal),(.0855,.0185,.003,'cadran')): cy(m,r,h,0,0,z,'z',30,bev=.001 if m==metal else 0)
    tor(metal,.0195,.0018,0,0,.087,'z',30,8); cy(metal,.0028,.006,.0235,0,.080,'x',10); cu('blanc',.0012,.013,.0006,0,.0055,.0875,0); cu('blanc',.010,.0012,.0006,.004,0,.0875,0)
    for i in range(12): a=2*pi*i/12; cu('blanc',.0011,.0032,.0006,.0145*cos(a),.0145*sin(a),.0874,0,(0,0,a-pi/2))
montre('argent','argent'); done('montre'); montre('or','cuir_n'); done('montre_or')
ecrin(.10,.10,.03); [ (gem('diamant',.0065 if (i+j)%2 else .005,-.027+i*.018,-.027+j*.018,.040)) for i in range(4) for j in range(4)]; done('diamants')
# ── marchandises
def bouteille(corps,cap): rev(corps,[(0,.0),(.034,0),(.037,.006),(.037,.165),(.030,.195),(.014,.222),(.013,.275),(.0145,.277),(.0145,.284),(0,.285)],18); rev('etiquette',[(.0375,.05),(.0376,.13)],18); cy(cap,.0155,.04,0,0,.268,'z',14)
bouteille('alcool','noir'); done('bouteille'); bouteille('bouteille','or'); done('champagne')
for n,m in(('cartouche','carton_r'),('cartouche_b','carton_b')): cu(m,.285,.09,.05,0,0,.025,.002); cu('blanc',.10,.091,.051,-.05,0,.025,.001); cu('or',.004,.0915,.0515,.015,0,.025,0); done(n)
# ── caisse enregistreuse (tiroir à part) ; client côté +y, caissier côté -y
cu('noir',.40,.42,.10,0,0,.05,.008); cu('acier_sombre',.36,.30,.06,0,.03,.13,.02); cu('noir',.30,.035,.23,0,-.02,.29,.012,(.30,0,0)); cu('afficheur',.265,.004,.19,0,-.041,.288,0,(.30,0,0)); cy('acier_sombre',.02,.10,0,.05,.19); cu('noir',.16,.03,.07,0,.12,.22,.008); cu('afficheur',.13,.004,.045,0,.137,.22,0); done('caisse_enr')
cu('acier_sombre',.36,.40,.075,0,0,.0375,.004); cu('noir',.38,.015,.09,0,-.205,.045,.004); cu('noir',.33,.36,.01,0,.0,.074,0)
for i in range(4): cu('acier_sombre',.004,.34,.03,-.165+.082*(i+.9),0,.09,0); cu('billet',.068,.15,.022,-.124+i*.082,-.08,.088,.003)
done('tiroir')
# ── coffres-forts : corps creux ouvert devant (-y) + porte charnière à gauche (x = 0)
def corps(n,w,h,d,m,ep,et):
    for s in(-1,1): cu(m,ep,d,h,s*(w-ep)/2,0,h/2,.012)
    cu(m,w,d,ep,0,0,ep/2,.012); cu(m,w,d,ep,0,0,h-ep/2,.012); cu(m,w,ep,h,0,(d-ep)/2,h/2,.012)
    for z in et: cu('acier_sombre',w-2*ep,d-ep-.05,.012,0,.02,z,.002)
    cu('laiton',w+.012,.012,.03,0,-d/2+.012,h-.05,.002); done(n)
def battant(n,w,h,m,roue):
    t=.075; cu(m,w,t,h,w/2,0,h/2,.014); cu(m,w-.10,.018,h-.10,w/2,-t/2-.004,h/2,.010); cu('acier',w-.10,.04,h-.10,w/2,t/2+.01,h/2,.004)
    for z in(.12*h,.88*h): cy('laiton',.018,.10,.0,-t/2+.005,z,'z',12)
    for z in(.2,.4,.6,.8): cy('acier',.012,.05,w-.01,t/2+.012,h*z,'x',12)
    X,Zr,q=w*.5,h*.56,-t/2-.03; cy('acier',.052,.03,X,q,Zr,'y',28,bev=.004); cy('noir',.040,.02,X,q-.022,Zr,'y',28,bev=.003); [cu('blanc',.002,.002,.008,X+.033*sin(a),q-.033,Zr+.033*cos(a),0,(0,a,0)) for a in [2*pi*i/20 for i in range(20)]]
    Y=Zr-.17 if h>.7 else Zr; Xh=X if h>.7 else w*.80
    if roue: tor('laiton',.095,.011,Xh,q-.05,Y-.04,'y',28,8); [cy('laiton',.008,.19,Xh,q-.05,Y-.04,'y',8).__setattr__('rotation_euler',(0,a,0)) for a in(0,pi/3,2*pi/3)]; cy('laiton',.026,.09,Xh,q-.02,Y-.04,'y',16)
    else: cy('acier',.018,.05,Xh,q-.005,Y,'y',14); cu('acier',.13,.018,.026,Xh+.03,q-.035,Y,.007)
    cu('laiton',.14,.004,.045,X,-t/2-.016,h*.84,.002); done(n)
corps('coffre1',.56,.60,.50,'vert_coffre',.055,[.30]); battant('coffre1_porte',.56,.60,'vert_coffre',False)
corps('coffre2',.82,1.35,.62,'gris_coffre',.065,[.42,.72,1.02]); battant('coffre2_porte',.82,1.35,'gris_coffre',True)
corps('coffre3',1.25,1.98,.78,'noir_coffre',.08,[.42,.80,1.18,1.56]); battant('coffre3_porte',1.25,1.98,'noir_coffre',True)
# ── coffre à bijoux : meuble à plateaux de velours sous verre, éclairé
def ecrins(n,w,rang,m):
    h=.42+rang*.30; cu(m,w,.52,.40,0,0,.20,.012); [cu('laiton',.10,.014,.014,x,-.268,z,.003) for x in(-w*.25,w*.25) for z in(.13,.29)]
    for s in(-1,1): cu(m,.045,.52,h,s*(w/2-.022),0,h/2,.008)
    cu(m,w+.04,.56,.05,0,0,h,.012); cu(m,w,.03,h,0,.245,h/2,.004); cu('phare',w-.16,.03,.012,0,-.20,h-.03,0)
    for k in range(rang): z=.42+k*.30; cu('velours',w-.10,.44,.03,0,.02,z+.03,.006,(.10,0,0)); cu('laiton',w-.09,.012,.035,0,-.205,z+.018,.002)
    done(n)
ecrins('ecrins1',.62,1,'bois'); ecrins('ecrins2',.90,3,'bois'); ecrins('ecrins3',1.30,5,'noir_coffre')
# ── téléphone à cadran
cu('vernis',.19,.20,.05,0,0,.03,.022,(0,0,0)); rev('vernis',[(.10,.04),(.085,.07),(.055,.105),(.045,.12),(0,.12)],4,0,.01,0,(0,0,pi/4)); cy('acier',.052,.008,0,-.065,.088,'z',28).rotation_euler=(.75,0,0); cy('blanc',.026,.010,0,-.069,.091,'z',20).rotation_euler=(.75,0,0)
for i in range(10): a=2*pi*(i+1)/12.5; q=Vector((.039*cos(a),.039*sin(a),.006)); q.rotate(Matrix.Rotation(.75,3,'X')); cy('noir',.0068,.004,q.x,q.y-.065,q.z+.088,'z',12).rotation_euler=(.75,0,0)
for s in(-1,1): cu('vernis',.018,.05,.05,s*.045,.03,.135,.006); cy('vernis',.032,.035,s*.095,.03,.142,'z',20,r2=.026,bev=.004)
cy('vernis',.013,.17,0,.03,.168,'x',14); [cu('vernis',.035,.028,.03,s*.088,.03,.162,.010) for s in(-1,1)]; done('telephone')
# ── divers : enregistreur vidéo, boîtier d'alarme, lampe, gobelets
cu('noir',.36,.26,.06,0,0,.03,.004); cu('acier_sombre',.35,.004,.045,0,-.131,.03,0); [cu('led' if i else 'rouge',.006,.004,.006,-.14+i*.02,-.134,.03,0) for i in range(4)]; done('enregistreur')
cu('blanc',.26,.07,.34,0,0,.17,.012); cu('noir',.16,.006,.08,0,-.037,.24,.002); cu('led',.012,.006,.012,-.07,-.037,.13,0); [cu('gris',.026,.008,.018,-.035+(i%3)*.035,-.037,.13-(i//3)*.028,.002) for i in range(9)]; done('alarme')
rev('blanc',[(0,0),(.028,0),(.036,.085),(.037,.087),(.034,.085),(.027,.006),(0,.006)],16); rev('cuir_n',[(0,.07),(.032,.07)],16); done('gobelet')
cu('carton_b',.24,.17,.02,0,0,.01,.002); cu('blanc',.235,.165,.004,0,0,.022,0); done('carnet')
mine=[o for o in bpy.data.objects if o.type=='MESH']
for o in bpy.data.objects: o.select_set(o in mine)
bpy.ops.export_scene.gltf(filepath='godot/assets/decor/lieux.glb',use_selection=True,export_animations=False,export_apply=True)
print(os.path.getsize('godot/assets/decor/lieux.glb')>>10,'Ko',{o.name:len(o.data.polygons) for o in mine})
