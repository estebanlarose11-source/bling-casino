# Les lieux de la campagne : planque, épicerie, bijouterie, et tous les petits commerces (lieu_commerce.py). Construit le décor, calcule sa lumière (tools/lumiere) et écrit
# assets/decor/<lieu>.glb + <lieu>_lum.webp + <lieu>_dir.webp et godot/data/<lieu>.json (murs, sols, meubles, butin, points).
# python3 tools/art/lieux.py <planque|epicerie|bijouterie> <taille lumière> <rayons>     (rayons 0 = géométrie et plan seulement)
import sys,os,json,math
LIEU,SZ_,SPP_=sys.argv[1],sys.argv[2],sys.argv[3]; sys.argv=['x',SZ_,SPP_]
_s=open('tools/art/decor.py').read(); _p=lambda a,b=None:_s[_s.index(a):(_s.index(b) if b else None)]
M={k:[] for k in('boxes','floors','ceils','ramps','props','lamps','coffres','zones','vans','links','doors','butin','vitrines','lots','surs','cams','pnj')}; M['gates']={}; M['points']={}
exec(_s[:_s.index('PONCT=[]')].replace("M=json.load(open('/tmp/map.json')); ",""))
def grp(y,x=0,z=0): return 0
PONCT=[]; exec(open('tools/art/pieces.py').read().replace('if z0>40:','if z0>14:'))
TX.update({'parquet':('parquet',2.4),'carrelage':('carrelage',2.4),'brique_claire':('brique_claire',2.2),'rideau_bleu':(None,1,(.025,.04,.17)),'liege':('liege',1),'rideau_fer':('rideau_fer',1.5),'produits':('produits',1),'affiches':('affiches',1),'tableau_plan':('tableau_plan',1),'tableau_equipe':('tableau_equipe',1),'plan_ville':('plan_ville',1),
 'ens_epicerie':('ens_epicerie',1),'ens_bijou':('ens_bijou',1),'velours':(None,1,(.018,.028,.075)),'blanc':(None,1,(.66,.65,.62)),'vert_devanture':(None,1,(.02,.09,.05)),'nuit':(None,1,(.012,.016,.035)),'neon':(None,1,(1,1,1)),'bois':('bois',1.6)})
# ───── outils
def boite(m,x0,y0,z0,x1,y1,z1,t='meuble'): M['boxes'].append(dict(x0=x0,y0=y0,z0=z0,x1=x1,y1=y1,z1=z1,m=m,t=t))
def bloc(x0,y0,z0,x1,y1,z1,t='meuble'): boite('rien',x0,y0,z0,x1,y1,z1,t)          # collision et ombre seulement
def limite(x0,z0,x1,z1): boite('rien',x0,0,z0,x1,6,z1,'limite')
def mur(m,ax,c,a,b,h,trous=(),e=.15,y0=0,cadre=True):
    """mur droit : ax='x' va de x=a à x=b à la profondeur z=c ; trous = [(centre, largeur, bas, haut)]"""
    q=lambda u,v,w,x:boite(m,*((u,w,c-e,v,x,c+e) if ax=='x' else (c-e,w,u,c+e,x,v)),'mur') if v-u>.01 and x-w>.01 else None
    p=a
    for ce,l,b0,b1 in sorted(trous): q(p,ce-l/2,y0,h); q(ce-l/2,ce+l/2,b1,h); q(ce-l/2,ce+l/2,y0,b0); p=ce+l/2; (b0<.05 and cadre) and M['doors'].append(dict(axis=ax,c=c,ce=ce,w=l,h=b1,y=0,th=2*e))
    q(p,b,y0,h)
def sol(m,x0,z0,x1,z1,y=0): M['floors'].append(dict(x0=x0,z0=z0,x1=x1,z1=z1,y=y,m=m))
def plaf(m,x0,z0,x1,z1,y): M['ceils'].append(dict(x0=x0,z0=z0,x1=x1,z1=z1,y=y,m=m))
def zone(n,x0,z0,x1,z1,l,h=4): M['zones'].append(dict(n=n,x0=x0,z0=z0,x1=x1,z1=z1,y=0,l=l,h=h))
def dalle(x,y,z,w,d,e,c=(1,.93,.82)): M['lamps'].append(dict(x=x,y=y,z=z,w=w,d=d,e=e,c=list(c),q='dalle'))
JEU=[]                                                              # lumières ponctuelles à reprendre dans le jeu
def lueur(x,y,z,e,c=(1,.70,.40),r=.06,jeu=True): PONCT.append((x,y,z,e,c,r)); jeu and JEU.append(dict(x=x,y=y+.4,z=z,w=.3,d=.3,e=e*1.5,c=list(c),q='point'))
def pt(n,x,z,r=0,y=0): M['points'][n]=[x,y,z,r]
def meuble(k,x,z,r=0,y=0,b=None):
    M['props'].append(dict(k=k,x=x,y=y,z=z,r=r))
    if b: c,s=abs(math.cos(r)),abs(math.sin(r)); w,d=(b[0]*c+b[2]*s)/2,(b[0]*s+b[2]*c)/2; bloc(x-w,y,z-d,x+w,y+b[1],z+d)
def suspension(x,z,h,long,e=60,c=(1,.72,.42),r=.24,m='zinc'):
    """lampe suspendue à abat-jour"""
    y=h-long; tube(0,'noir',[(x,h,z),(x,y+.25,z)],.008,5); tour(0,'laiton',(x,h,z),[(0,-.03),(.05,-.03),(.05,0)],12); tour(0,m,(x,y,z),[(r,0),(r*.96,.05),(r*.55,.17),(.05,.24),(.04,.30),(0,.31)],24); tour(0,'blanc',(x,y,z),[(.03,.22),(r*.5,.155),(r*.92,.045),(r*.985,0)],24)
    a=np.linspace(-pi/2,pi/2,9); tour(0,'globe',(x,y+.07,z),[(.055*cos(q),.06*sin(q)) for q in a],14); lueur(x,y-.02,z,e,c)
def fini(m,x0,y0,z0,x1,y1,z1,skip=''): cube(0,m,x0,y0,z0,x1,y1,z1,skip)
def panneau(m,x0,x1,y0,y1,z,s=1,uv=(0,1,0,1)):
    """image à plat dans un plan z = constante ; s=1 : vue depuis z+"""
    a,b=(x0,x1) if s>0 else (x1,x0); quad(0,m,[(a,y0,z),(b,y0,z),(b,y1,z),(a,y1,z)],[(uv[0],uv[2]),(uv[1],uv[2]),(uv[1],uv[3]),(uv[0],uv[3])])
def affiche(i,c,n,w=.62,h=.93):
    c=np.array(c,float); n=np.array(n,float); u=np.cross((0,1,0),n); q=lambda a,b,p:tuple(c+u*a+np.array((0,b,0))+n*p); U0,U1=i/4+.002,(i+1)/4-.002
    quad(0,'affiches',[q(-w/2,-h/2,.012),q(w/2,-h/2,.012),q(w/2,h/2,.012),q(-w/2,h/2,.012)],[(U0,0),(U1,0),(U1,1),(U0,1)])
def bouquet(k,x,z,r=0,**kw): poser(k,x,0,z,r,0,**kw)
rng=np.random.default_rng(12); RB='vert_devanture'
def rayon(x,z,L,r,double=True,h=1.75,et=4,mur_=False):
    """rayonnage d'épicerie posé dans l'axe r (r=0 : long en x, face vers z+) ; ses produits se volent par lots d'un mètre"""
    k0=compte(0); P=.36; e=[.16+i*(h-.30)/et for i in range(et)]; f=[1,-1] if double else [1]
    cube(0,'blanc',-L/2,.10,-.02,L/2,h,.02); cube(0,'noir',-L/2,0,-P if double else -.02,L/2,.10,P,'d')
    for s in f:
        for y in e: cube(0,'blanc',-L/2,y-.025,min(.02*s,P*s),L/2,y,max(.02*s,P*s)); cube(0,RB,-L/2,y-.03,min(P*s,(P+.012)*s),L/2,y+.012,max(P*s,(P+.012)*s))
    for q in(-1,1): cube(0,'blanc',q*L/2-.02,0,-P if double else -.02,q*L/2+.02,h,P,'d')
    rep=Repere(0,x,0,z,r); rep.fin(k0); c,s_=math.cos(r),math.sin(r); n=max(1,round(L))
    for s in f:
        for j in range(n):
            I=[]
            for y in e:
                u=-L/2+.03+j*(L-.06)/n; fin=u+(L-.06)/n; t=int(rng.integers(64)); w=[.115,.15,.085,.20][int(rng.integers(4))]; hh=min((h-.30)/et-.07,[.20,.27,.24,.30][int(rng.integers(4))])
                while u+w<=fin+1e-6:
                    if rng.random()<.35: t=int(rng.integers(64)); w=[.115,.15,.085,.20][int(rng.integers(4))]; hh=min((h-.30)/et-.07,[.20,.27,.24,.30][int(rng.integers(4))])
                    if u+w>fin: break
                    if rng.random()<.94: a,b=(u+w/2)*s,(P-.09)*s; I.append([round(float(v),3) for v in(x+a*c+b*s_,y,z-a*s_+b*c,(w-.008),hh,t)])
                    u+=w
            a=(-L/2+(j+.5)*L/n)*s; b=P*s; M['lots'].append(dict(x=round(x+a*c+b*s_,3),y=.9,z=round(z-a*s_+b*c,3),r=round(r+(0 if s>0 else math.pi),4),items=I))
    w,d=(L/2*abs(c)+P*abs(s_),L/2*abs(s_)+P*abs(c)); bloc(x-w-.02,0,z-d-.02,x+w+.02,h,z+d+.02)
def vitrine(x,z,L,r,I,base='comptoir',h=.84,p=.62,g=.30):
    """présentoir : meuble bas, velours, verre (cassable). I = [(objet, position le long du meuble, avancée)]"""
    k0=compte(0); cube(0,base,-L/2,.08,-p/2,L/2,h,p/2,'d'); cube(0,'noir',-L/2+.05,0,-p/2+.05,L/2-.05,.08,p/2-.05,'d'); cube(0,'laiton',-L/2-.012,h-.03,-p/2-.012,L/2+.012,h+.012,p/2+.012); cube(0,'velours',-L/2+.03,h+.012,-p/2+.03,L/2-.03,h+.03,p/2-.03,'d'); Repere(0,x,0,z,r).fin(k0); c,s=math.cos(r),math.sin(r); n=len(M['vitrines'])
    M['vitrines'].append(dict(x=x,y=h+.012,z=z,r=r,l=L,p=p,h=g)); w,d=(L/2*abs(c)+p/2*abs(s),L/2*abs(s)+p/2*abs(c)); bloc(x-w,0,z-d,x+w,h+.012,z+d); lueur(x,h+g+.02,z,3.2*L,(1,.86,.66),.05,False)
    for k,a,b in I: M['butin'].append(dict(k=k,x=round(x+a*c+b*s,3),y=h+.03,z=round(z-a*s+b*c,3),r=round(r,3),vit=n))
def cam(x,y,z,r): M['cams'].append(dict(x=x,y=y,z=z,r=r))
def surete(k,x,z,r,y=0,**kw): M['surs'].append(dict(k=k,x=x,y=y,z=z,r=r,**kw)); w,h,d={1:(.56,.6,.5),2:(.82,1.35,.62),3:(1.25,1.98,.78)}[k]; c,s=abs(math.cos(r)),abs(math.sin(r)); bloc(x-(w*c+d*s)/2,0,z-(w*s+d*c)/2,x+(w*c+d*s)/2,y+h,z+(w*s+d*c)/2,'coffre')
def tuyau(P,r=.05,m='zinc'): tube(0,m,P,r,8)
def rue(zr,larg,m='pierre',et=13,ens=None):
    """la rue devant la vitrine : trottoirs, chaussée, immeubles d'en face"""
    sol('granit',-26,.15,26,4.2); sol('asphalte',-26,4.2,26,11.5); sol('granit',-26,11.5,26,14.9)
    for x in range(-24,25,6): fini('bande',x-1.2,.004,7.8,x+1.2,.008,7.95,'dns')
    fini('pierre',-26,.0,4.1,26,.03,4.25,'d'); fini('pierre',-26,.0,11.4,26,.03,11.55,'d')
    for x0,x1,h in((-26,-13,16),(-12.6,1.5,22),(2,14,19),(14.5,26,25)): immeuble(x0,15,x1,25,h)
    limite(-26,14.9,26,15.4); limite(-14.6,0,-14.2,15); limite(14.2,0,14.6,15)
    for x in(-10,10):
        tour(0,'noir',(x,0,3.7),[(.0,0),(.13,0),(.13,.12),(.07,.22),(.045,.4),(.04,3.3),(.06,3.35),(.0,3.4)],14); tour(0,'globe',(x,3.40,3.7),[(0,0),(.09,.02),(.16,.18),(.17,.30),(.10,.42),(0,.45)],16); tour(0,'noir',(x,3.82,3.7),[(.18,0),(.14,.07),(.03,.14),(0,.2)],16); lueur(x,3.95,3.7,130,(1,.66,.34),.12); bloc(x-.12,0,3.58,x+.12,3,3.82)
_f=f'tools/art/lieu_{LIEU}.py'; exec(open(_f if os.path.exists(_f) else 'tools/art/lieu_commerce.py').read())
# ───── murs, sols, portes, dalles : mêmes règles que la banque
exec(_p("MM={'verre'","cube(0,'pierre',-14,4.3").replace("if m in('platre','boiserie')","if False and m in('platre','boiserie')"))
exec(_p('# encadrements des portes','# escaliers')); exec(_p('# lampes\n',"exec(open('tools/art/decor_riche.py')"))
M['lamps_calc']=M['lamps']
_e=_p('B=lambda p:','\nif SPP:')+_p('\nif SPP:')
_e=_e.replace('moyenne(TX[n][0]) if TX[n][0]','moyenne(TX[n][0])*np.array(TX[n][2] if len(TX[n])>2 else (1,1,1)) if TX[n][0]')
_e=_e.replace('for g in(0,1)','for g in(0,)').replace("sorted(set(geo[0])|set(geo[1]))","sorted(geo[0])").replace("b['t']!='coffre'","b['t'] not in('coffre','limite')").replace('TAILLE=[SZ*2,SZ]','TAILLE=[SZ,8]').replace('/tmp/scene.bin',f'/tmp/scene_{LIEU}.bin').replace("'/tmp/lumiere',str(SPP)",f"'/tmp/l_{LIEU}_',str(SPP)").replace("f'/tmp/lumiere{g}.bin'",f"f'/tmp/l_{LIEU}_{{g}}.bin'").replace("{O}dir{g}.webp",f"{{O}}{LIEU}_dir.webp").replace("{O}lum{g}.webp",f"{{O}}{LIEU}_lum.webp").replace("'banque.glb'",f"'{LIEU}.glb'").replace("f'/tmp/lum{g}.npy'",f"'/tmp/lum_{LIEU}.npy'").replace("n in('ombre','lampe','globe','ecrans')","n in('ombre','lampe','globe','ecrans','neon')")
exec(_e)
D={k:v for k,v in M.items() if k not in('doors','lamps_calc')}; D['lamps']=M['lamps']+JEU; D['nom']=LIEU
if 'teintes' in M: D['teintes']=M['teintes']
json.dump(D,open(f'godot/data/{LIEU}.json','w'),separators=(',',':')); print(LIEU,len(M['boxes']),'boîtes',len(M['butin']),'objets',len(M['lots']),'lots',len(M['props']),'meubles')
