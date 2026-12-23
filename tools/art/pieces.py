# pièces d'architecture et objets du décor (coordonnées du jeu : x est, y haut, z sud)
from math import sin,cos,pi
def colonne(g,x,z):
    cube(g,'plateau',x-.64,0,z-.64,x+.64,.30,z+.64,'d')
    A=np.linspace(-pi/2,pi/2,7); to=lambda r,y,h:[(r+h/2*cos(a),y+h/2+h/2*sin(a)) for a in A]
    tour(g,'marbre_blanc',(x,0,z),[(.60,.30),(.60,.34)]+to(.54,.34,.13)+[(.52,.49)]+[(.52-.045*sin(t),.49+.09*t/pi) for t in np.linspace(0,pi,6)]+to(.485,.58,.09)+[(.47,.69)],32)
    tour(g,'laiton',(x,0,z),[(.50,.69),(.505,.70),(.505,.73),(.47,.745)],32)
    tour(g,'colonne',(x,0,z),[(.455,.745),(.462,.9),(.462,3),(.45,5.2),(.425,7.55),(.42,7.72)],cann=20)
    tour(g,'laiton',(x,0,z),[(.42,7.72)]+to(.415,7.72,.07)+[(.40,7.8)],32)
    tour(g,'marbre_blanc',(x,0,z),[(.385,7.79),(.37,7.95),(.39,8.2),(.46,8.4),(.56,8.5)],24)
    for et,(n,y0,h,av,d0) in enumerate(((8,7.8,.34,.15,0),(8,7.92,.46,.19,pi/8))):
        for i in range(n):
            a=2*pi*i/n+d0; t=np.linspace(0,1,8); u=np.linspace(-1,1,5); V=[]
            for q in t: ou=.40+av*q**3*.9+.015; yy=y0+h*sin(min(1,q*1.12)*pi/2)-(.09*max(0,q-.78)/.22); la=.145*(1-.75*q**4)*(1+.10*sin(q*18)); V.append([(x+(ou-.05*k*k)*sin(a)+la*k*cos(a),yy-.03*k*k*q,z+(ou-.05*k*k)*cos(a)-la*k*sin(a)) for k in u])
            V=np.array(V); patch(g,'laiton',V,normales(V,False))
    for sx in(-1,1):
        for sz in(-1,1):   # volutes d'angle
            t=np.linspace(0,3.6*pi,22); r=.13*np.exp(-t*.17); cx,cy=.50,8.40; P=[(x+sx*(cx+q*cos(k+pi/2)*.7),cy+q*sin(k+pi/2),z+sz*(cx+q*cos(k+pi/2)*.7)) for q,k in zip(r,t)]; tube(g,'laiton',P,np.linspace(.03,.018,22),6)
    cube(g,'marbre_blanc',x-.58,8.50,z-.58,x+.58,8.60,z+.58); cube(g,'marbre_blanc',x-.66,8.60,z-.66,x+.66,8.70,z+.66); cube(g,'plafond_hall',x-.62,8.70,z-.62,x+.62,9,z+.62,'u')
def balustrade(g,x0,y0,z0,x1,y1,z1):
    ex=x1-x0>z1-z0; L=(x1-x0) if ex else (z1-z0); n=max(1,int(L/.27)); cx,cz=(x0+x1)/2,(z0+z1)/2; w=.09
    def b(a0,ya,a1,yb,l,m): cube(g,m,*((x0+a0,ya,cz-l,x0+a1,yb,cz+l) if ex else (cx-l,ya,z0+a0,cx+l,yb,z0+a1)))
    b(0,y0,L,y0+.13,.10,'marbre_blanc'); b(0,y1-.10,L,y1-.03,.085,'marbre_blanc'); b(0,y1-.03,L,y1+.02,.115,'plateau')
    pas=max(1,round(L/3.5))
    for i in range(pas+1): q=min(max(L*i/pas,.13),L-.13); b(q-.13,y0,q+.13,y1-.03,.125,'marbre_blanc')
    H=y1-.10-y0-.13
    for i in range(n):
        q=(i+.5)*L/n
        if min(abs(q-L*k/pas) for k in range(pas+1))<.2: continue
        c=(x0+q,y0+.13,cz) if ex else (cx,y0+.13,z0+q); tour(g,'marbre_blanc',c,[(.055,0),(.055,.05),(.032,.09),(.036,.13),(.062,.26),(.066,.33),(.05,.48),(.028,.64),(.026,H-.12),(.04,H-.09),(.04,H-.05),(.055,H-.04),(.055,H)],10)
def plinthe(g,b):
    x0,x1,z0,z1,y=b['x0'],b['x1'],b['z0'],b['z1'],b['y0']; e=.022; h=y+(4.3 if y==0 else 3.9); ax='n s' if x1-x0>z1-z0 else 'w e'
    cube(g,'comptoir',x0-e,y,z0-e,x1+e,y+.13,z1+e,'d'); cube(g,'marbre_blanc' if b['m']=='platre' else 'comptoir',x0-e*1.6,h-.12,z0-e*1.6,x1+e*1.6,h-.0,z1+e*1.6,'u')
def cadre_lampe(g,x,y,z,w,d):
    e=.07 if y>8 else .045; m='laiton' if y>4 or g==0 else 'zinc'
    for a in((x-w-e,z-d-e,x+w+e,z-d),(x-w-e,z+d,x+w+e,z+d+e),(x-w-e,z-d,x-w,z+d),(x+w,z-d,x+w+e,z+d)): cube(g,m,a[0],y-.06,a[1],a[2],y+.05,a[3])
def immeuble(x0,z0,x1,z1,h):
    h=round((h-4)/3)*3+4; cube(0,'immeuble',x0,4,z0,x1,h,z1,'du'); e=.35; cube(0,'pierre',x0-e,h,z0-e,x1+e,h+.5,z1+e); cube(0,'pierre',x0-.2,3.6,z0-.2,x1+.2,4,z1+.2); cube(0,'pierre',x0,0,z0,x1,3.6,z1,'du')
    b=[(x0,h+.5,z0),(x1,h+.5,z0),(x1,h+.5,z1),(x0,h+.5,z1)]; k=1.6; t=[(x0+k,h+4,z0+k),(x1-k,h+4,z0+k),(x1-k,h+4,z1-k),(x0+k,h+4,z1-k)]
    quad(0,'zinc',[b[1],b[0],t[0],t[1]]); quad(0,'zinc',[b[3],b[2],t[2],t[3]]); quad(0,'zinc',[b[0],b[3],t[3],t[0]]); quad(0,'zinc',[b[2],b[1],t[1],t[2]]); quad(0,'zinc',[t[0],t[3],t[2],t[1]])
    r=np.random.default_rng(int(abs(x0*7+z0)))
    for _ in range(3): a,c=x0+3+r.random()*(x1-x0-6),z0+3+r.random()*max(.1,z1-z0-6); cube(0,'brique',a-.5,h+3.5,c-1.1,a+.5,h+5.6,c+1.1); [tour(0,'brique',(a,h+5.6,c+q),[(.14,0),(.12,.5)],8) for q in(-.7,0,.7)]
    # vitrines et lucarnes, côté banque
    if z0>40:
        for a in np.arange(x0+1.2,x1-3,4.2): cube(0,'noir',a,.3,z0-.12,a+3.2,3.1,z0,'s'); quad(0,'globe' if r.random()<.35 else 'eau',[(a+3.0,.5,z0-.13),(a+.2,.5,z0-.13),(a+.2,2.5,z0-.13),(a+3.0,2.5,z0-.13)]); cube(0,['rouge','bleu','vert'][int(r.integers(3))],a-.1,2.75,z0-.9,a+3.3,2.95,z0)
        for a in np.arange(x0+3,x1-2,4.4): cube(0,'pierre',a-.7,h+.5,z0+.2,a+.7,h+2.6,z0+1.6); quad(0,'eau',[(a+.45,h+.8,z0+.19),(a-.45,h+.8,z0+.19),(a-.45,h+2.3,z0+.19),(a+.45,h+2.3,z0+.19)])
    if abs(x0)>40 and z0<30:
        pass
# ── meubles et objets (chacun dans son repère : face avant vers +z)
def o_plante(g):
    tour(g,'plateau',(0,0,0),[(.0,0),(.22,0),(.24,.05),(.33,.42),(.36,.46),(.36,.52),(.31,.52),(.30,.44),(0,.44)],24); tour(g,'laiton',(0,0,0),[(.335,.40),(.35,.405),(.35,.425),(.342,.43)],24); r=np.random.default_rng(3)
    for i in range(26):
        a=i*2.399; L=.75+.55*r.random(); el=.35+1.05*(i/26); t=np.linspace(0,1,9); w=.055+.03*r.random(); V=[]
        for q in t: s=L*q; ou=s*cos(el)+.25*q*q*L; yy=.46+s*sin(el)-.62*L*q**2.6*(1.25-el*.6); la=w*sin(pi*min(1,q*.93+.07))**.7; V.append([(ou*sin(a)+la*k*cos(a),yy+abs(k)*.022,ou*cos(a)-la*k*sin(a)) for k in(-1,0,1)])
        V=np.array(V); U=np.dstack([np.tile(np.array([.1,.5,.9]),(9,1)),np.tile(t[:,None],(1,3))]); patch(g,'feuille',V,normales(V,False),U)
def o_corde(g):
    for z in(-.95,.95): tour(g,'laiton',(0,0,z),[(0,0),(.16,0),(.16,.02),(.05,.045),(.022,.07),(.022,.86),(.034,.87),(.034,.91),(.02,.925),(.045,.96),(.045,.99),(0,1.02)],18)
    t=np.linspace(0,1,15); tube(g,'rouge',[(0,.88-.30*(1-(2*q-1)**2),-.93+1.86*q) for q in t],.022,8)
def o_canape(g,L=2.2):
    for x in(-L/2+.1,L/2-.1): coussin(g,'cuir',x-.12,.12,-.45,x+.12,.62,.45)
    coussin(g,'cuir',-L/2+.05,.12,-.48,L/2-.05,.84,-.22); n=3 if L>1.5 else 1
    for i in range(n): a=-L/2+.21+(L-.42)*i/n; b=a+(L-.42)/n; coussin(g,'cuir',a+.01,.26,-.25,b-.01,.47,.42); coussin(g,'cuir',a+.02,.44,-.30,b-.02,.80,-.12)
    cube(g,'comptoir',-L/2+.06,.08,-.42,L/2-.06,.2,.40)
    for x in(-L/2+.12,L/2-.12):
        for z in(-.38,.36): tour(g,'laiton',(x,0,z),[(.02,0),(.03,.08)],8)
def o_fauteuil(g): o_canape(g,.95)
def o_biblio(g,L=5.4,h=2.6):
    n=round(L/.9); cube(g,'comptoir',-L/2,0,-.22,L/2,h,-.18); cube(g,'comptoir',-L/2-.03,h,-.24,L/2+.03,h+.07,.28); cube(g,'comptoir',-L/2-.05,h+.07,-.24,L/2+.05,h+.12,.32); cube(g,'comptoir',-L/2-.02,0,-.2,L/2+.02,.14,.24,'d')
    for i in range(n+1): x=-L/2+L*i/n; cube(g,'comptoir',x-.025,.14,-.18,x+.025,h,.22,'d')
    for i in range(n):
        x0,x1=-L/2+L*i/n+.025,-L/2+L*(i+1)/n-.025; cube(g,'boiserie',x0,.14,-.16,x1,.80,.20,'d'); tour(g,'laiton',((x0+x1)/2,.5,.20),[(.018,0),(.018,.03),(0,.035)],8,'z')
        for k in range(3): y=.80+.6*k; cube(g,'comptoir',x0,y,-.18,x1,y+.03,.19); u=(i*.37+k*.21)%1; v=1-(k+1)/4; quad(g,'livres',[(x0,y+.03,.10),(x1,y+.03,.10),(x1,y+.55,.10),(x0,y+.55,.10)],[(u,v+.012),(u+.82,v+.012),(u+.82,v+.245),(u,v+.245)])
def o_globe(g):
    a=np.linspace(-pi/2,pi/2,17); tour(g,'bleu',(0,.82,0),[(.30*cos(t),.30*sin(t)) for t in a],32); tour(g,'laiton',(0,.82,0),[(.33,-.015),(.37,-.015),(.37,.015),(.33,.015)],36); t=np.linspace(0,2*pi,33); tube(g,'laiton',[(.345*sin(q),.82+.345*cos(q),0) for q in t],.012,6)
    for i in range(3): q=2*pi*i/3; tube(g,'comptoir',[(.34*sin(q),.80,.34*cos(q)),(.20*sin(q),.4,.20*cos(q)),(.32*sin(q),0,.32*cos(q))],.025,8)
def o_table(g):
    cube(g,'metal',-1.3,.84,-.55,1.3,.90,.55); cube(g,'zinc',-1.26,.80,-.51,1.26,.84,.51)
    for x in(-1.2,1.2):
        for z in(-.46,.46): cube(g,'zinc',x-.03,0,z-.03,x+.03,.8,z+.03,'d')
    cube(g,'metal',-1.2,.22,-.46,1.2,.25,.46)
def o_palette(g):
    for z in(-.5,-.17,.17,.5): cube(g,'comptoir',-.6,.10,z-.07,.6,.13,z+.07)
    for x in(-.52,0,.52): cube(g,'comptoir',x-.05,0,-.55,x+.05,.10,.55)
    for x,z,y,a in((-.29,-.26,.13,0),(.30,-.25,.13,0),(-.28,.27,.13,0),(.29,.28,.13,0),(-.2,-.1,.63,.1),(.32,.05,.63,-.05)): cube(g,'carton',x-.27,y,z-.24,x+.27,y+.48,z+.24); cube(g,'bande',x-.275,y+.2,z-.03,x+.275,y+.485,z+.03)
def o_futs(g):
    for x,z,m in((-.3,-.28,'bleu'),(.31,-.2,'rouge'),(0,.3,'bleu')): tour(g,m,(x,0,z),[(0,0),(.28,0),(.28,.28),(.295,.30),(.28,.32),(.28,.57),(.295,.59),(.28,.61),(.28,.86),(.29,.88),(.26,.88),(.25,.86),(0,.86)],24)
def o_lampe_bureau(g):
    tour(g,'laiton',(0,0,0),[(0,0),(.09,0),(.09,.015),(.03,.03),(.012,.05),(.012,.30),(0,.31)],16); t=np.linspace(-.17,.17,2); a=np.linspace(-.15*pi,1.15*pi,9); V=np.array([[(x,.30+.06*sin(q),.07*cos(q)) for x in t] for q in a]); patch(g,'vert',V,normales(V,False)); quad(g,'globe',[(-.15,.285,-.05),(.15,.285,-.05),(.15,.285,.05),(-.15,.285,.05)])
OBJ={k[2:]:v for k,v in list(globals().items()) if k.startswith('o_')}
def poser(k,x,y,z,r=0,g=None,**kw):
    g=grp(y) if g is None else g; k0=compte(g); OBJ[k](g,**kw); Repere(g,x,y,z,r).fin(k0)
def applique(g,x,y,z,nx,nz,e=26):
    """applique murale en laiton, globe allumé"""
    k0=compte(g); tour(g,'laiton',(0,0,0),[(.0,0),(.09,0),(.09,.02),(.03,.04),(.03,.05)],16,'z'); t=np.linspace(0,1,9); tube(g,'laiton',[(0,-.16*sin(q*pi)*.8+.05*q,.04+.18*q) for q in t],.012,7); tour(g,'laiton',(0,.03,.22),[(.02,0),(.07,.05),(.075,.07)],16); a=np.linspace(-pi/2,pi/2,10); tour(g,'globe',(0,.19,.22),[(.095*cos(q),.11*sin(q)) for q in a],16); Repere(g,x,y,z,math.atan2(nx,nz)).fin(k0); PONCT.append((x+nx*.34,y+.2,z+nz*.34,e,(1,.70,.40),.10))
