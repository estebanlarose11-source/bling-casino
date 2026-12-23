# Les petits commerces : une même coque (devanture, boutique, réserve, ruelle, rue), réglée et meublée différemment pour chacun.
# Tout est construit avec le comptoir à droite ; `miroir` retourne le lieu à la fin.
def lin(h): h=h.lstrip('#'); return tuple(((int(h[i:i+2],16)/255)**2.2) for i in(0,2,4))
CFG={  # L demi-largeur, P profondeur de la boutique, R réserve, H plafond, xd porte, sol, mur haut (matière, teinte), bas de mur, devanture, store, lumière
 'tabac':dict(L=4.2,P=7.4,R=4.4,H=3.1,xd=.6,sol='carrelage',mur=('papier_t','#e6cfa0'),bas='boiserie',facade='#6b1518',store='#7a171b',lum=(1,.86,.66),e=44),
 'laverie':dict(L=4.4,P=7.8,R=4.2,H=3.0,xd=-2.6,miroir=1,sol='lino',mur=('metro',None),bas=None,facade='#1680ad',store=None,lum=(.86,.95,1),e=62,neon='#59d0ff'),
 'boulangerie':dict(L=4.4,P=7.0,R=5.0,H=3.2,xd=-2.2,sol='tomettes',mur=('platre_t','#f1dcae'),bas='lambris_t',lam='#d9b06a',facade='#e7c37c',store='#c98a34',lum=(1,.82,.55),e=52),
 'friperie':dict(L=5.0,P=9.0,R=4.2,H=3.4,xd=.4,miroir=1,sol='parquet',mur=('platre_t','#e8a9b4'),bas='lambris_t',lam='#7a2f4c',facade='#d64a7a',store='#f0c04a',lum=(1,.84,.68),e=46),
 'station':dict(L=5.8,P=8.0,R=4.4,H=3.1,xd=.8,sol='lino',mur=('platre_t','#eef0ee'),bas=None,facade='#f0f0ea',store=None,lum=(.95,1,.96),e=66),
 'pharmacie':dict(L=4.8,P=8.6,R=4.4,H=3.2,xd=-1.0,miroir=1,sol='lino',mur=('platre_t','#f2f6f3'),bas='lambris_t',lam='#6fb893',facade='#138a52',store=None,lum=(.93,1,.98),e=66,neon='#3dffa0'),
 'bar':dict(L=5.2,P=11.0,R=4.4,H=3.3,xd=-1.4,sol='parquet',mur=('papier_t','#5b2a2e'),bas='boiserie',facade='#17171c',store=None,lum=(1,.62,.30),e=17,neon='#ffb84a'),
 'caviste':dict(L=4.2,P=8.6,R=4.6,H=3.1,xd=.4,miroir=1,sol='tomettes',mur=('brique_claire',None),bas=None,facade='#4a1730',store='#5c1d3b',lum=(1,.74,.46),e=30),
 'telephonie':dict(L=4.6,P=7.6,R=4.4,H=3.2,xd=-.6,sol='lino',mur=('platre_t','#f7f8fa'),bas=None,facade='#f4f6fa',store=None,lum=(1,.98,.96),e=72,neon='#ff7a3d'),
 'preteur':dict(L=4.6,P=8.6,R=4.8,H=3.3,xd=-1.2,miroir=1,sol='parquet',mur=('papier_t','#8a9a6a'),bas='boiserie',facade='#26211a',store='#8c6a1e',lum=(1,.80,.55),e=34),
 'change':dict(L=3.8,P=6.8,R=4.8,H=3.2,xd=-.8,sol='marbre',mur=('platre_t','#dfe6f2'),bas='boiserie',facade='#12407c',store=None,lum=(.98,.98,1),e=52,neon='#ffd76a')}
c=CFG[LIEU]; L,P,R,H,xd=c['L'],c['P'],c['R'],c['H'],c['xd']; Zf=P+R; TE={}
def teinte(n,tex,h,k=1): TX[n]=(tex,k,lin(h)); TE[n]=[int(h.lstrip('#')[i:i+2],16)/255 for i in(0,2,4)]
TX.update({'damier':('damier',2.4),'tomettes':('tomettes',2.0),'metro':('metro',1.8),'lino':('lino',2.4),'panneaux':('panneaux',1),'produits_pharma':('produits_pharma',1),'ens_'+LIEU:('ens_'+LIEU,1),'neon_t':(None,1,(1,1,1)),'chrome':(None,1,(.55,.57,.6))})
teinte('facade',None,c['facade']); teinte('store_t',None,c['store'] or c['facade']); teinte('platre_t','platre',c['mur'][1] or '#ffffff',4); teinte('papier_t','papier_peint',c['mur'][1] or '#ffffff',2.4); teinte('lambris_t','lambris',c.get('lam','#ffffff'),1.6); teinte('neon_t',None,c.get('neon','#ffffff'))
RB='facade'
# ───── la coque
def coque():
    mh=c['mur'][0]; sol(c['sol'],-L,-P,L,0); sol('beton',-L,-Zf,L,-P); plaf('plafond',-L,-P,L,0,H); plaf('beton_plafond',-L,-Zf,L,-P,H)
    xr=c.get('xr',L-1.05); c['xr']=xr
    mur(mh,'z',-L-.15,-P-.1,0,H); mur(mh,'z',L+.15,-P-.1,0,H); mur('platre','z',-L-.15,-Zf-.3,-P-.1,H); mur('platre','z',L+.15,-Zf-.3,-P-.1,H)
    mur(mh,'x',-P-.1,-L,L,H,[(xr,1.0,0,2.12)],e=.1); mur('brique','x',-Zf-.15,-L-.3,L+.3,H,[(-1.6,1.1,0,2.12)])
    if c['bas']:   # soubassement et cimaise
        b=c['bas']; h=1.02
        for q in((-L,-P,-L+.025,0),(L-.025,-P,L,0),(-L,-P,xr-.62,-P+.025),(xr+.62,-P,L,-P+.025)):
            if q[2]-q[0]>.01 and q[3]-q[1]>.01: fini(b,q[0],0,q[1],q[2],h,q[3],'du'); fini('comptoir' if b=='boiserie' else 'blanc',q[0]-.012,h,q[1]-.012,q[2]+.012,h+.05,q[3]+.012)
    else: [fini('noir',*q) for q in((-L,0,-P,-L+.015,.10,0),(L-.015,0,-P,L,.10,0))]
    # devanture : les baies de part et d'autre de la porte
    B=[(a,b) for a,b in((-L+.25,xd-1.05),(xd+1.05,L-.25)) if b-a>.7]; wb=c.get('wb',.62); T=2.72
    mur('facade','x',.15,-L-.3,L+.3,H,sorted([((a+b)/2,b-a,wb,T) for a,b in B]+[(xd,1.5,0,2.5)]),cadre=False)
    for a,b in B:
        boite('verre',a,wb,.12,b,T,.16,'verre'); n=max(1,round((b-a)/1.5)); [fini('facade',x-.035,wb,.0,x+.035,T,.30) for x in np.linspace(a+.03,b-.03,n+1)]; fini('blanc' if c['facade'][1] not in '012' else 'comptoir',a,wb-.08,-.42,b,wb,.0)
    for x in(xd-.78,xd+.78): fini('facade',x-.04,0,-.02,x+.04,2.5,.32)
    c['baies']=B
    zone(CN,-L,-P,L,0,'magasin'); zone('Réserve',-L,-Zf,L,-P,'reserve'); zone('Ruelle',-14,-Zf-6,14,-Zf-.3,'ruelle')
    # lampes : dalles, ou suspensions pour les lieux chaleureux
    nz=max(2,round(P/3.2)); 
    if c.get('susp'): pass
    else:
        for i in range(nz):
            for x in((-L*.5,L*.5) if L>4 else(-L*.42,L*.52)): dalle(x,H-.06,-P*(i+.5)/nz,.28,1.5,c['e'],c['lum'])
    dalle(-.6,H-.06,-P-R*.5,1.5,.24,88,(1,.96,.86))
    # la réserve : coffre, bureau, enregistreur, étagères, alarme
    sx=-L+.62; surete(c.get('k1',1),sx,-Zf+.45,0,y=.5 if c.get('k1',1)==1 else 0,type=c.get('t1','mecanique'))
    if c.get('k1',1)==1: fini('comptoir',sx-.42,0,-Zf+.05,sx+.42,.5,-Zf+.8)
    if c.get('annexe'): surete(c['annexe'],L-.38,-Zf+2.0,-pi/2,type=c.get('t2','annexe'))
    M['gates']['arriere']=dict(x0=-2.15,y0=0,z0=-Zf-.25,x1=-1.05,y1=2.12,z1=-Zf-.05); pt('porte',-1.6,-Zf-.15,0)
    fini('comptoir',-.5,.72,-Zf,1.0,.77,-Zf+.8); [fini('comptoir',x,0,-Zf,x+.05,.72,-Zf+.8) for x in(-.5,.95)]; bloc(-.5,0,-Zf,1.0,.77,-Zf+.8); M['props']+=[dict(k='pc',x=0.0,y=.77,z=-Zf+.3,r=0),dict(k='papiers',x=.68,y=.77,z=-Zf+.4,r=.4),dict(k='chaise',x=.3,y=0,z=-Zf+1.35,r=.4)]
    ez=-Zf+2.2; fini('zinc',-L+.02,1.5,ez-.4,-L+.4,1.53,ez+.4); M['props'].append(dict(k='l_enregistreur',x=-L+.22,y=1.53,z=ez,r=pi/2)); pt('enregistreur',-L+.8,ez,-pi/2)
    ax=xr-.85; M['props'].append(dict(k='l_alarme',x=ax,y=1.25,z=-P-.23,r=0)); M['points']['alarme']=[ax,0,-P-.75,0]
    x0,x1=1.25,L-.08; r2=np.random.default_rng(len(LIEU)*7+int(L*10)); et=(.15,.85,1.55)
    for y in et: fini('zinc',x0,y-.03,-Zf,x1,y,-Zf+.55)
    for x in(x0+.02,(x0+x1)/2,x1-.02):
        for z in(-Zf+.03,-Zf+.52): fini('zinc',x-.02,0,z-.02,x+.02,2.1,z+.02,'d')
    bloc(x0,0,-Zf,x1,2.1,-Zf+.55); st=c.get('stock',{})
    for i,y in enumerate(et):
        if i in st:
            k,pas=st[i]; x=x0+.25
            while x<x1-.2: M['butin'].append(dict(k=k,x=round(x,3),y=y,z=round(-Zf+.27,3),r=0)); x+=pas
            continue
        x=x0+.08
        while x<x1-.45: w=.3+.18*r2.random(); hh=.25+.25*r2.random(); fini('carton',x,y,-Zf+.05,x+w,y+hh,-Zf+.5); fini('bande',x+w/2-.03,y,-Zf+.045,x+w/2+.03,y+hh+.003,-Zf+.505); x+=w+.04+.2*r2.random()
    if c.get('palette',True): bouquet('palette',-.7,-P-.95,.2); bloc(-1.4,0,-P-1.55,0.0,1.1,-P-.35)
    meuble('extincteur',xr-.75-.35,-P-.24,0,1.0) if 0 else None
    cam(-L+.2,H-.3,-.25,2.3); cam(L-.25,H-.3,-P+.25,-.75); cam(-L+.2,H-.3,-P-.35,2.4)
def dehors():
    rue(0,0) if LIEU!='station' else None
    w=L+.3; sol('granit',-26,-Zf-.3,-w,.15); sol('granit',w,-Zf-.3,26,.15)
    fini('facade',-w-.05,2.92,.28,w+.05,3.78,.42); e=min(2.75,w-.3); panneau('ens_'+LIEU,-e,e,2.94,2.94+e*2*160/1024 if e*2*160/1024<.84 else 3.77,.43); q='laiton' if LIEU not in('laverie','station','pharmacie','telephonie') else 'chrome'
    fini(q,-w-.1,3.78,.25,w+.1,3.83,.46); fini(q,-w-.1,2.87,.25,w+.1,2.92,.46)
    if c['store']:
        n=12
        for i in range(n):
            a=-w+.1+i*(2*w-.2)/n; b=a+(2*w-.2)/n; m='blanc' if i%2 else 'store_t'; quad(0,m,[(a,2.50,1.5),(b,2.50,1.5),(b,2.90,.42),(a,2.90,.42)]); quad(0,m,[(a,2.32,1.5),(b,2.32,1.5),(b,2.50,1.5),(a,2.50,1.5)]); quad(0,m,[(b,2.50,1.495),(a,2.50,1.495),(a,2.90,.415),(b,2.90,.415)]); quad(0,m,[(b,2.32,1.495),(a,2.32,1.495),(a,2.50,1.495),(b,2.50,1.495)])
    elif c.get('neon'):   # liseré lumineux au-dessus et au-dessous de l'enseigne
        for y in(2.80,3.88): fini('neon_t',-w-.02,y,.30,w+.02,y+.035,.36)
        for x in(-w*.55,w*.55): lueur(x,2.70,.62,34,tuple(.25+.75*v for v in lin(c['neon'])),.05)
    h=4.3; top=c.get('haut',14+3*(int(L*10)%3)); fini('pierre',-w,H,-Zf-.3,w,h,.28,'d')
    if LIEU!='station': fini('immeuble',-w,h,-Zf-.3,w,top,.28,'d'); fini('pierre',-w-.2,h-.2,.2,w+.2,h,.5)
    else: fini('zinc',-w-.1,h,-Zf-.4,w+.1,h+.12,.5)
    rg=np.random.default_rng(int(P*100)+len(LIEU)); pal=['rouge','bleu','vert','store_t']
    for k0,(x0,x1) in enumerate(((-26,-w-.1),(w+.1,26))):
        if LIEU=='station': fini('brique',x0,0,-Zf-.3,x1,2.6,-Zf-.05,'d'); bloc(x0,0,-Zf-.3,x1,2.6,-Zf-.05,'mur'); continue
        hh=[13,16,19,22][int(rg.integers(4))]; m=pal[int(rg.integers(4))]; fini('pierre',x0,0,-Zf-.3,x1,4,.25,'d'); fini('immeuble',x0,4,-Zf-.3,x1,hh,.25,'d'); fini('pierre',x0,4,.2,x1,4.25,.45); bloc(x0,0,-Zf-.3,x1,4,.25,'mur')
        for k,a in enumerate(np.arange(x0+1.2,x1-3,4.4)): fini('noir',a,.3,.24,a+3.0,3.0,.30,'n'); quad(0,'globe' if rg.random()<.4 else 'eau',[(a+.15,.5,.31),(a+2.85,.5,.31),(a+2.85,2.6,.31),(a+.15,2.6,.31)]); fini(m,a-.1,2.7,.3,a+3.1,2.95,1.1)
    # la ruelle
    z0=-Zf-.3; sol('asphalte',-26,z0-5.7,26,z0); [fini('brique',a,0,z0-6.3,b,y,z0-5.7,'d') for a,b,y in((-26,-6,9),(-6,8,12),(8,26,8))]; limite(-26,z0-6.1,26,z0-5.7); limite(-14.6,z0-5.7,-14.2,z0); limite(14.2,z0-5.7,14.6,z0); limite(-14.6,z0,-14.2,0); limite(14.2,z0,14.6,0)
    for i,x in enumerate((-3.6,-4.6)): meuble('poubelle',x,z0-.5-.05*i,pi+.2*i,0,(.8,1.15,.9))
    tour(0,'zinc',(-1.6,2.75,z0-.2),[(.16,0),(.15,.05),(.05,.16),(0,.18)],14); tour(0,'globe',(-1.6,2.72,z0-.2),[(0,-.02),(.05,0),(.05,.04)],10); lueur(-1.6,2.55,z0-.45,240,(1,.68,.36),.10)
    for x in(9,-8.5): lueur(x,3.6,z0-5.3,330,(1,.70,.40),.10); tour(0,'globe',(x,3.6,z0-5.55),[(0,-.1),(.08,0),(0,.1)],10)
    tuyau([(-w,3.1,z0-.12),(w,3.1,z0-.12)],.06); tuyau([(w-1,3.1,z0-.12),(w-1,0,z0-.12)],.05)
    pt('entree',xd,2.2,pi); pt('dehors',xd+2,3.0,pi); pt('arriere',-1.6,z0-1.3,0); s0=M['surs'][0]; pt('coffre',s0['x'],-Zf+1.35,pi); pt('sortie_ruelle',-10.5,z0-2.7,-pi/2); pt('sortie_moto',-6.8,z0-2.9,pi/2); pt('sortie_voiture',5.2,z0-2.9,pi/2); pt('sortie_rue',6.0,5.8,pi/2); pt('police1',-11,6,1.2); pt('police2',10,7,-1.2); pt('police3',12.5,z0-3.2,-pi/2)
    M['bornes']=[-15,z0-6.7,15,15]; M['deco']=dict(lot=c.get('lot','produit'),planche=c.get('planche','produits'),store=1 if c['store'] else 0,neon=[.35+.65*v for v in lin(c['neon'])] if c.get('neon') else [],zpol=12.2 if LIEU=='station' else 8.6)
# ───── meubles de boutique
def comptoir(x,z1,z2,m='comptoir',top='plateau',p=.60,patron=None,caisse=.35,terminal=True,h=.94,av='facade'):
    """comptoir le long de z, clients du côté des x petits ; pose aussi le patron et le bouton d'alarme"""
    fini(m,x,0,z1,x+p,h,z2,'d'); fini(top,x-.07,h,z1-.06,x+p+.07,h+.05,z2+.06); fini(av,x-.03,.10,z1+.1,x,h-.1,z2-.1); bloc(x-.05,0,z1-.05,x+p+.05,h+.05,z2+.05); n=max(2,round((z2-z1)/.9)); [fini(m,x-.045,.08,z-.025,x-.01,h-.06,z+.025) for z in np.linspace(z1+.1,z2-.1,n+1)]
    zc=z1+(z2-z1)*(1-caisse); M['caisses']=[dict(x=x+.3,y=h+.05,z=zc,r=-pi/2)]; h+=.05
    if terminal: M['butin'].append(dict(k='terminal',x=x+.17,y=h,z=zc-.55,r=-pi/2))
    px=x+p+(min(L-.40,x+p+1.3)-x-p)*.5; pt('caissier',px,zc,-pi/2); pt('devant',x-.85,zc,pi/2); M['points']['bouton']=[px,0,zc+.55,0]; return h
def casier(x,z,L_,r,h,et,m='comptoir',P_=.34,fond=True,dos=None,mont=None):
    """étagère murale : et = [(hauteur, [objets], pas, décalage)] ; tout ce qui est dessus se vole"""
    k0=compte(0); cs,sn=math.cos(r),math.sin(r); fond and cube(0,dos or m,-L_/2,0,-.02,L_/2,h,.015); n=mont or max(1,round(L_/1.25))
    for i in range(n+1): q=-L_/2+L_*i/n; cube(0,m,q-.018,0,.0,q+.018,h,P_)
    cube(0,m,-L_/2,h-.03,0,L_/2,h,P_); cube(0,m,-L_/2,0,0,L_/2,.09,P_-.02,'d')
    for q in et:
        y=q[0]; cube(0,m,-L_/2,y-.028,.0,L_/2,y,P_); ks,pas=q[1],q[2]; u=-L_/2+pas/2+.05+(q[3] if len(q)>3 else 0); i=0
        while u<L_/2-pas*.35 and ks:
            if all(abs(u-(-L_/2+L_*j/n))>.05 for j in range(n+1)):
                k=ks[i%len(ks)]; b=P_*.52
                if k: M['butin'].append(dict(k=k,x=round(x+u*cs+b*sn,3),y=y,z=round(z-u*sn+b*cs,3),r=round(r,4)))
            i+=1; u+=pas
    Repere(0,x,0,z,r).fin(k0); a,b=x+(P_/2)*sn,z+(P_/2)*cs; w,d=(L_/2*abs(cs)+P_/2*abs(sn),L_/2*abs(sn)+P_/2*abs(cs)); bloc(a-w,0,b-d,a+w,h,b+d)
def etal(x,z,w,p,h,L2,m='blanc',top='plateau',r=0,pied=True):
    """table ou îlot ; L2 = [(objet, le long, en travers, angle)]"""
    if pied: fini(m,x-w/2+.06,0,z-p/2+.06,x+w/2-.06,h-.04,z+p/2-.06,'d')
    else: [fini(m,x+a*(w/2-.05)-.025,0,z+b*(p/2-.05)-.025,x+a*(w/2-.05)+.025,h-.04,z+b*(p/2-.05)+.025,'d') for a in(-1,1) for b in(-1,1)]
    fini(top,x-w/2,h-.04,z-p/2,x+w/2,h,z+p/2); bloc(x-w/2,0,z-p/2,x+w/2,h,z+p/2)
    for k,a,b,q in L2: M['butin'].append(dict(k=k,x=round(x+a,3),y=h,z=round(z+b,3),r=q))
def objet(k,x,z,r=0,y=0,b=None): meuble('l_'+k,x,z,r,y,b)
def butin(k,x,y,z,r=0): M['butin'].append(dict(k=k,x=round(x,3),y=round(y,3),z=round(z,3),r=round(r,4)))
def tableau_mur(i,x,y,z,r,w=1.5,h=1.5):
    cs,sn=math.cos(r),math.sin(r); q=lambda a,b,p:(x+a*cs+p*sn,y+b,z-a*sn+p*cs); quad(0,'panneaux',[q(-w/2,-h/2,.03),q(w/2,-h/2,.03),q(w/2,h/2,.03),q(-w/2,h/2,.03)],[(i/4+.002,0),((i+1)/4-.002,0),((i+1)/4-.002,1),(i/4+.002,1)]); k0=compte(0); cube(0,'noir',-w/2-.03,-h/2-.03,0,w/2+.03,h/2+.03,.028); Repere(0,x,y,z,r).fin(k0)
def clients(*l): [M['pnj'].append([a,b]) for a,b in l]
CN={'tabac':'Tabac du Port','laverie':'Lavomatique','boulangerie':'Au Bon Levain','friperie':'Deuxième Main','station':'Essence de l’Est','pharmacie':'Pharmacie Royale','bar':'Le Zinc','caviste':'La Cave du Palais','telephonie':'Phonéo','preteur':'Crédit du Pont','change':'Change Royal'}[LIEU]
# ───── chaque commerce
def f_tabac():
    coque(); y=comptoir(1.75,-5.6,-1.6,caisse=.40); [butin('grattage',1.95,y,z,-pi/2) for z in(-5.2,-4.85,-2.3,-1.95)]; objet('bonbons',1.45,-1.2,.3,0,(.3,1,.3))
    casier(L-.02,-3.9,4.4,-pi/2,2.45,[(.62,['cartouche_b','cartouche'],.36),(1.02,['cartouche','cartouche_b','cartouche'],.36),(1.42,['cartouche_b','cartouche'],.36),(1.82,['cartouche','cartouche_b'],.36)]); [butin('cartouche' if (i+j)%2 else 'cartouche_b',L-.19,yy+.052,round(-3.9-2.02+.36*(i+.0)+.05*0,3),-pi/2) for i,yy in enumerate((1.02,1.42)) for j in(0,)] if 0 else None
    for z in(-1.5,-2.55,-3.6): objet('journaux',-L+.22,z,pi/2,0,None); bloc(-L,0,z-.5,-L+.4,1.6,z+.5)
    vitrine(-1.35,-4.9,2.0,0,[('cigares',a,0) for a in(-.72,-.36,0,.36,.72)]); rayon(-L+.02,-5.75,2.6,pi/2,False,1.9,5); affiche(2,(-.8,1.85,-P+.03),(0,0,1),.6,.9); affiche(0,(.4,1.85,-P+.03),(0,0,1),.6,.9); objet('gueridon',-.9,-1.2,0,0,(.6,.75,.6)); lueur(L-1,H-.35,-3.8,14,(1,.8,.5),.05)
    objet('carotte',-L-.15,.85,pi/2,3.15); fini('noir',-L-.17,3.78,.35,-L-.13,3.82,.9); lueur(-L-.15,2.4,1.1,46,(1,.16,.10),.10); clients((-2.6,-2.6),(-2.7,-4.0),(.5,-3.0),(.4,-5.6),(-.2,-2.4),(-2.6,-1.0))
def f_laverie():
    coque(); y=comptoir(2.4,-6.6,-5.0,m='blanc',top='blanc',p=.5,caisse=.5)
    for i in range(7): z=-.95-i*.70; objet('lave_linge',-L+.36,z,pi/2,0)
    bloc(-L,0,-5.55,-L+.7,1.1,-.55); fini('blanc',-L,1.10,-5.6,-L+.72,1.14,-.5); [butin('bidon',-L+.30,1.14,-1.1-i*.33,pi/2+.2*(i%3-1)) for i in range(5)]
    for i in range(5): objet('sechoir',L-.38,-1.0-i*.74,-pi/2,0)
    bloc(L-.75,0,-4.36,L,2,-.6); objet('changeur',-1.0,-P+.24,0,0,(.62,1.62,.42)); [butin('monnaie',-.25+i*.27,0.0,-P+.25,.3*i) for i in range(3)]; tableau_mur(2,-2.4,1.75,-P+.01,0,1.5,1.5); tableau_mur(2,.75,1.75,-P+.01,0,.001,.001) if 0 else None
    fini('comptoir',-.55,.42,-4.6,-.05,.47,-1.7); [fini('chrome',-.5,0,z-.03,-.1,.42,z+.03,'d') for z in(-4.4,-3.15,-1.9)]; bloc(-.55,0,-4.6,-.05,.47,-1.7)
    for z,k in((-6.3,0),): fini('chrome',-.9,.05,z,-.86,.9,z+.6)
    affiche(3,(.6,1.8,-P+.03),(0,0,1),.6,.9); fini('neon_t',-L+.02,2.62,-5.6,-L+.05,2.65,-.5); fini('neon_t',L-.05,2.62,-4.4,L-.02,2.65,-.5); lueur(-L+.4,2.5,-3,12,(.5,.85,1),.05); clients((-2.6,-1.6),(-2.6,-3.4),(1.2,-2.2),(1.2,-3.9),(-2.4,-6.2),(.6,-6.0))
def f_boulangerie():
    coque(); 
    # la vitrine à pâtisseries fait comptoir
    y=comptoir(1.55,-5.5,-1.4,m='comptoir',top='marbre_blanc',caisse=.12,p=.62,av='lambris_t'); 
    for i in range(3): boite('verre',1.50,y,-5.4+i*1.02,1.53,y+.36,-4.42+i*1.02,'verre'); objet('patisseries' if i%2==0 else 'croissants',1.84,-4.9+i*1.02,pi/2,y); fini('laiton',1.49,y+.36,-5.4+i*1.02,1.54,y+.385,-4.42+i*1.02)
    butin('gateau',1.88,y,-2.05-.35,0); butin('gateau',1.88,y,-1.75+.0,.2) if 0 else None
    x=L-.02; casier(x,-3.4,3.9,-pi/2,2.35,[(.95,[],1),(1.40,[],1),(1.85,[],1)],P_=.42,dos='lambris_t')
    for i,z in enumerate((-4.9,-4.15,-3.4,-2.65,-1.9)): [objet(['miches','croissants'][(i+j)%2],x-.22,z,-pi/2,yy) for j,yy in enumerate((.95,1.40,1.85))]
    for z in(-4.6,-3.9,-3.2,-2.5): objet('baguettes',x-.30,z,z,.09)
    casier(-L+.02,-3.2,3.4,pi/2,1.9,[(.45,['gateau',None,'gateau'],.42),(.90,['bouteille','bouteille'],.17),(1.35,['gateau',None],.42)],dos='lambris_t'); [ (objet('gueridon',a,b,0,0,(.62,.75,.62)),objet('chaise_b',a-.62,b,pi/2,0,None),objet('chaise_b',a+.1,b-.62,0+.1,0,None)) for a,b in((-1.9,-5.6),)]
    objet('four',-L+.55,-P-1.9,pi/2,0,(1.0,1.95,.9)); objet('four',-L+.55,-P-.75,pi/2,0,(1.0,1.95,.9)); lueur(-L+1.3,1.2,-P-1.3,30,(1,.45,.15),.1); etal(1.3,-P-1.9,1.3,.7,.9,[('petrin',-.35,0,.2),('petrin',.30,.02,-.3)],m='chrome',top='chrome',pied=False)
    for i,xx in enumerate((-1.2,.2)): suspension(xx,-2.4,H,.85,38,(1,.70,.38),.22,'laiton')
    suspension(-.4,-5.2,H,.85,38,(1,.70,.38),.22,'laiton'); affiche(1,(-.9,1.9,-P+.03),(0,0,1),.62,.93); clients((-2.4,-2.2),(-.6,-3.0),(.3,-4.4),(-2.6,-4.3),(-.4,-1.4),(.3,-6.0))
def f_friperie():
    coque(); y=comptoir(2.55,-7.4,-5.4,p=.55,m='lambris_t',caisse=.5)
    for x,z,r in((-1.0,-2.6,pi/2),(-1.0,-5.6,pi/2),(1.35,-2.6,pi/2)): objet('portant',x,z,r,0,(1.7,1.6,.5))
    casier(-L+.02,-3.0,4.2,pi/2,2.2,[(.42,['baskets'],.44),(.80,['baskets','baskets',None],.44),(1.25,['sac_luxe',None,'sac_luxe'],.42),(1.70,['sac_luxe',None,None,'baskets'],.42)],dos='lambris_t')
    # le mur des blousons
    fini('laiton',L-.35,2.02,-4.6,L-.33,2.04,-1.2); [fini('laiton',L-.35,2.02,z-.01,L,2.04,z+.01) for z in(-4.6,-2.9,-1.2)]; [butin('blouson',L-.30,1.95,-1.45-i*.36,-pi/2) for i in range(9)]
    for x,z,r in((-3.4,-.55,.2),(3.1,-.55,-.2),(-2.2,-.6,.1)): objet('mannequin',x,z,r,0,(.5,1.7,.5))
    casier(-L+.02,-6.9,2.6,pi/2,1.9,[(.55,['blouson'],9),(1.0,['montre',None,None,'montre'],.4),(1.45,['sac_luxe',None],.45)],dos='lambris_t') if 0 else casier(-L+.02,-6.9,2.6,pi/2,1.9,[(.55,['baskets'],.44),(1.0,['sac_luxe',None],.45),(1.45,['sac_luxe',None,'baskets'],.45)],dos='lambris_t')
    fini('rouge',.6,.0,-P+.06,2.0,2.3,-P+.10,'n'); [fini('laiton',.5,2.3,-P+.05,2.1,2.34,-P+.13)]; tableau(0,(-1.6,1.8,-P+.02),(0,0,1),.8,1.1,2); [suspension(x,z,H,.7,34,(1,.76,.50),.26,'store_t') for x,z in((-2.6,-1.6),(1.4,-4.6),(0,-7.4))]; clients((-2.4,-3.6),(.2,-3.8),(.2,-1.4),(-2.6,-7.6),(.3,-6.4),(2.7,-3.4))
def f_station():
    coque(); y=comptoir(3.2,-5.4,-1.9,m='blanc',top='plateau',caisse=.35); casier(L-.02,-3.8,3.6,-pi/2,2.4,[(.80,['cartouche','cartouche_b'],.36),(1.20,['cartouche_b','cartouche'],.36),(1.60,['bouteille'],.15),(2.0,['champagne',None],.17)]); butin('grattage',3.45,y,-2.3,-pi/2); butin('grattage',3.45,y,-4.9,-pi/2)
    rayon(-1.4,-4.4,4.0,pi/2); rayon(1.0,-4.6,3.2,pi/2); 
    for z in(-6.9,-5.5,-4.1): meuble('vitrine_frais',-L+.38,z,0,0,(.72,2.04,1.34))
    meuble('congelateur',-.6,-P+.62,0,0,(2.22,1.0,1.18)); casier(-L+.02,-2.0,2.2,pi/2,1.9,[(.40,['bidon'],.20),(.85,['bidon'],.20),(1.35,['casque',None],.36)],m='zinc',dos='zinc'); etal(2.75,-.60,1.2,.50,.95,[],m='blanc'); objet('expresso',2.75,-.60,pi,.95)
    affiche(2,(1.6,1.95,-P+.03),(0,0,1),.62,.93); clients((-3.6,-2.8),(-.2,-3.0),(2.2,-5.8),(-2.6,-6.5),(2.0,-3.4),(-3.4,-.9))
    # la piste : auvent, pompes, totem des prix
    sol('asphalte',-26,.15,26,14.9); limite(-26,14.9,26,15.4); limite(-14.6,0,-14.2,15); limite(14.2,0,14.6,15); [immeuble(a,15,b,25,h) for a,b,h in((-26,-13,13),(-12.6,1.5,19),(2,14,16),(14.5,26,22))]; fini('granit',-26,0,.15,26,.02,1.5,'d')
    fini('blanc',-7.4,4.35,2.4,7.4,4.75,9.6); fini('store_t',-7.45,4.42,2.35,7.45,4.68,9.65); quad(0,'blanc',[(-7.4,4.34,2.4),(7.4,4.34,2.4),(7.4,4.34,9.6),(-7.4,4.34,9.6)])
    for x in(-4.0,4.0):
        fini('granit',x-1.7,0,5.55,x+1.7,.16,6.85,'d'); bloc(x-1.7,0,5.6,x+1.7,.16,6.8) if 0 else None
        for a in(-.85,.85): objet('pompe',x+a,6.2,0,.16); bloc(x+a-.5,0,5.9,x+a+.5,1.9,6.5)
        fini('blanc',x-.16,0,6.05,x+.16,4.4,6.35,'d'); bloc(x-.16,0,6.05,x+.16,4.4,6.35)
        for z in(4.4,8.0): dalle(x,4.31,z,2.2,.35,190,(.95,.98,1))
    fini('noir',9.1,0,3.4,9.3,1.2,3.6,'d'); fini('noir',10.3,0,3.4,10.5,1.2,3.6,'d'); fini('store_t',8.9,1.2,3.38,10.7,4.9,3.62); tableau_mur(3,9.8,3.05,3.60,0,1.6,3.2); bloc(8.9,0,3.35,10.7,3,3.65); lueur(9.8,3,4.6,60,(1,.55,.3),.2); [fini('bande',x-.06,.004,9.9,x+.06,.008,13.5,'dns') for x in range(-12,13,3)]
def f_pharmacie():
    coque(); c['lot']='medicament'; c['planche']='produits_pharma'; y=comptoir(2.1,-6.2,-2.2,m='blanc',top='blanc',av='lambris_t',caisse=.35); casier(L-.02,-4.3,4.6,-pi/2,2.4,[(.55,['medicament'],.22),(.95,['medicament'],.22),(1.35,['medicament'],.22),(1.75,['parfum','parfum',None],.17)],m='blanc')
    rayon(-1.5,-4.2,3.6,pi/2,True,1.55,4); rayon(-L+.03,-4.4,5.4,pi/2,False,2.0,5); rayon(.4,-4.6,2.6,pi/2,True,1.55,4); vitrine(-1.4,-P+.42,2.6,0,[('parfum',-1.1+.22*i,0) for i in range(11)],base='blanc')
    affiche(0,(1.3,1.95,-P+.03),(0,0,1),.62,.93); objet('croix',-L-.2,.95,pi/2,3.35); fini('noir',-L-.22,3.85,.3,-L-.18,3.89,.95); lueur(-L-.2,2.6,1.4,70,(.12,1,.42),.12); objet('changeur',3.3,-.45,pi,0) if 0 else None; clients((-3.0,-2.0),(-.5,-3.2),(1.3,-2.0),(-2.8,-6.6),(-.4,-6.4),(1.3,-5.6))
def f_bar():
    c['susp']=1; coque(); y=comptoir(2.35,-9.2,-3.0,m='comptoir',top='zinc',p=.62,h=1.06,caisse=.25,av='boiserie'); [objet('tabouret',1.95,z,.3*z) for z in(-8.7,-7.8,-6.9,-6.0,-3.4)]; bloc(1.78,0,-8.95,2.12,.75,-5.75); bloc(1.78,0,-3.6,2.12,.75,-3.2); objet('expresso',2.68,-8.5,-pi/2,y)
    fini('laiton',2.28,.2,-9.1,2.31,.23,-3.1); casier(L-.02,-6.2,5.6,-pi/2,2.55,[(.95,['whisky','bouteille'],.17),(1.35,['whisky'],.17),(1.75,['champagne','whisky','bouteille'],.17)],dos='eau'); fini('neon_t',L-.42,2.30,-9.0,L-.39,2.33,-3.4); lueur(L-.8,2.2,-7.6,20,(1,.6,.22),.05); lueur(L-.8,2.2,-4.6,20,(1,.6,.22),.05)
    objet('billard',-2.5,-7.4,pi/2,0,(2.5,.9,1.42)); suspension(-2.5,-6.9,H,1.35,52,(1,.76,.42),.30,'vert'); suspension(-2.5,-7.9,H,1.35,52,(1,.76,.42),.30,'vert'); objet('jukebox',-L+.32,-4.3,pi/2,0,(.86,1.8,.6)); lueur(-L+.95,1.3,-4.3,16,(1,.35,.2),.1); objet('flipper',-3.4,-P+.95,pi,0,(.6,1.6,1.5)) if 0 else objet('flipper',-L+1.0,-P+1.0,0,0,(.6,1.6,1.5))
    for a,b in((-3.7,-1.9),(.2,-1.7),(.2,-4.4)): objet('gueridon',a,b,0,0,(.62,.75,.62)); objet('chaise_b',a-.62,b+.05,pi/2+.2); objet('chaise_b',a+.12,b-.64,.1); suspension(a,b,H,1.05,20,(1,.62,.28),.2,'noir')
    for z in(-8.4,-7.0,-5.0,-3.6): suspension(2.6,z,H,.95,20,(1,.62,.28),.16,'laiton')
    lueur(-1.6,2.95,-3.4,16,(1,.66,.36),.1,False); lueur(-.2,2.95,-9.6,24,(1,.66,.36),.1); tableau_mur(1,-1.2,1.9,-P+.01,0,1.3,1.3); [tableau(0,(-L+.02,1.95,z),(1,0,0),.7,.95,i) for i,z in enumerate((-2.0,-6.5,-8.4))]; clients((-3.9,-3.2),(.9,-3.0),(.9,-6.4),(-.6,-7.4),(-.4,-9.8),(-2.4,-5.3))
def f_caviste():
    coque(); y=comptoir(1.9,-6.4,-4.0,p=.55,caisse=.5)
    V=[(.42,['bouteille','bouteille',None],.15),(.86,['bouteille',None],.15),(1.30,['champagne',None],.16),(1.74,['grand_cru',None],.42)]
    casier(-L+.02,-4.4,7.0,pi/2,2.25,V); casier(L-.02,-2.3,3.0,-pi/2,2.25,V[:3]+[(1.74,['champagne',None],.17)]); casier(-.6,-P+.02,4.6,0,2.25,[(.42,['bouteille',None],.15),(.86,['champagne',None],.17),(1.30,['whisky',None],.2),(1.74,['grand_cru'],.44)])
    casier(L-.02,-5.4,2.6,-pi/2,2.1,[(1.0,['whisky'],.18),(1.45,['whisky',None],.18)])
    for x,z in((-1.3,-2.4),(-1.0,-4.9)):   # tonneaux
        a=np.linspace(0,1,9); tour(0,'comptoir',(x,0,z),[(0,.86)][:0]+[(.27+.07*sin(pi*q),.86*q) for q in a]+[(.24,.86),(.24,.83),(0,.83)],22); [tour(0,'zinc',(x,yy,z),[(.31+d,0),(.315+d,.05)],22) for yy,d in((.14,.0),(.36,.03),(.52,.03),(.70,.0))]; bloc(x-.32,0,z-.32,x+.32,.87,z+.32); [butin('grand_cru' if i==1 else 'champagne',x+[-.13,0,.13][i],.83,z+[.05,-.10,.07][i],.4*i) for i in(0,2)]
    [suspension(x,z,H,.8,34,(1,.66,.34),.2,'zinc') for x,z in((-1.3,-2.4),(-1.0,-4.9),(1.0,-3.4),(2.3,-5.2))]; clients((-2.7,-1.6),(.3,-3.6),(-2.5,-5.6),(.6,-6.4),(1.0,-1.9),(-2.6,-3.6))
def f_telephonie():
    coque(); y=comptoir(2.2,-6.0,-4.2,m='blanc',top='blanc',p=.5,caisse=.5)
    for x in(-2.4,.0): 
        etal(x,-3.2,.95,2.6,.92,[(k,s_*.24,-1.05+i*.42,pi/2 if s_>0 else -pi/2) for s_ in(-1,1) for i,k in enumerate(('mobile','mobile','tablette' if x<-1 else 'ordinateur','mobile','mobile') if x<-1 or s_>0 else ('ordinateur',None,'ordinateur',None,'mobile')) if k],m='comptoir',top='blanc',pied=False); fini('neon_t',x-.44,.86,-4.48,x+.44,.875,-1.92)
    casier(-L+.02,-4.3,5.0,pi/2,2.1,[(.55,['console',None],.40),(1.0,['casque','casque',None],.26),(1.45,['mobile','mobile','casque'],.24)],m='blanc'); casier(L-.02,-2.6,3.0,-pi/2,2.1,[(.55,['ordinateur',None],.45),(1.0,['tablette',None],.36),(1.45,['mobile'],.26)],m='blanc'); casier(-1.3,-P+.02,4.0,0,2.1,[(.55,['console'],.42),(1.0,['photo',None],.26),(1.45,['casque',None,'mobile'],.26)],m='blanc')
    [fini('neon_t',-L+.03,2.3+k*.12,-6.8,-L+.05,2.33+k*.12,-1.8) for k in(0,1)]; clients((-3.4,-1.4),(-1.2,-1.4),(-1.2,-4.0),(1.2,-2.4),(-3.3,-5.6),(1.0,-5.2))
def f_preteur():
    c.update(annexe=2,k1=2); coque(); y=comptoir(1.95,-6.8,-3.0,caisse=.35)
    # grille du guichet
    for z in np.arange(-6.7,-3.0,.14):
        if not -4.75<z<-3.95: tube(0,'laiton',[(2.25,y,z),(2.25,y+1.0,z)],.007,5)
    [fini('laiton',2.235,yy,-6.8,2.265,yy+.03,-3.0) for yy in(y+.98,)]; 
    vitrine(-2.6,-2.6,2.0,pi/2,[('montre',a,b) for a in(-.7,-.35,0,.35,.7) for b in(-.12,.13)],base='boiserie'); vitrine(-2.6,-5.6,2.0,pi/2,[(['bague','bague_saphir','collier'][i%3],-.7+.35*i,0) for i in range(5)],base='boiserie'); vitrine(.1,-4.2,1.8,pi/2,[('pieces_or',-.6,0),('pieces_or',-.2,0),('montre_or',.2,.1),('montre',.45,-.1),('photo',.65,.12)],base='boiserie')
    [butin('guitare',-L+.09,1.15,z,pi/2) for z in(-3.4,-4.3)]; [butin('guitare',x,1.15,-P+.09,0) for x in(-1.6,-.7)]; fini('comptoir',-L+.0,2.10,-5.0,-L+.05,2.16,-2.9)
    casier(L-.02,-4.9,4.0,-pi/2,2.3,[(.70,['photo','casque',None],.30),(1.12,['ordinateur',None,'console'],.42),(1.54,['photo',None,'montre'],.28)]); casier(-3.3,-P+.02,2.2,0,2.1,[(.55,['console',None],.42),(1.0,['photo'],.24),(1.45,['whisky',None],.24)]); M['butin'].append(dict(k='toile',x=.75,y=1.75,z=-P+.03,r=0,i=3))
    pt('garde',xd-1.6,-1.2,pi); [suspension(x,z,H,.8,36,(1,.72,.40),.22,'laiton') for x,z in((-1.2,-2.0),(-1.2,-5.4),(1.2,-7.2))]; clients((-1.2,-1.6),(-1.3,-4.0),(1.1,-2.0),(1.1,-5.6),(-1.2,-7.0),(-3.6,-1.0))
def f_change():
    c.update(k1=3,t1='electronique',annexe=2,palette=False); coque(); y=comptoir(1.1,-5.4,-1.4,m='boiserie',top='plateau',caisse=.3,p=.62)
    # vitre blindée : on passe par le côté
    for a,b in((-5.4,-3.35),(-2.75,-1.4)): boite('verre',1.40,y,a,1.44,y+1.15,b,'verre')
    fini('laiton',1.38,y+1.15,-5.42,1.46,y+1.19,-1.38); [fini('laiton',1.38,y,z-.02,1.46,y+1.15,z+.02) for z in(-5.4,-3.35,-2.75,-1.4)]; [butin('devises',1.60,y,z,-pi/2) for z in(-5.1,-4.8,-4.5,-4.2,-1.9,-1.65)]
    casier(L-.02,-3.4,3.6,-pi/2,2.0,[(.55,['devises',None],.24),(.95,['devises',None],.24),(1.35,['pieces_or',None,'devises'],.30)]); tableau_mur(0,-L+.01,1.85,-3.2,pi/2,2.0,2.0); tableau_mur(0,-1.4,1.9,-P+.01,0,1.7,1.7); fini('laiton',-1.6,.0,-.0,-1.6,.0,.0) if 0 else None
    [poser('corde',x,0,z,r_) for x,z,r_ in((-.7,-2.6,0),(-.7,-4.8,0))]; bloc(-.85,0,-5.8,-.55,.9,-1.6) if 0 else None; bouquet('plante',-L+.55,-P+.55); bouquet('plante',-L+.55,-.75); pt('garde',xd-1.5,-1.0,pi); clients((-1.9,-1.8),(.2,-2.2),(-1.9,-4.0),(.2,-3.8),(-1.7,-5.4),(.2,-5.6))
def miroir():
    TXT=('panneaux','affiches','tableaux','ens_'+LIEU)
    for m,l in geo[0].items():
        for i,(V,N,U) in enumerate(l):
            V=np.array(V,float)[:,::-1].copy(); V[...,0]*=-1
            if N is not None: N=np.array(N,float)[:,::-1].copy(); N[...,0]*=-1
            if U is not None:
                U=np.array(U,float)[:,::-1].copy()
                if m in TXT: U[...,0]=U[...,0].min()+U[...,0].max()-U[...,0]
            l[i]=(V,N,U)
    for k in('boxes','floors','ceils','zones'):
        for b in M[k]: b['x0'],b['x1']=-b['x1'],-b['x0']
    for g in M['gates'].values(): g['x0'],g['x1']=-g['x1'],-g['x0']
    for k in('props','lamps','surs','cams','vitrines','butin','caisses'):
        for b in M[k]: b['x']=-b['x']; 'r' in b and b.update(r=-b['r'])
    for l in M['lots']: l['x']=-l['x']; l['r']=-l['r']; [q.__setitem__(0,-q[0]) for q in l['items']]
    for q in M['doors']: q.update(c=-q['c']) if q['axis']=='z' else q.update(ce=-q['ce'])
    for p in M['points'].values(): p[0]=-p[0]; p[3]=-p[3]
    for p in M['pnj']: p[0]=-p[0]
    for l in JEU: l['x']=-l['x']
    PONCT[:]=[(-x,*q) for x,*q in PONCT]
globals()['f_'+LIEU](); dehors()
if c.get('miroir'): miroir()
M['teintes']={k:[round(x,3) for x in v] for k,v in TE.items()}
