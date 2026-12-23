# ───────── HALL
G0='marbre_blanc'
CO=[(0,-.75),(.05,-.75),(.05,-.66),(.10,-.62),(.10,-.50),(.16,-.44),(.22,-.34),(.24,-.26),(.32,-.24),(.32,-.16),(.40,-.10),(.44,0)]      # grande corniche
def corniche(g,m,x0,z0,x1,z1,y,k=1.,prof=CO):
    p=[(a*k,h*k) for a,h in prof]
    moulure(g,m,(x0,y,z0),(x1,y,z0),p); moulure(g,m,(x1,y,z1),(x0,y,z1),p); moulure(g,m,(x0,y,z1),(x0,y,z0),p); moulure(g,m,(x1,y,z0),(x1,y,z1),p)
corniche(0,G0,-13.85,-3.85,13.85,19.75,8.72)
corniche(0,'laiton',-13.85,-3.85,13.85,19.75,8.02,.16)
# denticules sous la corniche
for i in range(92): x=-13.7+i*.3; cube(0,G0,x,8.24,-3.85,x+.15,8.40,-3.70); cube(0,G0,x,8.24,19.6,x+.15,8.40,19.75)
for i in range(78): z=-3.7+i*.3; cube(0,G0,-13.85,8.24,z,-13.70,8.40,z+.15); cube(0,G0,13.70,8.24,z,13.85,8.40,z+.15)
# caissons : poutres moulurées, 2e retrait, filet d'or, rosace
XS=list(range(-14,15,4)); ZS=list(range(-4,21,4)); LAM={(round(l['x']),round(l['z'])) for l in M['lamps'] if l['y']>8}
for x in XS: cube(0,'plafond_hall',x-.20,8.58,-4,x+.20,9,20,'u'); cube(0,'laiton',x-.06,8.565,-4,x+.06,8.58,20,'u')
for z in ZS: cube(0,'plafond_hall',-14,8.58,z-.20,14,9,z+.20,'u'); cube(0,'laiton',-14,8.565,z-.06,14,8.58,z+.06,'u')
for i in range(len(XS)-1):
    for j in range(len(ZS)-1):
        x0,x1,z0,z1=XS[i]+.2,XS[i+1]-.2,ZS[j]+.2,ZS[j+1]-.2; cx,cz=(x0+x1)/2,(z0+z1)/2; l=(cx,cz) in LAM
        p=[(0,-.22),(.05,-.22),(.09,-.17),(.16,-.13),(.18,-.09),(.26,-.07),(.30,0)]; corniche(0,'plafond_hall',x0,z0,x1,z1,9,1,p); corniche(0,'laiton',x0,z0,x1,z1,8.79,.35,[(0,-.12),(.08,-.08),(.08,-.02),(0,0)])
        if not l:
            tour(0,'laiton',(cx,8.995,cz),[(0,-.16),(.06,-.15),(.10,-.09),(.14,-.10),(.20,-.05),(.23,0)],20)
            for k in range(12):
                a=2*pi*k/12; t=np.linspace(0,1,6); V=np.array([[(cx+(.22+.55*q)*sin(a)+u*.12*sin(pi*(q*.9+.08))*cos(a),8.985-.09*sin(q*pi)-.02*u*u,cz+(.22+.55*q)*cos(a)-u*.12*sin(pi*(q*.9+.08))*sin(a)) for u in(1,0,-1)] for q in t]); patch(0,'laiton' if k%2 else 'plafond_hall',V,normales(V,False))
# lambris et pilastres des murs latéraux
for s in(-1,1):
    X=13.85*s
    for a,b in [(-3.85,1),(3.6,10.9),(13.1,19.75)] if s<0 else [(-3.85,1),(3.6,11.25),(12.75,19.75)]:
        cube(0,'boiserie',min(X,X-.05*s),.0,a,max(X,X-.05*s),1.14,b,'d'); P=((X,0,b),(X,0,a)) if s<0 else ((X,0,a),(X,0,b)); moulure(0,'laiton',*P,[(.05,1.14),(.09,1.15),(.10,1.20),(.05,1.23),(0,1.24)]); moulure(0,'plateau',*P,[(.10,0),(.10,.16),(.07,.20),(.05,.22)])
    for z in(-3.4,3.35 if s>0 else 3.3,4.5+0*s,10.0,15.5,19.35):
        if z in(3.35,3.3) or (z==10 and 0): continue
        w=.34; x0,x1=sorted((X,X-.16*s)); cube(0,'colonne',x0,1.24,z-w,x1,7.75,z+w,'ud'); 
        for q in(-.2,0,.2): x2,x3=sorted((X-.16*s,X-.185*s)); cube(0,'colonne',x2,1.7,z+q-.055,x3,7.4,z+q+.055)
        x0,x1=sorted((X,X-.24*s)); cube(0,'laiton',x0,7.52,z-w-.05,x1,7.60,z+w+.05); cube(0,G0,x0,7.60,z-w-.07,x1,7.92,z+w+.07); cube(0,G0,x0,1.24,z-w-.05,x1,1.48,z+w+.05)
        applique(0,X-.19*s,3.3,z,-s,0,34)
    tableau(0,(X-.0*s,3.05,7.3),(-s,0,0),1.35,2.5,0 if s<0 else 3); tableau(0,(X,3.05,17.5 if s<0 else 17.6),(-s,0,0),1.35,2.5,1 if s<0 else 5)
    for z,l in((1.6,1.15),(12.6,1.15)) if s<0 else ((1.6,1.15),(10.9-0.9,0)):   # étendards
        if not l: continue
        zz=np.linspace(-l/2,l/2,13); yy=np.linspace(0,1,7); V=np.array([[(X-s*(.10+.035*sin(k*9+q*2)+.02*q),7.6-3.4*(1-q),z-s*k*-1*1.) for k in zz] for q in yy]); 
        if s>0: V=V[:,::-1]
        U=np.dstack([np.tile(np.linspace(0,1,13),(7,1)),np.tile(yy[:,None],(1,13))]); n=np.cross(V[0,1]-V[0,0],V[1,0]-V[0,0]); V=V if n[0]*-s>0 else V[:,::-1]; patch(0,'etendard',V,normales(V,False),U); tube(0,'laiton',[(X-s*.10,7.62,z-l/2-.1),(X-s*.10,7.62,z+l/2+.1)],.022,8)
        for q in(-1,1): a=np.linspace(-pi/2,pi/2,7); tour(0,'laiton',(X-s*.10,7.62,z+q*(l/2+.12)),[(.045*cos(t),.045*sin(t)) for t in a],12)
# bandeau de la galerie, moulures, consoles, lettres (posées dans le jeu)
moulure(0,G0,(-14,4.62,-.96),(14,4.62,-.96),[(0,-.40),(.04,-.40),(.04,-.34),(.07,-.32),(.07,-.10),(.12,-.06),(.14,0)]); moulure(0,'laiton',(-14,4.62,-.88),(14,4.62,-.88),[(0,-.045),(.02,-.04),(.02,-.015),(0,-.01)])
for i in range(15): x=-13+i*13/7; cube(0,G0,x-.12,3.98,-1.7,x+.12,4.25,-.98); cube(0,G0,x-.10,3.80,-1.35,x+.10,3.98,-1.0)
# horloge de la galerie
tour(0,'laiton',(0,5.55,-.92),[(.0,-.14),(.62,-.14),(.70,-.08),(.72,.0),(.68,.05),(.60,.06)],48,'z'); tour(0,'laiton',(0,5.55,-.92),[(.60,.06),(.585,.04)],48,'z')
a=np.linspace(0,2*pi,49); V=np.array([[(r*sin(-t+pi),5.55+r*cos(-t+pi),-.875) for t in a] for r in(.59,.001)]); U=np.dstack([.5+(V[...,0])/1.2,.5+(V[...,1]-5.55)/1.2]); n=np.cross(V[0,1]-V[0,0],V[1,0]-V[0,0]); V,U=(V,U) if n[2]>0 else (V[:,::-1],U[:,::-1]); patch(0,'cadran',V,None,U)
for s in(-1,1): t=np.linspace(0,1,14); tube(0,'laiton',[(s*(.70+.62*q),5.0-.32*q+.24*sin(q*pi*1.4),-.93) for q in t],np.linspace(.06,.02,14),8)
# marqueterie autour de la fontaine et frises de marbre noir
def anneau(g,m,x,y,z,r0,r1,n,uv): a=np.linspace(0,2*pi,n+1); V=np.array([[(x+r*sin(t),y,z+r*cos(t)) for t in a] for r in(r1,(r0+r1)/2,r0)]); patch(g,m,V,None,uv(V))
anneau(0,'rosace',0,.006,9,1.5,3.7,64,lambda V:np.dstack([.5+V[...,0]/7.42,.5-(V[...,2]-9)/7.42]))
def bande(g,m,x0,z0,x1,z1,y): quad(g,m,[(x0,y,z0),(x0,y,z1),(x1,y,z1),(x1,y,z0)])
for a,b,m,y in((.35,.75,'plateau',.004),(.78,.82,'laiton',.005),(.28,.32,'laiton',.005)):
    X0,X1,Z0,Z1=-13.75,13.75,.55,19.7; bande(0,m,X0+a,Z0+a,X1-a,Z0+b,y); bande(0,m,X0+a,Z1-b,X1-a,Z1-a,y); bande(0,m,X0+a,Z0+b,X0+b,Z1-b,y); bande(0,m,X1-b,Z0+b,X1-a,Z1-b,y)
# fontaine : bassin, eau, piédestal (la statue est posée par le jeu)
tour(0,'plateau',(0,0,9),[(1.72,0),(1.72,.14),(1.66,.16)],48); tour(0,G0,(0,0,9),[(1.62,.16),(1.60,.20),(1.44,.30),(1.40,.44),(1.46,.56),(1.60,.62),(1.62,.67),(1.60,.72),(1.52,.75),(1.40,.75),(1.36,.72),(1.34,.60)],64)
a=np.linspace(0,2*pi,49); V=np.array([[(r*sin(t),.63,9+r*cos(t)) for t in a] for r in(1.36,.7,.3)]); patch(0,'eau',V)
tour(0,G0,(0,0,9),[(.62,.4),(.62,.66),(.56,.70),(.48,.76),(.46,1.25),(.50,1.31),(.58,1.34),(.58,1.42),(0,1.42)],8); tour(0,'laiton',(0,0,9),[(.50,.80),(.505,.80),(.505,.86),(.48,.87)],8)
for i in range(8): q=2*pi*(i+.5)/8; tour(0,'laiton',(.47*sin(q),1.02,9+.47*cos(q)),[(.0,-.05),(.06,-.03),(.06,.03),(0,.05)],10)
# grand lustre au-dessus de la fontaine
def lustre(x,y,z,R):
    tube(0,'laiton',[(x,9,z),(x,8.2,z),(x,y+1.2,z)],.022,8); tour(0,'laiton',(x,8.62,z),[(0,-.12),(.10,-.10),(.22,.0),(.24,.06),(.24,.1)],24); a=np.linspace(-pi/2,pi/2,9); tour(0,'laiton',(x,y+1.15,z),[(.02,-.3),(.09,-.22),(.14,-.1),(.14,0),(.06,.14),(.02,.3)],20); tour(0,'laiton',(x,y,z),[(0,-.55),(.03,-.5),(.10,-.38),(.05,-.25),(.16,-.05),(.18,.1),(.06,.25),(.035,.5),(.035,1)],20)
    for r,h,n in((R,.0,16),(R*.62,.62,10)):
        tour(0,'laiton',(x,y+h,z),[(r-.03,-.05),(r+.03,-.05),(r+.045,0),(r+.03,.05),(r-.03,.05),(r-.03,-.05)],48)
        for i in range(n):
            q=2*pi*i/n; X,Z=x+r*sin(q),z+r*cos(q)
            if i%2==0: t=np.linspace(0,1,12); tube(0,'laiton',[(x+r*k*sin(q),y+h+.05-.34*sin(k*pi)*(1-k*.3)+.06*k,z+r*k*cos(q)) for k in t],.018,6)
            tour(0,'laiton',(X,y+h+.05,Z),[(.02,0),(.07,.04),(.072,.06),(.025,.065),(.025,.10)],12); tour(0,G0,(X,y+h+.15,Z),[(.022,0),(.022,.12),(0,.125)],10); tour(0,'globe',(X,y+h+.275,Z),[(0,0),(.022,.03),(.026,.055),(.014,.10),(0,.14)],10)
            for k in range(3): tour(0,'verre_perle',(X,y+h-.08-.085*k,Z),[(0,-.04),(.026-.004*k,0),(0,.04)],6)
        t=np.linspace(0,1,9)
        for i in range(n):     # guirlandes de cristal
            q0,q1=2*pi*i/n,2*pi*(i+1)/n
            for k in t[1:-1]: q=q0+(q1-q0)*k; tour(0,'verre_perle',(x+r*sin(q),y+h-.10-.16*sin(k*pi),z+r*cos(q)),[(0,-.025),(.02,0),(0,.025)],5)
        PONCT.append((x,y+h+.15,z,160 if h==0 else 90,(1,.72,.42),.5))
lustre(0,5.7,9,1.55)
# guichets : montants, bandeau, lampes de banquier, plaques
for i in range(11): x=-9+1.8*i; cube(0,'laiton',x-.03,1.12,-.05,x+.03,2.14,.01); tour(0,'laiton',(x,2.14,-.02),[(0,0),(.05,0),(.05,.03),(.02,.05),(.035,.09),(0,.13)],12)
cube(0,'laiton',-9,2.08,-.06,9,2.15,.02); cube(0,'laiton',-9,1.12,-.07,9,1.16,.03)
for i in range(10):
    x=-8.1+1.8*i; cube(0,'boiserie',x-.80,.22,.44,x+.80,.98,.475); cube(0,'laiton',x-.32,1.125,.10,x+.32,1.135,.34); poser('lampe_bureau',x+.58,1.12,-.22,pi)
for x in(-9.2,9.2): pass
moulure(0,'plateau',(-9.04,1.12,.45),(9.04,1.12,.45),[(0,-.14),(.05,-.10),(.06,-.05),(.09,-.04),(.09,0)])
# porte d'entrée : vantaux vitrés ouverts, imposte
for s in(-1,1): cube(0,'laiton',s*1.93-.04,0,18.75,s*1.93+.04,3.3,18.83); cube(0,'laiton',s*1.93-.04,0,19.7,s*1.93+.04,3.3,19.78); cube(0,'laiton',s*1.93-.04,0,18.75,s*1.93+.04,.25,19.78); cube(0,'laiton',s*1.93-.04,3.18,18.75,s*1.93+.04,3.3,19.78); cube(0,'laiton',s*1.93-.05,1.0,19.2,s*1.93+.05,1.06,19.7)
for x0,x1 in[(-12.8,-8.2),(-7.2,-3.2),(3.2,7.2),(8.2,12.8)]:  # encadrements des baies
    for s,z in((-1,19.75),(1,20.25)):
        P=(lambda a,b:((b,0,z),(a,0,z))) if s<0 else (lambda a,b:((a,0,z),(b,0,z))); moulure(0,'pierre',*[(p[0],5.6,p[2]) for p in P(x0-.2,x1+.2)],[(0,0),(.10,.02),(.10,.16),(.16,.22),(.16,.28),(0,.30)]); cube(0,'pierre',x0-.2,0,min(z,z+.09*s),x0,5.6,max(z,z+.09*s),'d'); cube(0,'pierre',x1,0,min(z,z+.09*s),x1+.2,5.6,max(z,z+.09*s),'d')
# galerie : tableaux entre les portes, appliques
for x,i in((-5.2,4),(3.9,6),(-12.4,2),(12.0,7)): tableau(0,(x,6.5,-3.85),(0,0,1),1.0,1.75,i)
for x in(-6.8,-3.2,2.4,5.6): applique(0,x,6.6,-3.85,0,1,22)
# ───────── ÉTAGE ET BUREAUX
for d in M['deco']: poser(d['k'],d['x'],d['y'],d['z'],d['r'],**({'L':5.4 if d['x']<18 else 3.5} if d['k']=='biblio' else {}))
bande(0,'tapis',14.6,-16.8,21.4,-9.8,4.606); 
for a in((14.5,-16.9,21.5,-16.8),(14.5,-9.8,21.5,-9.7),(14.5,-16.8,14.6,-9.8),(21.4,-16.8,21.5,-9.8)): bande(0,'laiton',*a,4.607)
tableau(0,(18.0,6.75,-19.75),(0,0,1),1.5,2.4,2); tableau(0,(23.75,6.5,-12.5),(-1,0,0),1.2,2.1,0); tableau(0,(23.75,6.4,-17),(-1,0,0),1.0,1.8,5)
for z in(-15,-10): applique(0,23.75,6.5,z,-1,0,20)
poser('lampe_bureau',17.3,4.6+.78,-13.8,pi)
for x,z in((-20,-16.6),(-10,-11.6),(-5,-16.6)): poser('lampe_bureau',x+.8,5.38,z,0)
tableau(0,(23.75,6.4,4.3),(-1,0,0),1.0,1.9,7); tableau(0,(23.75,6.4,12),(-1,0,0),1.2,2.2,3); tableau(0,(19,6.5,19.75),(0,0,-1),1.2,2.2,1)
tableau(0,(-23.75,6.4,-12),(1,0,0),1.2,2.2,6); tableau(0,(-14.5,6.4,-19.75),(0,0,1),1.2,2.2,4)
# salon privé
tableau(0,(-23.75,2.4,17.4),(1,0,0),1.1,2.0,6); tableau(0,(-23.75,2.4,6.6),(1,0,0),1.1,2.0,2); tableau(0,(-17.5,2.4,4.15),(0,0,1),1.1,2.0,3); 
for z in(9.6,14.4): applique(0,-23.75,2.4,z,1,0,20)
for z in(7,10,14.5,17.5): poser('lampe_bureau',-21.3,.78,z,0)
# poste de sécurité : mur d'écrans
tableau(0,(23.75,2.15,13.6),(-1,0,0),4.6,2.5,0,'ecrans','noir',.06); cube(0,'metal',23.2,0,11,23.75,.82,16.2,'d'); PONCT.append((22.9,2.1,13.6,30,(.35,.9,.85),.6)); tableau(0,(14.15,1.9,16.5),(1,0,0),1.4,.9,0,'ecrans','noir',.04)
# archives et arrière-guichets : étagères de dossiers
for x0,x1 in((-8.8,-1.4),): 
    for y in(.1,.75,1.4,2.05): cube(0,'metal',x0,y,-19.7,x1,y+.03,-19.2); r=np.random.default_rng(int(y*100)); [cube(0,'carton' if r.random()<.75 else 'bleu',x0+.1+i*.46,y+.03,-19.65,x0+.1+i*.46+.38,y+.03+.24+.14*r.random(),-19.28) for i in range(15) if r.random()<.85]
    for x in(x0,(x0+x1)/2,x1): cube(0,'metal',x-.03,0,-19.72,x+.03,2.5,-19.18,'d')
# local technique : armoires électriques, chemins de câbles
for z in(-17.5,-16.2,-14.9): cube(0,'zinc',-22.62,.15,z-.55,-22.58,2.0,z+.55); cube(0,'jaune',-22.585,1.45,z-.10,-22.575,1.62,z+.10); [tour(0,['vert','rouge','globe'][k],(-22.57,1.8,z-.2+.2*k),[(.03,0),(.03,.015),(0,.03)],10,'x') for k in range(3)]
for i in range(5): tube(0,['rouge','noir','bleu','noir','jaune'][i],[(-23.2+.12*i,2.1,-16),(-23.2+.12*i,3.6,-16),(-23.2+.12*i,3.98,-15.6),(-23.2+.12*i,4.05,-14),(-23.2+.12*i,4.05,-6.2)],.022,6)
cube(0,'zinc',-23.4,3.95,-15.8,-22.5,3.98,-6.2)
# ───────── SOUS-SOL
S=-5; PL=-.8
# porte ronde : huisserie en acier et laiton, boulons
for s,x in((1,-3.55),(-1,-4.45)):
    AA=dict(a0=-.02,a1=2*pi+.02); P=[(1.70,0),(1.74,.10*s),(1.95,.16*s),(2.02,.10*s),(2.05,.07*s),(2.40,.07*s),(2.44,0)]
    a=np.linspace(0,2*pi,73)
    for i in range(len(P)-1):
        (r0,h0),(r1,h1)=P[i],P[i+1]; V=np.array([[(x+h,max(S+.002,-3.28+r*cos(t)),5+r*sin(t)) for t in a] for r,h in((r0,h0),(r1,h1))]); V=V[:,::-1] if s>0 else V; patch(1,'laiton' if i in(1,2) else 'blinde',V,normales(V,True) if i<5 else None)
    for i in range(28):
        q=2*pi*(i+.5)/28; y=-3.28+2.22*cos(q)
        if y>S+.1: tour(1,'laiton',(x+.07*s,y,5+2.22*sin(q)),[(.055,0),(.055,.03*s),(.03,.05*s),(0,.052*s)][::1 if s>0 else -1],10,'x')
a=np.linspace(0,2*pi,73); V=np.array([[(x,max(S+.002,-3.28+1.70*cos(t)),5+1.70*sin(t)) for t in a] for x in(-4.45,-3.55)]); V=V[::-1]; patch(1,'blinde',V,normales(V,True))
# salle des coffres : portiques d'acier, rampes de lumière, tuyaux, chemins de câbles
for x in range(-30,-4,4):
    cube(1,'blinde',x-.16,PL-.30,-12,x+.16,PL,14); cube(1,'zinc',x-.22,PL-.33,-12,x+.22,PL-.30,14)
    for z,s in((-11.85,1),(13.85,-1)): cube(1,'blinde',x-.16,S,min(z,z+.22*s),x+.16,PL,max(z,z+.22*s),'d')
for x in(-28,-24,-20,-16,-12,-8):
    for z,s in((-11.84,1),(13.84,-1)): cube(1,'zinc',x-.09,S+2.55,min(z,z+.07*s),x+.09,PL-.35,max(z,z+.07*s)); V=[(x-.05*s,S+2.6,z+.075*s),(x+.05*s,S+2.6,z+.075*s),(x+.05*s,PL-.4,z+.075*s),(x-.05*s,PL-.4,z+.075*s)]; quad(1,'lampe',V); PONCT.append((x,PL-.9,z+.4*s,26,(.80,.90,1),.3))
for z in(-2.0,4.0): cube(1,'zinc',-31.8,PL-.44,z-.22,-4.5,PL-.41,z+.22); [tube(1,m,[(-31.8,PL-.38,z+q),(-18,PL-.38,z+q),(-4.6,PL-.38,z+q)],.028,6) for m,q in(('noir',-.14),('rouge',-.07),('noir',0),('bleu',.07),('noir',.14))]
for z in(-6.2,8.2): tube(1,'rouge',[(-31.8,PL-.16,z),(-18,PL-.16,z),(-4.5,PL-.16,z)],.045,10); [tour(1,'laiton',(x,PL-.30,z),[(0,-.04),(.04,-.03),(.015,0),(.015,.12)],8) for x in range(-30,-5,3)]
for z in(-1.95,3.95): bande(1,'jaune',-25.2,z-.03,-10.1,z+.03,S+.004)
bande(1,'danger',-5.6,3.3,-4.5,6.7,S+.004)
for z in(-1.0,): pass
# cage de l'or : socle, moulure
cube(1,'laiton',-27.1,S,-12,-26.9,S+.08,-.2,'d'); cube(1,'laiton',-27.1,S,2.2,-26.9,S+.08,14,'d')
# sas (couloir de la salle des coffres) : plinthes, bandes, portique, lecteur
for z,s in((.15,1),(9.85,-1)):
    for a,b in(((-3.4,4.85),(7.15,13.8)) if s>0 else ((-3.4,6.85),(9.15,13.8))): P=((a,S,z),(b,S,z)) if s>0 else ((b,S,z),(a,S,z)); moulure(1,'blinde',*P,[(.03,0),(.03,.22),(0,.24)]); moulure(1,'laiton',*P,[(0,1.35),(.02,1.36),(.02,1.42),(0,1.43)]); moulure(1,'blinde',*P,[(0,3.6),(.10,3.64),(.10,3.86),(0,3.90)])
for z in(3.5,6.5): cube(1,'blinde',1.2,S,z-.10,2.0,S+2.35,z+.10,'d'); cube(1,'zinc',1.25,S+.3,z-.13,1.95,S+2.1,z+.13)
cube(1,'blinde',1.2,S+2.35,3.4,2.0,S+2.75,6.6); [tour(1,'vert' if k else 'rouge',(1.19,S+2.55,4.8+.4*k),[(.04,0),(.04,-.02),(0,-.03)],10,'x') for k in(0,1)]
cube(1,'zinc',-3.55,S+1.25,7.6,-3.45,S+1.75,7.95); quad(1,'ecrans',[(-3.44,S+1.5,7.93),(-3.44,S+1.5,7.62),(-3.44,S+1.72,7.62),(-3.44,S+1.72,7.93)],[(0,.7),(.3,.7),(.3,1),(0,1)])
# quai : poutres, gaine d'air, piliers protégés, butoirs, extincteurs, coffrets
for x in(3,8.5,14,19.5,24.2): cube(1,'beton_mur',x-.18,PL-.34,-22,x+.18,PL,-4)
cube(1,'zinc',-1.8,PL-.85,-6.6,25.8,PL-.36,-5.7); [cube(1,'metal',x-.03,PL-.88,-6.63,x+.03,PL-.33,-5.67) for x in np.arange(-1,26,2.2)]
for x in(5,11,17,23): cube(1,'zinc',x-.35,PL-.93,-6.45,x+.35,PL-.85,-5.85); [cube(1,'noir',x-.30,PL-.94,-6.4+.11*k,x+.30,PL-.93,-6.35+.11*k) for k in range(5)]
for x in(2.5,20):
    for z in(-17,-9): cube(1,'danger',x-.37,S,z-.37,x+.37,S+1.15,z+.37,'d'); [cube(1,'caoutchouc',x+a*.36-.05,S+.1,z+b*.36-.05,x+a*.36+.05,S+1.3,z+b*.36+.05) for a in(-1,1) for b in(-1,1)]

for x in(8.1,15.9): tour(1,'jaune',(x,S,-20.9),[(.10,0),(.10,.95),(.07,1.02),(0,1.04)],16); tour(1,'noir',(x,S,-20.9),[(.103,.5),(.103,.7)],16)
for x,z,n in((-1.83,-12,1),(25.83,-10,-1)): tour(1,'rouge',(x+.10*n,S+.9,z),[(.0,0),(.08,0),(.085,.03),(.085,.42),(.04,.50),(.02,.52),(0,.6)],14); cube(1,'bande',min(x,x+.01*n),S+1.6,z-.15,max(x,x+.01*n),S+1.9,z+.15)
for i,z in enumerate((-15,-14.2,-13.4)): cube(1,'zinc',25.62,S+1.1,z-.3,25.84,S+2.1,z+.3); tube(1,'zinc',[(25.74,S+2.1,z),(25.74,S+3,z),(25.74,PL,z)],.025,6)
for y,z,r,m in((PL-.25,-20.8,.09,'rouge'),(PL-.22,-20.4,.06,'zinc'),(PL-.2,-20.2,.04,'zinc')): tube(1,m,[(-1.8,y,z),(12,y,z),(25.8,y,z)],r,10)
for x in(9.8,14.6): bande(1,'danger',x-1.3,-19.75,x+1.3,-19.55,S+.004)
bande(1,'eau',4.4,-15.2,6.6,-13.7,S+.003)
# coffre du rideau de fer
cube(1,'zinc',7.8,S+3.65,-21.85,16.2,PL,-21.3); 
for x in(7.95,16.05): cube(1,'zinc',x-.08,S,-21.9,x+.08,S+3.7,-21.7,'d')
# tunnel : arceaux, câbles, rails, flaques, vieilles lampes
for z in range(14,60,5):
    for s in(-1,1): cube(1,'metal',8+s*1.72-.10,S,z-.12,8+s*1.72+.10,S+2.45,z+.12,'d'); V=[[(8+s*1.80,S+2.0,z+k),(8+s*1.35,S+2.86,z+k)] for k in(-.10,.10)]
    cube(1,'metal',6.15,S+2.66,z-.12,9.85,S+2.88,z+.12)
for y,m,r in((1.9,'noir',.03),(1.78,'rouge',.022),(1.7,'noir',.026)): t=np.arange(10.3,59.8,.8); tube(1,m,[(6.24,S+y-.07*abs(sin((q-14)*pi/5)),q) for q in t],r,6)
tube(1,'zinc',[(9.72,S+.55,10.2),(9.72,S+.55,35),(9.72,S+.55,59.8)],.13,12); [tour(1,'zinc',(9.72,S+.55,z),[(.17,-.05),(.17,.05)],12,'z') for z in range(12,60,4)]
for x in(7.45,8.55): cube(1,'metal',x-.03,S,10.2,x+.03,S+.07,59.8,'d')
for z in np.arange(10.6,59.6,.9): cube(1,'comptoir',7.1,S,z-.10,8.9,S+.022,z+.10,'d')
for x,z,a,b in((6.9,18,.5,1.6),(9.2,27,.4,2.2),(6.8,41,.5,1.5),(9.1,50,.45,1.8)): bande(1,'eau',x-a,z-b,x+a,z+b,S+.024)
# ───────── PARVIS
FA=[(0,-.9),(.08,-.9),(.08,-.7),(.16,-.62),(.16,-.45),(.30,-.36),(.42,-.28),(.42,-.14),(.52,-.08),(.56,0)]
moulure(0,'pierre',(-26,9.0,20.25),(26,9.0,20.25),FA); [cube(0,'pierre',x,8.42,20.25,x+.22,8.60,20.52) for x in np.arange(-25.8,25.8,.5)]
moulure(0,'pierre',(-26,6.35,20.25),(26,6.35,20.25),[(0,-.25),(.08,-.22),(.08,-.05),(.14,0),(0,.05)])
for x in(-23.6,-15.2,-13.3,-7.7,7.7,13.3,15.2,23.6): cube(0,'pierre',x-.38,.12,20.25,x+.38,7.4,20.5,'d'); cube(0,'pierre',x-.45,.12,20.25,x+.45,.9,20.58,'d'); cube(0,'pierre',x-.44,7.4,20.25,x+.44,7.5,20.56); cube(0,'pierre',x-.48,7.5,20.25,x+.48,7.8,20.62)
for x in(-2.75,2.75):  # portique d'entrée : 2 colonnes et un fronton
    tour(0,'pierre',(x,.12,21.6),[(.42,0),(.42,.16),(.40,.2),(.36,.32),(.34,.36)],24); tour(0,'pierre',(x,.12,21.6),[(.32,.36),(.31,2.5),(.27,5.3)],cann=18); tour(0,'pierre',(x,.12,21.6),[(.27,5.3),(.30,5.36),(.30,5.42),(.27,5.46),(.38,5.66),(.40,5.70)],24); cube(0,'pierre',x-.44,5.82,21.16,x+.44,5.98,22.04)
cube(0,'pierre',-3.4,5.98,20.25,3.4,6.62,22.1); moulure(0,'pierre',(-3.4,6.86,22.1),(3.4,6.86,22.1),[(0,-.24),(.10,-.2),(.16,-.08),(.24,0)]); cube(0,'pierre',-3.6,6.80,20.25,3.6,6.90,22.3)
for s,z in((1,22.05),): quad(0,'pierre',[(-3.3,6.9,z),(3.3,6.9,z),(0,8.05,z),(0,8.05,z)])
for s in(-1,1): P=[(s*3.65,6.9,20.25),(s*3.65,6.9,22.35),(0,8.22,22.35),(0,8.22,20.25)]; P=P if s>0 else P[::-1]; quad(0,'zinc',P); Q=[(s*3.65,6.9,22.35),(s*3.65,7.05,22.35),(0,8.37,22.35),(0,8.22,22.35)]; Q=Q if s<0 else Q[::-1]; quad(0,'pierre',Q)
tour(0,'laiton',(0,7.32,22.06),[(.30,0),(.30,.03),(.24,.05),(0,.05)],24,'z')
for i,(z,y) in enumerate(((23.4,.12),(24.0,.08),(24.6,.04))): cube(0,'granit',-5,0,20.3,5,y+.002*i,z+.3,'d')
def lampadaire(x,z):
    tour(0,'noir',(x,0,z),[(.20,0),(.20,.12),(.13,.2),(.12,.55),(.07,.65),(.055,.8),(.045,3.4),(.07,3.45),(.05,3.55)],14)
    for s in(-1,1): t=np.linspace(0,1,9); tube(0,'noir',[(x+s*.5*q,3.3+.28*sin(q*pi),z) for q in t],.022,6); tour(0,'noir',(x+s*.5,3.26,z),[(.03,0),(.10,.05),(.11,.08)],12); a=np.linspace(-pi/2,pi/2,9); tour(0,'globe',(x+s*.5,3.50,z),[(.15*cos(q),.17*sin(q)) for q in a],14); tour(0,'noir',(x+s*.5,3.66,z),[(.09,0),(.03,.06),(0,.12)],12)
    PONCT.append((x,3.9,z,170,(1,.68,.36),.4))
for x in(-21,-9.5,9.5,21): lampadaire(x,25.6); lampadaire(x,54)
for x in(-12.5,-6.4,6.4,12.5): # bacs et buis taillés
    cube(0,'plateau',x-.45,.12,22.4,x+.45,.75,23.3,'d'); a=np.linspace(-pi/2,pi/2,13); r=np.random.default_rng(int(x*10)+200); tour(0,'buis',(x,1.35,22.85),[(.55*cos(q),.60*sin(q)) for q in a],22,deform=lambda V:V+(.05*np.sin(V*23+x))*np.array((1,1,1)))
for x in(-24.5,24.5): tube(0,'laiton',[(x,9.9,20.4),(x,12,20.4),(x,14.5,20.4)],.04,8)
cube(0,'pierre',-60,0,24,60,.10,26.6,'d'); cube(0,'pierre',-60,0,55.5,60,.10,58,'d')
for x in range(-7,8): bande(0,'bande',x*.9-.28,27.4,x*.9+.28,31.4,.006)
bande(0,'bande',-60,27.0,-8,27.12,.006); bande(0,'bande',8,27.0,60,27.12,.006)
for x0,z0,x1,z1,h in((-98,58,-64,72,25),(64,58,96,72,28),(-96,20,-64,52,22),(64,22,96,52,26),(-60,84,-20,96,40),(-16,86,22,98,37),(26,84,62,96,43),(-60,-46,-30,-26,24),(30,-46,60,-28,22),(-26,-64,24,-50,30)): immeuble(x0,z0,x1,z1,h)
