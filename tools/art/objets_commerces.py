# Objets volables et mobilier des petits commerces, modélisés ici (mètres) -> godot/assets/decor/commerces.glb   python3 tools/art/objets_commerces.py
import sys,math,random; sys.argv=['x','']
exec(open('tools/art/objets.py').read().split('# avant = -y')[0]); _l=open('tools/art/objets_lieux.py').read(); exec(_l[_l.index('from math import'):_l.index('# ── bijoux')])
for k,v in {'rouge_m':((.48,.02,.02),.4,0.),'orange_m':((.80,.24,.03),.5,0.),'bleu_m':((.03,.13,.42),.45,0.),'ciel_m':((.25,.52,.72),.5,0.),'rose_m':((.78,.28,.36),.5,0.),'vert_m':((.05,.30,.12),.5,0.),'creme':((.80,.70,.50),.6,0.),'croute':((.52,.24,.07),.8,0.),'mie':((.80,.58,.28),.9,0.),'choco':((.10,.04,.02),.35,0.),
 'bois_c':((.46,.27,.12),.55,0.),'bois_r':((.22,.07,.03),.35,0.),'sac_toile':((.50,.42,.28),.95,0.),'denim':((.05,.09,.22),.9,0.),'laine':((.40,.33,.24),.95,0.),'moutarde':((.60,.36,.04),.9,0.),'ecran_b':((.12,.35,.95),.2,0.,1.4),'ecran_v':((.35,.9,.75),.2,0.,1.3),'ecran_o':((1.,.5,.15),.2,0.,1.4),'chrome':((.80,.82,.85),.10,1.),'verre_n':((.015,.018,.024),.04,.3),'billet_b':((.22,.34,.52),.8,0.),'billet_r':((.52,.27,.25),.8,0.),'croix_v':((.05,1.,.30),.3,0.,3.),'neon_r':((1.,.07,.05),.3,0.,3.),'neon_j':((1.,.62,.12),.3,0.,2.4),'feutre':((.01,.20,.09),.95,0.),'peau':((.62,.45,.34),.7,0.),'alu':((.58,.60,.62),.35,1.)}.items(): A[k]=mat(k,*v)
def prisme(m,P,h,z=0,bev=0,rot=(0,0,0),loc=(0,0,0)):   # contour extrudé (plan xz du modèle, épaisseur en y)
    b=bmesh.new(); f=b.faces.new([b.verts.new((x,-h/2,y)) for x,y in P]); r=bmesh.ops.extrude_face_region(b,geom=[f]); bmesh.ops.translate(b,vec=(0,h,0),verts=[v for v in r['geom'] if isinstance(v,bmesh.types.BMVert)]); bmesh.ops.recalc_face_normals(b,faces=b.faces[:]); return add(b,m,loc,rot,bev)
def boule(m,x,y,z,a,b_,c,n=14):
    b=bmesh.new(); bmesh.ops.create_uvsphere(b,u_segments=n,v_segments=max(6,n//2+1),radius=1); bmesh.ops.scale(b,vec=(a,b_,c),verts=b.verts); return add(b,m,(x,y,z))
def fil(m,P,r,n=8):
    for p,q in zip(P,P[1:]): a,c=Vector(p),Vector(q); d=c-a; o=cy(m,r,d.length*1.03,0,0,0,'z',n); o.location=(a+c)/2; o.rotation_euler=d.to_track_quat('Z','Y').to_euler()
# ── à voler
cu('noir',.24,.11,.012,0,0,.006,.002); [cu(m,.055,.10,.026,-.087+i*.058,0,.025,.002) for i,m in enumerate(('or','rose_m','ciel_m','vert_m'))]; [cu('blanc',.035,.06,.027,-.087+i*.058,0,.025,.001) for i in range(4)]; done('grattage')
cu('bois_r',.25,.17,.05,0,0,.025,.004); cu('bois_r',.25,.015,.17,0,.085,.13,.004,(-.25,0,0)); cu('or',.10,.002,.05,0,.070,.13,0,(-.25,0,0)); [cy('croute',.0085,.145,-.10+i*.0205,0,.055,'y',10) for i in range(10)]; [cu('rouge_m',.0175,.02,.0175,-.10+i*.0205,-.02,.0555,.002) for i in range(10)]; done('cigares')
rev('sac_toile',[(0,0),(.07,0),(.10,.03),(.105,.08),(.08,.14),(.035,.17),(.03,.18),(.045,.21),(.05,.215)],16); tor('sangle',.034,.006,0,0,.175,'z',14,5); [cy('or',.014,.004,.10+.02*math.cos(i*2.1),-.05+.02*math.sin(i*3),.002+.004*(i%2),'z',12) for i in range(5)]; done('monnaie')
cu('rouge_m',.20,.34,.05,0,0,.03,.02); cu('rouge_m',.11,.10,.26,0,.11,.17,.035); boule('rouge_m',0,-.02,.33,.075,.17,.075,18); rev('chrome',[(0,.06),(.05,.06),(.095,.11),(.105,.20),(.108,.205),(.10,.20),(.09,.115),(0,.075)],22,0,-.07,0); cy('chrome',.022,.06,0,-.08,.245); cy('noir',.018,.03,.085,.02,.33,'x',14); cu('chrome',.151,.012,.018,0,-.03,.33,.002); done('petrin')
cu('blanc',.24,.24,.12,0,0,.06,.006); cu('rose_m',.025,.243,.123,0,0,.06,.001); cu('rose_m',.243,.025,.123,0,0,.06,.001); [boule('rose_m',s*.035,0,.135,.035,.014,.018,10) for s in(-1,1)]; done('gateau')
[ (cu(['blanc','ciel_m','blanc','vert_m'][i],.13,.07,.036,(.006 if i%2 else -.004),0,.018+i*.037,.002), cu(['bleu_m','blanc','rouge_m','blanc'][i],.05,.0715,.022,-.03,0,.018+i*.037,.0005)) for i in range(4)]; done('medicament')
cu('verre_n',.07,.03,.075,0,0,.0375,.008); cu('alcool',.056,.02,.055,0,-.007,.036,.004); cy('or',.014,.03,0,0,.09,'z',16); cu('or',.04,.002,.018,0,-.016,.04,.001); done('parfum')
cu('alcool',.085,.085,.16,0,0,.08,.012); rev('alcool',[(.040,.155),(.018,.185),(.015,.215)],16); cy('noir',.018,.045,0,0,.225,'z',14); cu('noir',.0865,.0865,.075,0,0,.075,.003); cu('creme',.055,.0875,.05,0,0,.075,.001); done('whisky')
def bout(corps,cap,x,y,z,k=1,ax=0):
    o=[rev(corps,[(0,.0),(.034,0),(.037,.006),(.037,.165),(.030,.195),(.014,.222),(.013,.275),(.0145,.284),(0,.285)],16),cy(cap,.0155,.05,0,0,.262,'z',12),rev('or',[(.0375,.06),(.0376,.115)],16)]
cu('bois_c',.34,.12,.012,0,0,.006,.002); [cu('bois_c',.012,.12,.09,s*.165,0,.045,.002) for s in(-1,1)]; cu('bois_c',.34,.012,.055,0,.055,.03,.002)
bout('verre_n','rouge_m',0,.0,.0); done('grand_cru')
# blouson de cuir sur son cintre
P=[(-.20,-.62),(.20,-.62),(.215,-.30),(.235,-.10),(.10,-.02),(.05,-.05),(-.05,-.05),(-.10,-.02),(-.235,-.10),(-.215,-.30)]
prisme('cuir_n',P,.11,bev=.02); [fil('cuir_n',[(s*.215,0,-.10),(s*.285,-.01,-.34),(s*.295,-.05,-.60)],.052,10) for s in(-1,1)]; [boule('cuir_n',s*.225,0,-.10,.06,.06,.055,12) for s in(-1,1)]; cu('chrome',.008,.004,.50,.01,-.058,-.34,.001,(0,.06,0)); [cu('noir',.075,.012,.12,s*.045,-.055,-.10,.004,(0,s*.5,0)) for s in(-1,1)]; [cu('chrome',.07,.004,.006,s*.11,-.058,-.42,.001,(0,s*.5,0)) for s in(-1,1)]; fil('chrome',[(-.18,0,-.08),(0,0,-.01),(.18,0,-.08)],.004,6); fil('chrome',[(0,0,-.01),(0,0,.03),(.02,0,.05),(0,0,.07)],.003,6); done('blouson')
prisme('bois_r',[(-.13,0),(.13,0),(.105,.17),(-.105,.17)],.10,bev=.012); cu('or',.03,.01,.03,0,-.055,.12,.003); prisme('bois_r',[(-.107,.165),(.107,.165),(.085,.10),(0,.085),(-.085,.10)],.108,bev=.004); [fil('or',[(.075*math.cos(a),y,.165+.085*math.sin(a)) for a in [math.pi*i/10 for i in range(11)]],.006,8) for y in(-.03,.03)]; done('sac_luxe')
cu('orange_m',.32,.19,.11,0,0,.055,.003); cu('orange_m',.33,.20,.028,0,0,.118,.003); cu('blanc',.12,.001,.05,.04,-.0955,.05,0); cu('blanc',.14,.09,.001,0,0,.133,0); done('baskets')
def tel(m): cu('noir',.05,.06,.012,0,.012,.006,.003); cu('noir',.072,.008,.148,0,.0,.086,.0035,(-.30,0,0)); cu(m,.064,.001,.136,0,-.0045,.0875,0,(-.30,0,0))
tel('ecran_b'); done('mobile'); cu('noir',.25,.010,.18,0,.0,.098,.004,(-.45,0,0)); cu('ecran_o',.232,.001,.162,0,-.0055,.0995,0,(-.45,0,0)); cu('alu',.09,.08,.01,0,.03,.005,.002); cu('alu',.03,.05,.09,0,.035,.05,.003); done('tablette')
cu('alu',.33,.23,.014,0,0,.007,.004); cu('noir',.29,.10,.002,0,.035,.0145,0); cu('noir',.10,.06,.001,0,-.07,.0145,0); cu('alu',.33,.008,.215,0,.135,.118,.003,(-.22,0,0)); cu('ecran_v',.312,.001,.195,0,.1295,.119,0,(-.22,0,0)); done('ordinateur')
[fil('noir',[(.075*math.cos(a),0,.10+.085*math.sin(a)) for a in [math.pi*i/12 for i in range(13)]],.008,8)]; [(cy('noir',.036,.03,s*.07,0,.075,'x',18,bev=.006),cy('rouge_m',.026,.034,s*.074,0,.075,'x',16,bev=.003)) for s in(-1,1)]; cu('blanc',.14,.09,.012,0,0,.006,.003); done('casque')
O=[(0,0),(.12,.01),(.17,.07),(.165,.15),(.115,.20),(.12,.26),(.15,.33),(.125,.37),(.08,.33),(.045,.31),(-.045,.31),(-.07,.35),(-.115,.40),(-.15,.36),(-.12,.27),(-.115,.20),(-.165,.15),(-.17,.07),(-.12,.01)]
prisme('rouge_m',O,.042,bev=.010); prisme('blanc',[(x*.62,.06+y*.62) for x,y in O[1:10]]+[(-.02,.24),(-.03,.08)],.046,bev=.001); cu('bois_c',.05,.022,.46,0,-.026,.50,.004); [cu('chrome',.048,.003,.003,0,-.0385,.30+i*.038*(1-i*.018),0) for i in range(13)]; prisme('bois_c',[(-.025,.72),(.025,.72),(.045,.76),(.035,.88),(-.02,.90),(-.045,.80)],.016,bev=.002,loc=(0,-.022,0)); [cy('chrome',.006,.03,(-.04 if i<3 else .045),-.022,.77+(i%3)*.04,'x',8) for i in range(6)]; [cu('noir',.075,.008,.02,0,-.025,z,.002) for z in(.13,.19,.25)]; cu('chrome',.07,.012,.03,0,-.026,.085,.003); [cu('chrome',.0012,.0012,.68,-.015+i*.006,-.041,.42,0) for i in range(6)]; done('guitare')
[cu(m,.155,.066,.020,dx,0,.011+i*.021,0) for i,(m,dx) in enumerate((('billet_b',0),('billet_r',.006),('billet_b',-.004)))]; cu('bande',.03,.068,.066,0,0,.033,0); done('devises')
cu('cuir_n',.14,.14,.02,0,0,.01,.004); cu('velours',.125,.125,.012,0,0,.019,.002); [cy('or',.017,.004,-.04+i*.04,-.04+j*.04,.027,'z',20,bev=.0008) for i in range(3) for j in range(3)]; done('pieces_or')
cu('noir',.30,.24,.055,0,0,.0275,.012); cu('ecran_b',.10,.002,.004,-.05,-.121,.03,0); cu('verre_n',.12,.002,.012,.07,-.121,.034,0); cu('noir',.15,.09,.035,0,-.0,.074,.015); [cy('acier_sombre',.011,.02,s*.035,-.02,.095,'z',12) for s in(-1,1)]; done('console')
prisme('jaune',[(-.055,0),(.055,0),(.055,.18),(.02,.235),(-.055,.235)],.075,bev=.010); cy('rouge_m',.02,.03,.030,0,.235,'z',14); cu('rouge_m',.08,.077,.09,-.005,0,.09,.001); cu('blanc',.055,.078,.03,-.005,0,.10,.001); done('bidon')
cu('noir',.13,.05,.085,0,0,.0425,.010); cu('noir',.05,.045,.03,0,0,.095,.006); cy('noir',.034,.07,.008,-.055,.043,'y',22,bev=.003); cy('verre_n',.028,.004,.008,-.092,.043,'y',20); tor('chrome',.031,.002,.008,-.090,.043,'y',22,6); cy('chrome',.007,.008,-.045,0,.089,'z',10); done('photo')
# ── mobilier (pieds au sol, face vers -y)
def hublot(z,r=.17): tor('chrome',r,.022,0,-.33,z,'y',28,8); cy('verre_n',r-.012,.03,0,-.32,z,'y',28); cu('chrome',.03,.03,.09,r+.01,-.345,z,.008)
cu('blanc',.68,.64,1.08,0,0,.54,.016); cu('alu',.66,.012,.17,0,-.322,.98,.004); hublot(.56); cu('ecran_v',.10,.004,.035,-.15,-.330,.99,0); cy('noir',.024,.02,.20,-.332,.985,'y',18); [cy('rouge' if i else 'led',.007,.006,.05+i*.03,-.330,1.0,'y',10) for i in range(3)]; cu('noir',.64,.60,.04,0,0,.015,.004); done('lave_linge')
for z in(0,.98): cu('blanc',.72,.70,.95,0,0,z+.50,.016); cu('alu',.70,.012,.15,0,-.352,z+.89,.004); tor('chrome',.22,.020,0,-.36,z+.45,'y',30,8); cy('verre_n',.21,.02,0,-.355,z+.45,'y',30); cu('ecran_o',.09,.004,.03,-.17,-.36,z+.90,0); cy('noir',.022,.02,.2,-.362,z+.89,'y',16)
done('sechoir')
cu('alu',.62,.40,1.62,0,0,.81,.012); cu('jaune',.60,.012,.34,0,-.203,1.38,.004); cu('noir',.30,.014,.12,0,-.205,1.02,.003); cu('ecran_v',.22,.004,.06,0,-.214,1.03,0); cu('noir',.24,.05,.10,0,-.21,.62,.01); cu('chrome',.05,.012,.05,.20,-.21,1.02,.002); cu('noir',.04,.004,.006,.20,-.218,1.02,0); done('changeur')
cu('blanc',.92,.52,.16,0,0,.08,.02); cu('rouge_m',.84,.46,1.50,0,0,.88,.03); cu('blanc',.86,.48,.26,0,0,1.75,.03); cu('noir',.62,.012,.40,0,-.232,1.36,.006); cu('ecran_o',.40,.004,.10,0,-.240,1.46,0); cu('ecran_v',.40,.004,.08,0,-.240,1.31,0)
for s in(-1,1): cu('noir',.06,.16,.26,s*.45,-.05,1.05,.02); cu('acier_sombre',.05,.22,.05,s*.47,-.12,1.06,.012); fil('caoutchouc' if 'caoutchouc' in A else 'pneu',[(s*.46,.05,1.62),(s*.62,-.02,1.30),(s*.66,-.05,.72),(s*.56,-.08,.46),(s*.48,-.08,.86)],.016,8)
done('pompe')
cu('acier_sombre',.62,.50,.42,0,0,.21,.03); cu('chrome',.60,.10,.06,0,-.24,.33,.012); cu('noir',.54,.30,.03,0,-.17,.05,.004); [ (cy('chrome',.032,.05,s*.14,-.24,.27),fil('noir',[(s*.14,-.26,.275),(s*.14,-.42,.255)],.013)) for s in(-1,1)]; [rev('blanc',[(0,.42),(.03,.42),(.038,.48),(.034,.48),(0,.43)],12,-.2+(i%5)*.1,-.05+.12*(i//5)) for i in range(10)]; done('expresso')
cu('alu',1.0,.85,1.95,0,0,.975,.02)
for z in(.45,1.0,1.55): cu('noir',.86,.02,.42,0,-.425,z,.01); cu('chaud',.80,.004,.05,0,-.437,z-.13,0); cu('chrome',.70,.03,.025,0,-.46,z+.17,.01); cu('ecran_o',.10,.004,.04,.36,-.437,z+.235,0)
done('four')
# baguettes debout dans leur panier, miches et viennoiseries sur plateau
rev('sac_toile',[(0,0),(.20,0),(.24,.38),(.25,.40),(.23,.38),(.19,.03),(0,.03)],20); rr=random.Random(3)
for i in range(16): a=i*2.4; q=.045*math.sqrt(i); o=boule('croute',q*math.cos(a),q*math.sin(a),.46,.028,.028,.36,8); o.rotation_euler=(rr.uniform(-.12,.12),rr.uniform(-.12,.12),0)
done('baguettes')
cu('bois_c',.60,.40,.02,0,0,.01,.004); [boule('croute',-.21+(i%4)*.14,-.11+(i//4)*.11,.055,.062,.045,.04,10) for i in range(12)]; done('croissants')
cu('bois_c',.60,.40,.02,0,0,.01,.004); [boule('croute',-.16+(i%2)*.32,-.09+(i//2)*.18,.075,.13,.085,.07,14) for i in range(4)]; [cu('mie',.16,.008,.004,-.16+(i%2)*.32,-.09+(i//2)*.18+d,.143,.001,(0,0,.5)) for i in range(4) for d in(-.02,.02)]; done('miches')
cu('blanc',.60,.40,.015,0,0,.008,.004); [ (cy(['choco','rose_m','creme'][i%3],.045,.045,-.22+(i%5)*.11,-.13+(i//5)*.13,.04,'z',16,bev=.006),boule('rouge_m',-.22+(i%5)*.11,-.13+(i//5)*.13,.072,.012,.012,.012,8)) for i in range(15)]; done('patisseries')
cy('acier_sombre',.19,.02,0,0,.01,'z',24,bev=.005); cy('chrome',.025,.68,0,0,.36); cy('bois_r',.17,.05,0,0,.73,'z',24,bev=.015); tor('chrome',.13,.010,0,0,.26,'z',20,6); done('tabouret')
[fil('bois_r',[(s*.17,-.17,0),(s*.16,-.16,.44)],.016) for s in(-1,1)]; [fil('bois_r',[(s*.18,.19,0),(s*.17,.17,.46),(s*.15,.22,.70),(s*.10,.24,.86),(0,.245,.90)],.016) for s in(-1,1)]; cy('bois_c',.20,.03,0,0,.46,'z',22,bev=.008); fil('bois_r',[(-.10,.20,.47),(-.07,.235,.74),(0,.24,.80),(.07,.235,.74),(.10,.20,.47)],.010); done('chaise_b')
cy('acier_sombre',.22,.025,0,0,.012,'z',24,bev=.006); cy('acier_sombre',.028,.70,0,0,.37); cy('marbre' if 'marbre' in A else 'blanc',.32,.028,0,0,.735,'z',30,bev=.004); tor('laiton',.322,.010,0,0,.735,'z',30,6); done('gueridon')
cu('bois_r',2.50,1.42,.20,0,0,.72,.03); cu('feutre',2.26,1.18,.03,0,0,.815,.004); [cu('bois_r',.16,.16,.64,sx*1.05,sy*.52,.32,.03) for sx in(-1,1) for sy in(-1,1)]; [cu('feutre',2.26 if h else .05,.05 if h else 1.18,.05,0 if h else s*1.12,s*.585 if h else 0,.84,.01) for h in(0,1) for s in(-1,1)]; [cy('noir',.055,.012,sx,sy*.57,.862,'z',16) for sx in(-1.1,0,1.1) for sy in(-1,1)]
for i in range(9): cc=['blanc','rouge_m','jaune','bleu_m','vert_m','noir','orange_m','rose_m','choco'][i]; boule(cc,[-.6,.5,.62,.62,.74,.74,.74,-.1,.2][i],[0,0,.04,-.04,.08,0,-.08,.35,-.31][i],.858,.029,.029,.029,14)
o=cy('bois_c',.012,1.4,-.2,-.25,.87,'x',10,.006); o.rotation_euler=(0,math.pi/2,.5); done('billard')
cu('bois_r',.86,.55,1.45,0,0,.725,.06); rev('neon_j',[(.40,0),(.415,.02),(.40,.04)],24,0,0,0); cu('neon_j',.05,.02,1.15,-.38,-.275,.72,.01); cu('neon_j',.05,.02,1.15,.38,-.275,.72,.01); cy('bois_r',.43,.54,0,0,1.42,'y',36,bev=.03); tor('neon_r',.37,.022,0,-.27,1.42,'y',36,8); cu('ecran_b',.52,.01,.26,0,-.278,1.30,.004); cu('chrome',.62,.03,.40,0,-.275,.45,.01); [cu('noir',.03,.034,.36,-.24+i*.08,-.277,.45,.004) for i in range(7)]; [cu('blanc' if i%2 else 'rouge_m',.045,.02,.02,-.22+i*.05,-.285,.92,.003) for i in range(10)]; done('jukebox')
cu('noir',.56,1.30,.22,0,0,.88,.02); cu('bleu_m',.57,1.0,.10,0,-.05,.90,.01); cu('verre_n',.50,1.14,.02,0,-.02,.995,.004,(.04,0,0)); cu('rouge_m',.62,.24,.62,0,.54,1.36,.02); cu('ecran_o',.54,.004,.50,0,.418,1.38,0); [cy('chrome',.028,.80,sx*.23,sy,.40,'z',12) for sx in(-1,1) for sy in(-.55,.55)]; cy('chrome',.012,.10,.22,-.70,.90,'y',10); done('flipper')
# portant de vêtements : tringle, cintres et habits de toutes les couleurs
for s in(-1,1): fil('chrome',[(s*.80,0,.05),(s*.80,0,1.58)],.014); fil('chrome',[(s*.80,-.26,.04),(s*.80,.26,.04)],.014); [cy('noir',.03,.03,s*.80,y,.03,'x',12) for y in(-.26,.26)]
fil('chrome',[(-.82,0,1.58),(.82,0,1.58)],.012); rr=random.Random(8); H=['denim','laine','moutarde','rouge_m','blanc','noir','vert_m','bleu_m','rose_m','creme','choco','ciel_m']
for i in range(22):
    x=-.74+i*.0705; m=H[(i*5)%12]; L=rr.uniform(.62,.98); w=rr.uniform(.17,.21); q=[(-w,1.38),(-.06,1.47),(.06,1.47),(w,1.38),(w*.96,1.44-L),(-w*.96,1.44-L)]; o=prisme(m,q,rr.uniform(.032,.05),bev=.010); o.rotation_euler=(0,0,math.pi/2+rr.uniform(-.09,.09)); o.location=(x,0,0); fil('chrome',[(x,0,1.46),(x,0,1.60)],.0025,5)
done('portant')
# mannequin en buste, veste et chapeau
cy('noir',.17,.025,0,0,.012,'z',22,bev=.006); cy('chrome',.016,.85,0,0,.43); rev('laine',[(0,.80),(.13,.80),(.17,.90),(.145,1.08),(.18,1.30),(.20,1.40),(.13,1.49),(.05,1.52),(.045,1.60),(0,1.61)],22).scale=(1,.62,1); [boule('laine',s*.205,0,1.38,.075,.075,.09,12) for s in(-1,1)]; [fil('laine',[(s*.215,0,1.36),(s*.245,-.02,1.10),(s*.225,-.07,.86)],.055,10) for s in(-1,1)]; prisme('blanc',[(-.055,1.50),(.055,1.50),(0,1.24)],.23,bev=.002); prisme('rouge_m',[(-.014,1.47),(.014,1.47),(.026,1.12),(0,1.08),(-.026,1.12)],.245,bev=.002); rev('choco',[(0,1.78),(.075,1.785),(.095,1.75),(.105,1.67),(.175,1.655),(.178,1.665),(.10,1.68)],24); cy('peau',.045,.10,0,0,1.62,'z',16); done('mannequin')
# croix de pharmacie, carotte de tabac, enseigne tournante
prisme('noir',[(-.15,-.45),(.15,-.45),(.15,-.15),(.45,-.15),(.45,.15),(.15,.15),(.15,.45),(-.15,.45),(-.15,.15),(-.45,.15),(-.45,-.15),(-.15,-.15)],.12,bev=.008)
for k in(1.0,.72,.44): 
    P=[(x*k,y*k) for x,y in ((-.125,-.425),(.125,-.425),(.125,-.125),(.425,-.125),(.425,.125),(.125,.125),(.125,.425),(-.125,.425),(-.125,.125),(-.425,.125),(-.425,-.125),(-.125,-.125),(-.125,-.425))]
    [fil('croix_v',[(a[0],s*.066,a[1]),(b[0],s*.066,b[1])],.010,6) for a,b in zip(P,P[1:]) for s in(-1,1)]
done('croix')
prisme('rouge_m',[(-.17,0),(0,-.58),(.17,0),(0,.58)],.10,bev=.012); [fil('neon_r',[(a[0],s*.055,a[1]),(b[0],s*.055,b[1])],.012,6) for a,b in zip([(-.12,0),(0,-.42),(.12,0),(0,.42)],[(0,-.42),(.12,0),(0,.42),(-.12,0)]) for s in(-1,1)]; done('carotte')
# présentoir à journaux : casiers inclinés (les unes sont posées par le décor), distributeur de bonbons
cu('acier_sombre',.95,.04,1.55,0,.16,.80,.01); [cu('acier_sombre',.95,.16,.015,0,.08-.0,.18+i*.36,.003) for i in range(4)]; [cu('acier_sombre',.95,.012,.06,0,.0,.21+i*.36,.003) for i in range(4)]
CO=['rouge_m','ciel_m','jaune','blanc','vert_m','rose_m','bleu_m','creme']
for i in range(4):
    for j in range(5): cu(CO[(i*3+j*5)%8],.165,.03,.25,-.372+j*.186,.06,.32+i*.36,.002,(-.22,0,0)); cu(CO[(i*3+j*5+3)%8],.12,.031,.10,-.372+j*.186,.058,.35+i*.36,.001,(-.22,0,0)); cu('noir',.13,.032,.02,-.372+j*.186,.034,.425+i*.36,0,(-.22,0,0))
done('journaux')
cy('rouge_m',.11,.05,0,0,.62,'z',20,bev=.01); cy('rouge_m',.03,.60,0,0,.30); cy('rouge_m',.14,.03,0,0,.015,'z',20); boule('verre_n',0,0,.80,.15,.15,.16,18); rr=random.Random(2); [boule(['rouge_m','jaune','vert_m','bleu_m','rose_m'][i%5],.11*math.cos(i*2.4)*math.sqrt(i/40),.11*math.sin(i*2.4)*math.sqrt(i/40),.70+rr.random()*.10,.019,.019,.019,8) for i in range(40)]; cy('rouge_m',.05,.04,0,0,.97,'z',16); done('bonbons')
mine=[o for o in bpy.data.objects if o.type=='MESH']
for o in bpy.data.objects: o.select_set(o in mine)
bpy.ops.export_scene.gltf(filepath='godot/assets/decor/commerces.glb',use_selection=True,export_animations=False,export_apply=True)
print(os.path.getsize('godot/assets/decor/commerces.glb')>>10,'Ko',len(mine),{o.name:len(o.data.polygons) for o in mine if len(o.data.polygons)>2500})
