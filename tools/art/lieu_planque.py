# La planque : les dessous du Théâtre du Rideau Bleu (salle de préparation + garage)
H=3.9; BOIS=(1,.74,.46)
sol('parquet',-9,-6,5,6); sol('beton',5,-6,13,6); sol('beton',7.4,6,11.8,9.5); plaf('beton_plafond',-9,-6,13,6,H)
mur('brique_claire','x',-6.15,-9.3,13.3,H); mur('brique_claire','z',-9.15,-6,6,H); mur('brique_claire','z',13.15,-6,6,H)
mur('brique_claire','x',6.15,-9.3,13.3,H,[(-6.9,1.1,0,2.15),(9.6,4.0,0,3.05)]); mur('brique_claire','z',5,-6,6,H,[(0,7.0,0,3.05)],e=.2,cadre=False)
zone('La planque',-9,-6,5,6,'planque'); zone('Le garage',5,-6,13,6,'garage')
# arcs, piliers et poutres
for z in(-3.72,3.72): fini('pierre',4.66,0,z-.24,5.34,3.05,z+.24,'d'); fini('pierre',4.60,2.82,z-.30,5.40,3.05,z+.30)
fini('pierre',4.74,3.03,-3.5,5.26,3.28,3.5)
for x in(-7,-3.8,-.6,2.6): fini('comptoir',x-.13,3.55,-6,x+.13,3.9,6,'u')
for z in(-6,5.88): fini('comptoir',-9,3.45,z,5,3.58,z+.12)
for x in(7,9.6,12.2): fini('zinc',x-.09,3.62,-6,x+.09,3.9,6,'u'); fini('zinc',x-.17,3.60,-6,x+.17,3.63,6)
for z in(-5.86,): tuyau([(-9,3.25,z),(4.8,3.25,z)],.06); tuyau([(-9,3.08,z),(-8.2,3.08,z),(-8.05,2.9,z),(-8.05,0,z)],.035,'laiton')
tuyau([(12.86,3.4,-6),(12.86,3.4,6)],.07); tuyau([(12.88,3.2,-6),(12.88,3.2,1),(12.88,3.0,1.2),(12.88,0,1.2)],.04,'laiton')
# soubassement
for a,b in((-9,5),(5,13)): fini('comptoir' if a<0 else 'beton_mur',a,0,-6,b,.16 if a<0 else .5,-5.97,'d')
fini('comptoir',-9,0,-6,-8.97,.16,6,'d')
# ── le grand tableau, sa table
tableau(0,(-1.7,1.95,-5.98),(0,0,1),3.6,1.8,0,'tableau_plan','comptoir',.08); tableau(0,(2.75,1.95,-5.98),(0,0,1),2.24,1.68,0,'tableau_equipe','comptoir',.08)
for x in(-2.9,-.5,2.75): tour(0,'laiton',(x,3.08,-5.66),[(.09,0),(.085,.05),(.03,.10),(0,.10)],14); tube(0,'laiton',[(x,3.18,-5.66),(x,3.26,-5.8),(x,3.24,-5.98)],.012,6); tour(0,'globe',(x,3.10,-5.66),[(0,-.045),(.04,-.02),(.045,.01),(0,.05)],10); lueur(x,3.0,-5.4,46,(1,.80,.55),.05,False)
fini('comptoir',-3.2,.80,-4.15,-.2,.88,-2.75); fini('bois',-3.12,.70,-4.07,-.28,.80,-2.83)
for x in(-3.05,-.35):
    for z in(-4.0,-2.9): fini('comptoir',x-.05,0,z-.05,x+.05,.75,z+.05,'du')
quad(0,'plan_ville',[(-2.75,.886,-3.0),(-.95,.886,-3.0),(-.95,.886,-3.98),(-2.75,.886,-3.98)],[(0,0),(1,0),(1,1),(0,1)]); bloc(-3.2,0,-4.15,-.2,.88,-2.75)
suspension(-1.7,-3.45,H,1.75,260,BOIS,.30,'vert_devanture'); M['props']+=[dict(k='papiers',x=-.62,y=.88,z=-3.15,r=.5),dict(k='l_gobelet',x=-3.0,y=.88,z=-3.1,r=0),dict(k='l_gobelet',x=-.42,y=.88,z=-3.75,r=1),dict(k='radio',x=-3.0,y=.88,z=-3.85,r=2.7)]
# ── le coin de Pixel : bureau en L, étagère à serveurs (les machines sont posées par le jeu selon son niveau)
fini('noir',-8.95,.72,-5.2,-8.1,.77,-1.2); fini('noir',-8.1,.72,-5.2,-6.6,.77,-4.5)
for x,z in((-8.88,-1.27),(-8.17,-1.27),(-8.88,-5.1),(-6.68,-5.1),(-6.68,-4.58),(-8.17,-3.2)): fini('zinc',x-.03,0,z-.03,x+.03,.72,z+.03,'du')
bloc(-8.95,0,-5.2,-8.1,.77,-1.2); bloc(-8.1,0,-5.2,-6.6,.77,-4.5); fini('noir',-8.99,1.0,-4.9,-8.96,2.55,-1.4); lueur(-8.55,1.6,-3.2,44,(.40,.66,1),.3); lueur(-8.2,.35,-3.0,5,(.5,.25,1),.2,False)
M['props']+=[dict(k='l_gobelet',x=-8.25,y=.77,z=-1.5,r=0)]
# ── le salon de la Troupe
fini('tapis',-8.3,0,.9,-4.6,.012,4.5,'d'); bouquet('canape',-8.35,2.7,pi/2,L=2.6); bloc(-8.85,0,1.4,-7.9,.5,4.0); bloc(-8.85,0,1.4,-8.55,.84,4.0); bouquet('fauteuil',-5.5,1.7,-pi/2-.45); bloc(-5.95,0,1.2,-5.05,.5,2.2); bouquet('fauteuil',-5.6,3.6,-pi/2+.35); bloc(-6.05,0,3.1,-5.15,.5,4.1)
fini('comptoir',-7.35,.34,2.1,-6.65,.40,3.3); [fini('laiton',x-.02,0,z-.02,x+.02,.34,z+.02,'du') for x in(-7.28,-6.72) for z in(2.17,3.23)]; bloc(-7.35,0,2.1,-6.65,.40,3.3); M['props']+=[dict(k='l_bouteille',x=-7.0,y=.40,z=2.5,r=0),dict(k='l_gobelet',x=-6.85,y=.40,z=2.8,r=0),dict(k='l_gobelet',x=-7.15,y=.40,z=2.95,r=0)]
suspension(-7.0,2.7,H,1.55,170,BOIS,.24,'rouge'); [affiche(i,(-8.99,2.0,z),(1,0,0),.72,1.08) for i,z in((0,1.5),(1,2.7),(2,3.9))]
suspension(1.6,.6,H,1.35,190,BOIS,.24,'zinc'); suspension(-3.0,.9,H,1.35,150,BOIS,.24,'zinc'); applique(0,4.80,2.3,-4.9,-1,0,34); applique(0,4.80,2.3,4.6,-1,0,34)
# le vieux rideau de scène, une malle, des accessoires
zz=np.linspace(-6.0,-9.0,46); yy=np.linspace(.02,3.5,5); V=np.array([[(x,y,5.86-.07*sin(x*17)-.03*sin(x*41)) for x in np.linspace(-5.6,-1.6,60)][::-1] for y in yy]); U=np.dstack([np.tile(yy[:,None]/2,(1,60)),np.tile(np.linspace(0,2.4,60),(5,1))]); patch(0,'rideau_bleu',V,normales(V,False),U); tube(0,'laiton',[(-5.8,3.56,5.82),(-1.4,3.56,5.82)],.025,8)
fini('comptoir',-4.9,0,5.05,-3.6,.55,5.65,'d'); fini('laiton',-4.92,.40,5.03,-3.58,.43,5.67); [fini('laiton',x-.03,0,5.02,x+.03,.56,5.68) for x in(-4.6,-3.9)]; bloc(-4.9,0,5.05,-3.6,.56,5.65); M['props']+=[dict(k='masque',x=-4.5,y=.62,z=5.35,r=2.9),dict(k='masque2',x=-3.95,y=.62,z=5.3,r=3.4)]
bouquet('plante',-8.4,5.3); bloc(-8.7,0,5.0,-8.1,1.2,5.6)
# ── le téléphone sur sa console
fini('comptoir',-1.1,.74,5.35,.1,.80,5.95); fini('boiserie',-1.05,.52,5.40,.05,.74,5.95); [fini('comptoir',x-.03,0,z-.03,x+.03,.52,z+.03,'du') for x in(-1.0,0) for z in(5.44,5.9)]; bloc(-1.1,0,5.35,.1,.8,5.95)
poser('lampe_bureau',-.88,.80,5.72,pi,0); lueur(-.88,1.05,5.62,34,(1,.76,.44),.05); M['props']+=[dict(k='l_telephone',x=-.42,y=.80,z=5.62,r=pi),dict(k='l_carnet',x=-.12,y=.80,z=5.55,r=.3)]
# ── les coffres : niche éclairée (le coffre et les écrins sont posés par le jeu)
fini('noir',.62,2.35,5.2,4.78,2.43,6.0); fini('comptoir',.60,2.43,5.15,4.80,2.52,6.0); [fini('comptoir',x-.05,0,5.2,x+.05,2.43,6.0,'du') for x in(.65,2.70,4.75)]; fini('beton_mur',.70,0,5.3,4.70,.06,6.0,'d'); M['surs']+=[dict(k='argent',x=1.68,y=.06,z=5.58,r=pi),dict(k='bijoux',x=3.72,y=.06,z=5.66,r=pi)]; bloc(.70,0,5.25,4.70,2.4,6.0); [lueur(x,2.30,5.0,44,(1,.84,.6),.05) for x in(1.68,3.72)]
# ── le garage : néons, rideau de fer, établi, armes, bidons
for z in(-3,2.6): dalle(9.6,3.55,z,2.2,.22,110,(.86,.93,1))
fini('rideau_fer',7.6,0,6.20,11.6,3.05,6.24,'du'); fini('zinc',7.5,3.02,5.92,11.7,3.40,6.0); [fini('zinc',x-.06,0,5.94,x+.06,3.05,6.0,'d') for x in(7.6,11.6)]; bloc(7.6,0,6.1,11.6,3.05,6.3,'mur'); limite(7.2,9.5,12,9.8)
[fini('jaune',x-.05,.0,-1.9,x+.05,.006,5.7,'dns') for x in(8.05,11.15)]
meuble('etabli',12.62,-1.4,-pi/2,0,(2.4,.95,.67)); meuble('vestiaire',7.0,-5.45,0,0,(1.48,1.85,.98)); meuble('extincteur',5.32,-4.6,pi/2,1.0); meuble('trousse',5.32,4.9,pi/2,1.4)
bouquet('futs',12.2,4.9); bloc(11.6,0,4.3,12.8,.9,5.5); bouquet('palette',6.15,4.8,.2); bloc(5.5,0,4.2,6.8,1.1,5.4); meuble('gaz',12.6,2.6); bloc(12.3,0,2.3,12.95,1.5,2.95)
# mur des armes : panneau, tablettes, caisses
fini('noir',9.0,.95,-5.99,12.4,2.6,-5.94); [fini('zinc',9.0,y,-5.94,12.4,y+.02,-5.90) for y in(1.0,1.5,2.0,2.5)]; fini('zinc',8.9,.80,-6,12.5,.86,-5.45); [fini('zinc',x-.03,0,-5.52,x+.03,.8,-5.46,'du') for x in(8.95,10.7,12.45)]; bloc(8.9,0,-6,12.5,.86,-5.45); meuble('caisse_armes',9.9,-5.6,pi/2,.06); meuble('caisse_armes',11.5,-5.62,pi/2,.06); lueur(10.7,2.9,-5.2,50,(1,.9,.75),.05,False); fini('noir',9.4,2.95,-5.5,12.0,3.0,-5.35)
# porte vers la scène
fini('boiserie',-7.4,0,6.02,-6.4,2.12,6.08,'d'); tour(0,'laiton',(-6.52,1.05,6.0),[(0,-.06),(.03,-.05),(.035,-.02),(.02,0)],12,'z'); bloc(-7.5,0,6.0,-6.3,2.2,6.3,'mur')
pt('depart',-1.6,-1.0,pi); pt('plan',-1.7,-2.2,pi); pt('equipe',2.75,-4.6,pi); pt('pixel',-7.4,-2.9,-pi/2); pt('telephone',-.42,4.7,0); pt('argent',1.68,4.5,0); pt('bijoux',3.72,4.6,0); pt('etabli',11.7,-1.4,pi/2); pt('armes',10.7,-4.8,pi); pt('voiture',9.6,2.0,0); pt('sortie',9.6,5.2,0); pt('tele',-2.6,4.8,0); pt('penderie',-4.25,4.35,0)
pt('v1',-6.0,-1.3,2.4); pt('v2',-4.4,-.4,-2.0); pt('v3',3.6,1.6,-1.9); pt('v4',11.6,.6,-1.2); pt('v5',-7.0,.6,1.0)
M['bornes']=[-10,-7,14,10]
