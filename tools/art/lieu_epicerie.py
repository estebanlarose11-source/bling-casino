# L'Épicerie des Halles : boutique, réserve, ruelle
H=3.3
sol('carrelage',-5.5,-9,5.5,0); sol('beton',-5.5,-14,5.5,-9); plaf('plafond',-5.5,-9,5.5,0,H); plaf('beton_plafond',-5.5,-14,5.5,-9,H)
mur('platre','z',-5.65,-14.3,0,H); mur('platre','z',5.65,-14.3,0,H); mur('platre','x',-9.1,-5.5,5.5,H,[(4.35,1.0,0,2.12)],e=.1); mur('brique','x',-14.15,-5.8,5.8,H,[(-1.0,1.1,0,2.12)])
mur('vert_devanture','x',.15,-5.8,5.8,H,[(-3.0,4.2,.62,2.75),(1.25,1.5,0,2.55),(3.95,2.6,.62,2.75)],cadre=False)
for a,b in((-5.1,-.9),(2.65,5.25)): boite('verre',a,.62,.12,b,2.75,.16,'verre'); [fini('vert_devanture',x-.035,.62,.0,x+.035,2.75,.30) for x in(a+.03,b-.03,(a+b)/2)]; fini('blanc',a,.54,-.45,b,.62,.0)
for x in(.47,2.03): fini('vert_devanture',x-.04,0,-.02,x+.04,2.55,.32)
zone('Épicerie des Halles',-5.5,-9,5.5,0,'magasin'); zone('Réserve',-5.5,-14,5.5,-9,'reserve'); zone('Ruelle',-14,-20,14,-14.3,'ruelle')
# lumière : dalles blanches, un peu vertes comme dans toutes les épiceries
for x in(-3.2,.2): 
    for z in(-2.2,-6.4): dalle(x,3.24,z,.30,1.9,46,(.95,1,.92))
dalle(4.2,3.24,-3.9,.30,1.9,40,(1,.94,.82)); dalle(-1.5,3.24,-11.6,1.5,.24,95,(1,.96,.86)); 
# ── rayons
rayon(-1.35,-5.2,5.0,pi/2); rayon(-3.55,-3.2,3.0,pi/2); 
for z in(-7.9,-6.5): meuble('vitrine_frais',-5.12,z,0,0,(.72,2.04,1.34))
meuble('frigo',-4.6,-.9+.0,pi,0) if 0 else None
rayon(-5.42,-3.3,4.0,pi/2,False,2.0,5); meuble('congelateur',-2.6,-8.35,0,0,(2.22,1.0,1.18)); rayon(1.15,-8.96,3.6,0,False,2.0,5)
# ── le comptoir et l'épicier
fini('comptoir',2.45,0,-5.6,3.05,.94,-2.1,'d'); fini('plateau',2.38,.94,-5.66,3.12,.99,-2.04); fini('vert_devanture',2.42,.10,-5.5,2.45,.84,-2.2); bloc(2.4,0,-5.65,3.1,.99,-2.05); fini('comptoir',3.05,0,-2.35,4.4,.94,-2.1,'d'); fini('plateau',3.0,.94,-2.4,4.45,.99,-2.04); bloc(3.0,0,-2.4,4.45,.99,-2.05)
M['caisses']=[dict(x=2.75,y=.99,z=-3.3,r=-pi/2)]; meuble('terminal',2.62,-3.9,-pi/2,.99); M['butin'].append(dict(k='terminal',x=2.62,y=.99,z=-3.9,r=-pi/2)); M['props'].pop()
# le mur des bouteilles et du tabac, derrière lui
fini('comptoir',5.46,0,-7.6,5.5,2.55,-2.4); fini('comptoir',5.10,0,-7.6,5.48,.86,-2.4,'d'); bloc(5.08,0,-7.6,5.5,2.55,-2.4); [fini('comptoir',5.14,.02,z-.02,5.5,2.55,z+.02) for z in(-7.6,-6.3,-5.0,-3.7,-2.4)]
for y in(.86,1.34,1.80,2.26): fini('comptoir',5.12,y-.03,-7.6,5.5,y,-2.4)
for iz,z0 in enumerate((-7.6,-6.3,-5.0,-3.7)):
    for iy,y in enumerate((.86,1.34,1.80)):
        if iz in(0,3): [M['butin'].append(dict(k='champagne' if iy==2 else 'bouteille',x=5.30,y=y,z=round(z0+.14+j*.147,3),r=1.57)) for j in range(8)]
        else: [M['butin'].append(dict(k='cartouche' if (j+iz)%2 else 'cartouche_b',x=5.30,y=round(y+.052*q,3),z=round(z0+.24+j*.41,3),r=1.57)) for j in range(3) for q in range(3)]
lueur(5.0,2.9,-5,16,(1,.8,.55),.05)
affiche(1,(5.495,1.7,-1.2),(-1,0,0)); affiche(3,(-5.495,2.1,-.55),(1,0,0),.5,.75); affiche(0,(2.2,1.7,-9.2+.21),(0,0,1),0.001,0.001)
# ── la réserve : coffre, bureau, enregistreur, cartons
surete(1,-4.9,-13.55,0,y=.5,type='mecanique'); fini('comptoir',-5.3,0,-13.95,-4.5,.5,-13.2); surete(2,5.12,-12.2,-pi/2,type='annexe'); M['gates']['arriere']=dict(x0=-1.55,y0=0,z0=-14.25,x1=-.45,y1=2.12,z1=-14.05); pt('porte',-1.0,-14.15,0); fini('comptoir',-3.9,.72,-14.0,-2.3,.77,-13.2); fini('comptoir',-3.9,0,-14.0,-3.85,.72,-13.2); fini('comptoir',-2.35,0,-14.0,-2.3,.72,-13.2); bloc(-3.9,0,-14,-2.3,.77,-13.2); M['props']+=[dict(k='pc',x=-3.35,y=.77,z=-13.7,r=0),dict(k='papiers',x=-2.65,y=.77,z=-13.6,r=.4),dict(k='chaise',x=-3.1,y=0,z=-12.6,r=.4)]
fini('zinc',-5.48,1.5,-12.2,-5.1,1.53,-11.4); M['props'].append(dict(k='l_enregistreur',x=-5.28,y=1.53,z=-11.8,r=pi/2)); pt('enregistreur',-4.7,-11.8,-pi/2); M['props'].append(dict(k='l_alarme',x=3.55,y=1.25,z=-9.23,r=0)); M['points']['alarme']=[3.55,0,-9.75,0]
for x0,x1 in((1.2,5.4),): 
    for y in(.15,.85,1.55): fini('zinc',x0,y-.03,-14.0,x1,y,-13.45)
    for x in(x0+.02,(x0+x1)/2,x1-.02):
        for z in(-13.97,-13.48): fini('zinc',x-.02,0,z-.02,x+.02,2.1,z+.02,'d')
    bloc(x0,0,-14,x1,2.1,-13.45); r2=np.random.default_rng(5)
    for y in(.15,.85,1.55):
        x=x0+.08
        while x<x1-.45: w=.3+.18*r2.random(); hh=.25+.25*r2.random(); fini('carton',x,y,-13.95,x+w,y+hh,-13.5); fini('bande',x+w/2-.03,y,-13.955,x+w/2+.03,y+hh+.003,-13.495); x+=w+.04+.2*r2.random()
bouquet('palette',3.0,-11.2,.3); bloc(2.3,0,-11.8,3.7,1.1,-10.6); bouquet('futs',-4.7,-9.9); bloc(-5.3,0,-10.5,-4.1,.9,-9.35); meuble('extincteur',5.38,-10,-pi/2,1.0); meuble('gaz',5.0,-9.8+.0,0,0) if 0 else None
M['butin']+=[dict(k='cartouche' if j%2 else 'cartouche_b',x=round(1.6+j*.34,3),y=2.0-.43+0,z=-13.72,r=0) for j in range(0)]
# ── caméras
cam(-5.3,3.0,-.25,2.3); cam(5.2,3.0,-8.75,-.75); cam(-5.3,3.0,-9.35,2.4)
# ── la rue, la devanture, les voisins
rue(0,0); sol('granit',-26,-14.3,-5.8,.15); sol('granit',5.8,-14.3,26,.15)
fini('vert_devanture',-5.85,2.95,.28,5.85,3.75,.42); panneau('ens_epicerie',-2.7,2.7,3.0,3.72,.43); fini('laiton',-5.9,3.75,.25,5.9,3.80,.46); fini('laiton',-5.9,2.90,.25,5.9,2.95,.46)
for x in np.linspace(-5.4,-.6,9): pass
for i in range(12):   # store à rayures
    a=-5.6+i*(11.2/12); b=a+11.2/12; m='blanc' if i%2 else 'vert_devanture'; quad(0,m,[(a,2.55,1.55),(b,2.55,1.55),(b,2.95,.42),(a,2.95,.42)]); quad(0,m,[(a,2.35,1.55),(b,2.35,1.55),(b,2.55,1.55),(a,2.55,1.55)]); quad(0,m,[(b,2.55,1.545),(a,2.55,1.545),(a,2.95,.415),(b,2.95,.415)]); quad(0,m,[(b,2.35,1.545),(a,2.35,1.545),(a,2.55,1.545),(b,2.55,1.545)])
fini('pierre',-5.8,H,-14.3,5.8,4.2,.28,'d'); fini('immeuble',-5.8,4.2,-14.3,5.8,16,.28,'d'); fini('pierre',-6,4.0,.2,6,4.2,.5)
for x0,x1,h,m in((-26,-5.9,19,'rouge'),(5.9,26,13,'bleu')): fini('pierre',x0,0,-14.3,x1,4,.25,'d'); fini('immeuble',x0,4,-14.3,x1,h,.25,'d'); fini('pierre',x0,4,.2,x1,4.25,.45); bloc(x0,0,-14.3,x1,4,.25,'mur'); [ (fini('noir',a,.3,.24,a+3.0,3.0,.30,'n'),quad(0,'globe' if k%2 else 'eau',[(a+.15,.5,.31),(a+2.85,.5,.31),(a+2.85,2.6,.31),(a+.15,2.6,.31)]),fini(m,a-.1,2.7,.3,a+3.1,2.95,1.1)) for k,a in enumerate(np.arange(x0+1.2,x1-3,4.4))]
# cagettes devant la vitrine
for i,(x,c) in enumerate(((-4.6,'rouge'),(-3.9,'jaune'),(-3.2,'buis'),(-2.5,'rouge'))):
    fini('comptoir',x-.3,.35,.75,x+.3,.40,1.25); [fini('comptoir',x+q*.3-.012,.35,.75,x+q*.3+.012,.58,1.25) for q in(-1,1)]; fini('comptoir',x-.3,.35,1.24,x+.3,.52,1.26); fini('comptoir',x-.3,.35,.74,x+.3,.60,.76); a=np.linspace(-pi/2,pi/2,6); [tour(0,c,(x-.22+.11*u,.45,.83+.115*v),[(.052*cos(q),.052*sin(q)) for q in a],8) for u in range(5) for v in range(4)]
fini('comptoir',-5.0,.0,.8,-2.1,.35,1.2,'d'); bloc(-5.0,0,.72,-2.1,.6,1.28)
# ── la ruelle derrière
sol('asphalte',-26,-20,26,-14.3); [fini('brique',a,0,-20.6,b,h,-20,'d') for a,b,h in((-26,-6,9),(-6,8,12),(8,26,8))]; limite(-26,-20.4,26,-20); limite(-14.6,-20,-14.2,-14.3); limite(14.2,-20,14.6,-14.3); limite(-14.6,-14.3,-14.2,0); limite(14.2,-14.3,14.6,0)
meuble('poubelle',-3.2,-14.8,pi,0,(.8,1.15,.9)); meuble('poubelle',-4.2,-14.85,pi+.2,0,(.8,1.15,.9)); tour(0,'zinc',(-1.0,2.75,-14.5),[(.16,0),(.15,.05),(.05,.16),(0,.18)],14); tour(0,'globe',(-1.0,2.72,-14.5),[(0,-.02),(.05,0),(.05,.04)],10); lueur(-1.0,2.55,-14.75,240,(1,.68,.36),.10); lueur(9,3.6,-19.6,330,(1,.68,.36),.10); lueur(-8.5,3.6,-19.6,330,(1,.72,.42),.10); tour(0,'globe',(-8.5,3.6,-19.85),[(0,-.1),(.08,0),(0,.1)],10); tour(0,'globe',(9,3.6,-19.85),[(0,-.1),(.08,0),(0,.1)],10)
for y in(3.5,): tuyau([(-5.8,y,-14.42),(5.8,y,-14.42)],.06); tuyau([(4.6,3.5,-14.42),(4.6,0,-14.42)],.05)
# ── points
pt('entree',1.25,2.2,pi); pt('dehors',3.2,3.0,pi); pt('arriere',-1.0,-15.6,0); pt('caissier',4.0,-3.4,-pi/2); pt('devant',1.55,-3.4,pi/2); pt('coffre',-4.9,-12.7,pi); pt('sortie_ruelle',-10.5,-17,-pi/2); pt('sortie_moto',-6.5,-17.2,pi/2); pt('sortie_voiture',5.5,-17.2,pi/2); pt('sortie_rue',6.0,5.8,pi/2); pt('police1',-11,6,1.2); pt('police2',10,7,-1.2); pt('police3',12.5,-17.5,-pi/2)
M['points']['bouton']=[3.4,0,-2.9,0]
for x,z in((-2.45,-6.6),(-2.4,-1.4),(.2,-3.0),(.3,-6.8),(-4.4,-5.4),(1.3,-1.2)): M['pnj'].append([x,z])
M['bornes']=[-15,-21,15,15]; M['deco']={'rideau':[1.25,1.5]}
