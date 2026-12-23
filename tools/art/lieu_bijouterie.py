# Aurèle & Fils, joailliers : salon de vente, atelier, chambre forte
H=4.0; OR=(1,.84,.60)
sol('marbre',-8,-10,8,0); sol('parquet',-8,-16,.2,-10); sol('coffre_sol',.2,-16,8,-10); plaf('plafond',-8,-10,8,0,H); plaf('plafond',-8,-16,.2,-10,H-.6); plaf('beton_plafond',.2,-16,8,-10,H-.6)
mur('platre','z',-8.15,-16.3,0,H); mur('platre','z',8.15,-10,0,H); mur('blinde','z',8.15,-16.3,-10,H); mur('platre','x',-10.1,-8,8,H,[(-5.2,1.1,0,2.2)],e=.1); mur('blinde','z',.2,-16,-10.2,H,[(-13,1.2,0,2.2)],e=.15); mur('brique','x',-16.15,-8.3,8.3,H,[(-6.4,1.1,0,2.15)]); fini('blinde',.35,0,-10.22,8,H,-10.2,'d'); fini('blinde',.35,0,-16.0,8,H,-15.97,'d')
mur('nuit','x',.15,-8.3,8.3,H,[(-4.7,5.0,.75,2.9),(0,2.0,0,2.9),(4.7,5.0,.75,2.9)],cadre=False)
for a,b in((-7.2,-2.2),(2.2,7.2)): boite('verre',a,.75,.12,b,2.9,.16,'verre'); [fini('laiton',x-.02,.75,.02,x+.02,2.9,.26) for x in(a+.02,b-.02)]; fini('laiton',a,.73,.0,b,.76,.28)
for x in(-1.02,1.02): fini('laiton',x-.03,0,-.02,x+.03,2.9,.32)
for s in(-1,1): boite('verre',s*1.0-.015 if s<0 else s*1.0-.015,0,-.95,s*1.0+.015,2.6,0,'verre'); fini('laiton',s*.99-.03,1.0,-.9,s*.99+.03,1.5,-.86)
zone('Aurèle & Fils',-8,-10,8,0,'bijou'); zone('Atelier',-8,-16,.2,-10,'atelier'); zone('Chambre forte',.2,-16,8,-10,'coffre'); zone('Ruelle',-14,-22,14,-16.3,'ruelle')
# ── lambris, corniche, pilastres
CO=[(0,-.42),(.04,-.42),(.05,-.34),(.12,-.28),(.13,-.18),(.22,-.10),(.26,0)]
for A,B in(((-8,H,-10),(8,H,-10)),((-8,H,0),(-8,H,-10)),((8,H,-10),(8,H,0)),((8,H,0),(-8,H,0))): moulure(0,'marbre_blanc',A,B,CO); moulure(0,'laiton',(A[0],A[1]-.42,A[2]),(B[0],B[1]-.42,B[2]),[(0,-.03),(.02,-.02),(.02,0),(0,.01)])
for s in(-1,1): X=8*s; a,b=sorted((X,X-.05*s)); fini('boiserie',a,0,-10,b,1.1,0,'d'); P=((X,0,0),(X,0,-10)) if s<0 else ((X,0,-10),(X,0,0)); moulure(0,'laiton',*P,[(.05,1.10),(.08,1.12),(.08,1.16),(0,1.18)])
fini('boiserie',-8,0,-10,-5.8,1.1,-9.95,'d'); fini('boiserie',-4.6,0,-10,8,1.1,-9.95,'d'); moulure(0,'laiton',(-4.6,0,-10),(8,0,-10),[(.05,1.10),(.08,1.12),(.08,1.16),(0,1.18)])
for i,x in enumerate((-2.2,2.2)): 
    a,b=(x-.28,x+.28); fini('colonne',a,1.18,-10,b,3.5,-9.88,'ud'); fini('laiton',a-.03,3.42,-10,b+.03,3.5,-9.85)
fini('rideau',-2,1.2,-9.97,2,1.21,-9.96) if 0 else None
tableau(0,(-7.95,2.35,-3.0),(1,0,0),1.0,1.6,3); M['butin']+=[dict(k='toile',x=-7.93,y=2.35,z=-7.0,r=pi/2,i=1),dict(k='toile',x=7.93,y=2.35,z=-5.0,r=-pi/2,i=5)]; [applique(0,s*7.95,2.5,z,-s,0,20) for s in(-1,1) for z in((-1.4,-4.9,-9.0) if s<0 else (-1.4,-3.0,-7.4))]
# plafond : lustre et gorges lumineuses
for x in(-5.0,5.0):
    for z in(-2.6,-6.6): dalle(x,3.94,z,1.5,1.5,46,(1,.90,.76))
fini('tapis',-1.3,0,-6.2,1.3,.012,-.9,'d')
def lustre(x,y,z,R):
    tube(0,'laiton',[(x,H,z),(x,y+.5,z)],.014,8); tour(0,'laiton',(x,H,z),[(0,-.10),(.08,-.08),(.14,0)],18); tour(0,'laiton',(x,y+.3,z),[(0,-.4),(.05,-.34),(.09,-.2),(.04,-.05),(.07,.08),(.02,.25)],18)
    tour(0,'laiton',(x,y,z),[(R-.02,-.03),(R+.02,-.03),(R+.03,0),(R+.02,.03),(R-.02,.03),(R-.02,-.03)],40)
    for i in range(10):
        q=2*pi*i/10; X,Z=x+R*sin(q),z+R*cos(q); t=np.linspace(0,1,8); tube(0,'laiton',[(x+R*k*sin(q),y+.10-.16*sin(k*pi),z+R*k*cos(q)) for k in t],.010,6); tour(0,'marbre_blanc',(X,y+.03,Z),[(.016,0),(.016,.09),(0,.092)],8); tour(0,'globe',(X,y+.13,Z),[(0,0),(.018,.025),(.02,.045),(0,.11)],8)
        for k in range(1,8): v=q+2*pi/10*k/8; tour(0,'verre_perle',(x+R*sin(v),y-.05-.10*sin(k/8*pi),z+R*cos(v)),[(0,-.02),(.015,0),(0,.02)],5)
    lueur(x,y+.05,z,120,(1,.74,.46),.35)
lustre(0,2.75,-4.0,.62)
# ── vitrines : deux ailes, deux îlots, les fenêtres
g=['bague','bague_saphir','bague','bague_emeraude']; mo=['montre','montre_or']; co=['collier','collier_rubis']
def ligne(L,k,n,b=0): return [(k[i%len(k)],-L/2+.18+(L-.36)*i/(n-1),b) for i in range(n)]
for s in(-1,1):
    r=pi/2 if s<0 else -pi/2
    vitrine(s*6.4,-2.6,2.3,r,ligne(2.3,mo,7,.08)+ligne(2.3,g,7,-.14)); vitrine(s*6.4,-5.4,2.3,r,ligne(2.3,co,4,-.05)+[(g[i],-.76+.5*i,.18) for i in range(4)]); vitrine(s*6.4,-8.1,2.2,r,ligne(2.2,g[::-1],8,-.12)+ligne(2.2,mo[::-1],6,.10))
vitrine(-2.9,-3.6,1.5,pi/2,[('collier_rubis',-.45,0),('diamants',0,.1),('collier',.45,0),('bague_emeraude',0,-.14)]); vitrine(2.9,-3.6,1.5,pi/2,[('montre_or',-.5,0),('montre',-.25,.1),('diamants',.05,-.05),('collier_rubis',.45,0)])
for i,x0 in enumerate((-7.2,2.2)):
    fini('comptoir',x0,0,-.80,x0+5,.70,-.02,'d'); fini('velours',x0,.70,-.80,x0+5,.74,-.02); fini('laiton',x0,.69,-.82,x0+5,.745,-.80); bloc(x0,0,-.80,x0+5,.74,0)
    for j in range(9): k=(co+mo+g)[(j*3+i)%8]; M['butin'].append(dict(k=k,x=round(x0+.4+j*.525,3),y=.74,z=-.38-(.12 if j%2 else 0),r=0))
    lueur(x0+2.5,2.6,-.4,30,OR,.08); fini('laiton',x0+.2,2.78,-.46,x0+4.8,2.81,-.40)
# ── comptoir de vente, au fond
fini('comptoir',-1.9,0,-8.5,1.9,.98,-7.9,'d'); fini('plateau',-1.98,.98,-8.56,1.98,1.03,-7.84); fini('laiton',-1.9,.10,-7.9,1.9,.14,-7.88); bloc(-1.95,0,-8.55,1.95,1.03,-7.85); M['caisses']=[dict(x=.9,y=1.03,z=-8.22,r=pi)]; poser('lampe_bureau',-1.35,1.03,-8.25,0,0); lueur(-1.35,1.28,-8.2,12,(1,.76,.44),.05)
tour(0,'laiton',(0,2.45,-9.98),[(0,.03),(.44,.03),(.50,0),(.55,.05),(.52,.09),(.44,.06)],40,'z') if 0 else None
fini('noir',-1.8,1.9,-9.99,1.8,2.75,-9.94); panneau('ens_bijou',-1.75,1.75,2.05,2.60,-9.93); lueur(0,2.95,-9.6,20,OR,.05)
bouquet('plante',-7.5,-9.5); bloc(-7.75,0,-9.75,-7.25,1.2,-9.25); bouquet('plante',7.5,-9.5); bloc(7.25,0,-9.75,7.75,1.2,-9.25); bouquet('fauteuil',3.6,-9.0,-.3); bloc(3.1,0,-9.5,4.1,.6,-8.5)
# ── l'atelier : établis, coffre de travail, vidéosurveillance
dalle(-4,3.34,-13,2.4,.26,40,(1,.95,.86)); surete(2,-1.0,-15.6,0,type='mecanique'); 
for x in(-7.4,): fini('bois',-8.0,.86,-14.2,-7.2,.92,-11.2); fini('comptoir',-7.95,0,-14.15,-7.25,.86,-11.25,'d'); bloc(-8,0,-14.2,-7.2,.92,-11.2)
for z in(-13.6,-12.4): poser('lampe_bureau',-7.7,.92,z,pi/2,0); lueur(-7.6,1.16,z,11,(1,.80,.5),.04)
M['butin']+=[dict(k='diamants',x=-7.5,y=.92,z=-13.2,r=pi/2),dict(k='bague',x=-7.45,y=.92,z=-12.8,r=pi/2),dict(k='montre_or',x=-7.45,y=.92,z=-12.0,r=pi/2),dict(k='collier',x=-7.6,y=.92,z=-11.6,r=pi/2)]
fini('comptoir',-4.4,.72,-16.0,-2.6,.77,-15.2); fini('comptoir',-4.4,0,-16,-4.35,.72,-15.2); fini('comptoir',-2.65,0,-16,-2.6,.72,-15.2); bloc(-4.4,0,-16,-2.6,.77,-15.2); M['props']+=[dict(k='pc',x=-3.8,y=.77,z=-15.65,r=0),dict(k='l_enregistreur',x=-2.95,y=.77,z=-15.65,r=0),dict(k='chaise',x=-3.5,y=0,z=-14.5,r=.3),dict(k='l_alarme',x=-4.2,y=1.3,z=-10.24,r=pi)]; pt('enregistreur',-2.95,-14.7,pi); M['points']['alarme']=[-4.2,0,-10.8,0]
M['props'].append(dict(k='armoire',x=-7.6,y=0,z=-10.7,r=pi/2)); bloc(-7.95,0,-11,-7.3,1.3,-10.4)
# ── la chambre forte
dalle(4.2,3.34,-13.1,2.6,.5,56,(.84,.92,1)); surete(3,2.4,-15.5,0,type='electronique'); surete(3,4.9,-15.5,0,type='mecanique'); surete(2,7.5,-12.2,-pi/2,type='annexe'); 
fini('zinc',5.9,.84,-10.75,7.9,.90,-10.25); [fini('zinc',x-.03,0,z-.03,x+.03,.84,z+.03,'du') for x in(5.95,7.85) for z in(-10.7,-10.3)]; bloc(5.9,0,-10.75,7.9,.9,-10.25); M['butin']+=[dict(k='lingot',x=round(6.2+.24*i,3),y=.90,z=-10.5,r=pi/2) for i in range(6)]
M['gates']['arriere']=dict(x0=-6.95,y0=0,z0=-16.25,x1=-5.85,y1=2.15,z1=-16.05); pt('porte',-6.4,-16.15,0); M['gates']['chambre']=dict(x0=.05,y0=0,z0=-13.6,x1=.35,y1=2.2,z1=-12.4); M['points']['chambre']=[-.6,0,-13,pi/2]; bande=0
# ── caméras
cam(-7.7,3.6,-.3,2.4); cam(7.7,3.6,-9.7,-.8); cam(-7.7,3.1,-15.7,.7); cam(.6,3.1,-10.5,2.4)
# ── rue, façade, voisins
rue(0,0); fini('nuit',-8.4,2.9,.28,8.4,3.85,.44); panneau('ens_bijou',-3.0,3.0,2.93,3.82,.45); [fini('laiton',-8.45,y,.25,8.45,y+.045,.48) for y in(2.87,3.85)]; fini('pierre',-8.3,H,-16.3,8.3,4.6,.28,'d'); fini('immeuble',-8.3,4.6,-16.3,8.3,19,.28,'d'); fini('pierre',-8.5,4.4,.2,8.5,4.6,.5)
for x in(-2.0,2.0): applique(0,x,2.1,.30,0,1,24)
for x0,x1,h,m in((-26,-8.4,15,'bleu'),(8.4,26,22,'rouge')): fini('pierre',x0,0,-16.3,x1,4,.25,'d'); fini('immeuble',x0,4,-16.3,x1,h,.25,'d'); fini('pierre',x0,4,.2,x1,4.25,.45); bloc(x0,0,-16.3,x1,4,.25,'mur'); [ (fini('noir',a,.3,.24,a+3.0,3.0,.30,'n'),quad(0,'globe' if k%2 else 'eau',[(a+.15,.5,.31),(a+2.85,.5,.31),(a+2.85,2.6,.31),(a+.15,2.6,.31)]),fini(m,a-.1,2.7,.3,a+3.1,2.95,1.1)) for k,a in enumerate(np.arange(x0+1.2,x1-3,4.4))]
sol('asphalte',-26,-22,26,-16.3); [fini('brique',a,0,-22.6,b,h,-22,'d') for a,b,h in((-26,-6,9),(-6,8,12),(8,26,8))]; limite(-26,-22.4,26,-22); limite(-14.6,-22,-14.2,-16.3); limite(14.2,-22,14.6,-16.3); limite(-14.6,-16.3,-14.2,0); limite(14.2,-16.3,14.6,0)
meuble('poubelle',-3.9,-16.85,pi,0,(.8,1.15,.9)); lueur(-6.4,2.55,-16.75,240,(1,.68,.36),.10); lueur(-10.5,3.6,-21.6,330,(1,.72,.42),.10); tour(0,'globe',(-10.5,3.6,-21.85),[(0,-.1),(.08,0),(0,.1)],10); tour(0,'globe',(-6.4,2.6,-16.45),[(0,-.08),(.08,0),(0,.08)],10); lueur(8,3.6,-21.6,330,(1,.68,.36),.10); tour(0,'globe',(8,3.6,-21.85),[(0,-.1),(.08,0),(0,.1)],10)
pt('entree',0,2.4,pi); pt('dehors',3.2,3.0,pi); pt('arriere',-6.4,-17.8,0); pt('caissier',.2,-9.2,0); pt('devant',.2,-7.0,pi); pt('bouton',-.9,-9.0,0); pt('garde',1.7,-1.4,pi); pt('coffre',2.4,-14.4,pi); pt('sortie_ruelle',-11.5,-19.2,-pi/2); pt('sortie_moto',-9.6,-19.4,pi/2); pt('sortie_voiture',3,-19.4,pi/2); pt('sortie_rue',6.0,5.8,pi/2); pt('police1',-11,6,1.2); pt('police2',10,7,-1.2); pt('police3',12.5,-19.5,-pi/2)
for x,z in((-4.6,-2.8),(4.6,-5.2),(-4.7,-7.6),(1.4,-5.4),(4.5,-1.7),(-1.6,-6.4)): M['pnj'].append([x,z])
M['bornes']=[-15,-23,15,15]
