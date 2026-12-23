# Les matières de la banque, calculées (toutes se répètent sans raccord) : python3 matieres.py  -> assets/tex/*.webp (+ _n relief, + _r rugosité)
import numpy as np, math, sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy.ndimage import map_coordinates, gaussian_filter
from concurrent.futures import ProcessPoolExecutor
N=1024; O='assets/tex/'
def rng(s): return np.random.default_rng(s)
def fbm(seed,beta=2.0,lo=1,hi=400,sx=1.,sy=1.):
    """bruit périodique : spectre en 1/f^beta entre lo et hi cycles ; sx, sy étirent"""
    r=rng(seed); f=np.fft.fft2(r.standard_normal((N,N))); u=np.fft.fftfreq(N)*N; X,Y=np.meshgrid(u,u); k=np.hypot(X*sx,Y*sy); k0=np.hypot(X,Y); a=np.where((k>=lo)&(k<=hi)&(k0>0),1/np.maximum(k,1e-6)**(beta/2+.5),0)
    z=np.real(np.fft.ifft2(f*a)); return (z-z.mean())/z.std()
def warp(z,dx,dy):
    Y,X=np.mgrid[0:N,0:N].astype(float); return map_coordinates(z,[Y+dy,X+dx],order=1,mode='grid-wrap')
def mix(a,b,t): t=np.clip(t,0,1)[...,None]; return a*(1-t)+np.array(b)*t
def base(c): return np.ones((N,N,3))*np.array(c)
def sm(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def sauver(n,c,q=90): Image.fromarray(np.uint8(np.clip(c,0,1)**(1/2.2)*255+.5)).save(f'{O}{n}.webp',quality=q)
def relief(n,h,k): 
    dx=(np.roll(h,-1,1)-np.roll(h,1,1))*k; dy=(np.roll(h,-1,0)-np.roll(h,1,0))*k; v=np.dstack([-dx,dy,np.ones_like(h)]); v/=np.linalg.norm(v,axis=2)[...,None]; Image.fromarray(np.uint8((v*.5+.5)*255+.5)).save(f'{O}{n}_n.webp',quality=92)
def rug(n,r): Image.fromarray(np.uint8(np.clip(r,0,1)*255)).convert('RGB').save(f'{O}{n}_r.webp',quality=85)
def veines(s,larg,lo=2,hi=60,w=70,b=2.6):
    z=warp(fbm(s,b,lo,hi),fbm(s+1,2.6,2,40)*w,fbm(s+2,2.6,2,40)*w); g=np.hypot(np.roll(z,1,0)-z,np.roll(z,1,1)-z)+1e-4; return np.exp(-(np.abs(z)/(g*larg))**1.1)
def marbre_clair(s,c0,c1,cv,joints=0):
    nu=fbm(s,2.4,1,30); c=mix(base(c0),c1,sm(-.6,1.8,nu)); fort=sm(-.2,1.4,fbm(s+9,2.5,1,8))
    v1=veines(s+10,5.5); hal=gaussian_filter(veines(s+10,9),7,mode='wrap'); v2=veines(s+20,2.2,4,90,40); v3=veines(s+30,1.3,8,160,26)
    c=mix(c,cv,hal*1.3*fort); c=mix(c,np.array(cv)*.55,v1*.75*fort); c=mix(c,np.array(cv)*.8,v2*.4*sm(-.8,1,fbm(s+8,2.4,1,10))); c=mix(c,np.array(cv)*.9,v3*.22); return c*(1+.012*fbm(s+3,1,60,500))[...,None]
def marbre():
    c=marbre_clair(3,(.70,.655,.585),(.60,.555,.49),(.30,.25,.19)); d=N//2; Y,X=np.mgrid[0:N,0:N]
    # 2 x 2 dalles de 1 m, chacune son morceau de veines, cabochons noirs aux angles
    t=np.empty_like(c); k=0
    for j in(0,1):
        for i in(0,1): s=np.roll(np.rot90(c,k),(k*190,k*310),(0,1)); t[j*d:(j+1)*d,i*d:(i+1)*d]=s[:d,:d]*(1-.045*(k%3)); k+=1
    noir=marbre_noir(0); ax=np.minimum(X%d,d-X%d); ay=np.minimum(Y%d,d-Y%d); cab=(ax+ay)<58; t=np.where(cab[...,None],noir,t); j=np.minimum(ax,ay); j=np.where(cab,99,j); bj=np.abs(ax+ay-58)/1.41
    lig=np.minimum(j,bj); t*=(.42+.58*sm(.4,2.0,lig))[...,None]; sauver('marbre',t); rug('marbre',.10+.05*sm(-1,2,fbm(77,2.2,2,60))+.5*(1-sm(.5,2,lig))+.03*np.maximum(0,fbm(78,1.4,20,300)))
def marbre_noir(ecrit=1):
    c=mix(base((.008,.009,.014)),(.022,.023,.03),sm(-.5,2,fbm(40,2.2,1,60))); v=veines(41,3.2,2,70,80); w=veines(47,1.4,5,140,34); f=sm(-.1,1.3,fbm(44,2.4,1,9)); c=mix(c,(.62,.50,.30),v*f*.85); c=mix(c,(.45,.40,.33),w*.22)
    if ecrit: sauver('marbre_noir',c)
    return c
def marbre_mur():
    c=marbre_clair(103,(.66,.60,.52),(.56,.50,.42),(.33,.25,.17)); sauver('marbre_mur',c)
def granit():
    a=fbm(60,.6,40,300); b=fbm(61,.8,30,200); c=base((.085,.09,.10)); c=mix(c,(.21,.215,.23),sm(.35,1.1,a)); c=mix(c,(.025,.027,.032),sm(.4,1.2,b)); c=mix(c,(.36,.35,.34),sm(1.9,2.6,fbm(62,.3,60,400))); Y,X=np.mgrid[0:N,0:N]; d=N//2; j=np.minimum(np.minimum(X%d,d-X%d),np.minimum(Y%d,d-Y%d))
    k=1+.1*np.where((X//d+Y//d)%2,1,-1); c=c*k[...,None]*(.35+.65*sm(.5,2.2,j))[...,None]; sauver('granit',c); rug('granit',.22+.05*a*.3+.5*(1-sm(.5,2.4,j)))
def bois_(s,c0,c1,c2,ry=1.):
    # fil du bois vertical : bandes serrées déformées, pores fins
    Y,X=np.mgrid[0:N,0:N].astype(float); d=fbm(s,3,1,10,1,3.2)*26+fbm(s+1,2.4,2,40,1,6)*5; g=fbm(s+2,1.5,3,260,1,26); g=warp(g,d,0*d); fl=warp(fbm(s+3,2.3,1,24,1,7),d,0*d); po=warp(fbm(s+4,.5,60,480,1,18),d*.6,0*d)
    c=mix(base(c0),c1,sm(-1.6,1.7,g*.75+fl*.8)); c=mix(c,c2,sm(.5,2.3,fl-g*.35)*.75); c*=(1-.35*sm(1.0,2.4,po))[...,None]; ch=1+.10*fbm(s+6,2.6,1,8,3,1); return c*ch[...,None],g*.4+po*.6
AC=((.155,.052,.021),(.085,.026,.011),(.03,.009,.005))
def bois(): c,h=bois_(200,*AC); sauver('bois',c); relief('bois',h,.05); rug('bois',.24+.06*np.clip(h,-1,2))
def boiserie():
    c,h=bois_(230,*AC); c2,h2=bois_(260,(.19,.066,.026),(.105,.033,.013),(.04,.012,.006)); Y,X=np.mgrid[0:N,0:N].astype(float); e=np.minimum(np.minimum(X,N-X),np.minimum(Y,N-Y)); m=e>150; c=np.where(m[...,None],c2,c)
    # profil : cadre, moulure ronde, creux, plate-bande biseautée
    z=np.where(e<112,1.,np.where(e<150,.55+.55*np.sin(np.clip((e-112)/38,0,1)*math.pi)**.8*.9,0.)); z=np.where(e>=150,sm(150,235,e)*.75,z); jo=sm(0,3,e); c=c*(.35+.65*jo)[...,None]
    occ=1-.55*np.exp(-((e-154)/9)**2)-.35*np.exp(-((e-112)/4)**2); c=c*occ[...,None]; zz=gaussian_filter(z,1.6,mode='wrap'); sauver('boiserie',c); relief('boiserie',zz*22+h*.05,.5); rug('boiserie',.26+.05*np.clip(h,-1,2)+.25*(1-occ))
def cuir():
    p=rng(9).random((1500,2))*N; from scipy.spatial import cKDTree; P=np.concatenate([p+[i*N,j*N] for i in(-1,0,1) for j in(-1,0,1)]); Y,X=np.mgrid[0:N,0:N]; d,_=cKDTree(P).query(np.dstack([X,Y]).reshape(-1,2),k=2); e=(d[:,1]-d[:,0]).reshape(N,N); h=sm(0,7,e); n=fbm(12,2.2,2,60); c=mix(base((.075,.022,.012)),(.12,.04,.02),sm(-1,1.6,n)); c*=(.6+.4*h)[...,None]; sauver('cuir',c); relief('cuir',h*1.6+n*.05,.9); rug('cuir',.38+.18*(1-h)+.04*n)
def platre():
    n=fbm(300,2.2,1,40); f=fbm(301,1.0,30,400); c=mix(base((.56,.50,.415)),(.52,.46,.375),sm(-1.5,1.5,n)); sauver('platre',c*(1+.012*f)[...,None]); relief('platre',f*.5+n,.10)
def plafond():
    n=fbm(310,2.2,1,20); c=base((.66,.64,.60))*(1+.012*n+.01*fbm(311,1,40,400))[...,None]; sauver('plafond',c)
def coffre_sol():
    # dalles d'acier brossé de 1 m, vissées, un peu rayées
    Y,X=np.mgrid[0:N,0:N].astype(float); d=N//2; br=fbm(320,.9,3,480,.04,1); br2=fbm(321,.9,3,480,1,.04); q=((X//d+Y//d)%2)>0; b=np.where(q,br,br2); ax=np.minimum(X%d,d-X%d); ay=np.minimum(Y%d,d-Y%d); j=np.minimum(ax,ay); n=fbm(322,2.3,2,40); c=mix(base((.235,.25,.275)),(.17,.18,.20),sm(-1,1.8,n))*(1+.10*b)[...,None]*np.where(q,1.05,.95)[...,None]
    vis=np.hypot(ax-34,ay-34); c*=(.22+.78*sm(1,3.4,j))[...,None]; c=np.where((vis<11)[...,None],c*1.35,c); c*=(1-.6*np.exp(-((vis-12)/2.2)**2))[...,None]
    ray=np.zeros((N,N)); im=Image.new('L',(N,N)); dr=ImageDraw.Draw(im); r=rng(5)
    for _ in range(46): x,y=r.random(2)*N; a=r.random()*6.28; l=r.random()*170+20; dr.line([(x,y),(x+math.cos(a)*l,y+math.sin(a)*l)],fill=int(60+r.random()*120))
    ray=np.asarray(im)/255.; c+=ray[...,None]*.10; sauver('coffre_sol',c); rug('coffre_sol',.30+.05*b+.10*n*.5+.3*(1-sm(1,3.4,j))+ray*.15); relief('coffre_sol',sm(0,4,j)*2+(vis<11)*.8+b*.08,.7)
def asphalte():
    a=fbm(330,.7,40,420); n=fbm(331,2.2,1,20); fi=veines(333,2.0,2,40,60)*sm(.6,1.5,fbm(335,2.4,1,8)); c=mix(base((.034,.035,.038)),(.075,.075,.078),sm(.4,2.2,a)); c*=(1+.12*n)[...,None]*(1-.6*fi)[...,None]; sauver('asphalte',c); relief('asphalte',a*.5-fi*3,.5); eau=sm(.2,1.2,fbm(334,2.8,1,7)); rug('asphalte',.62-.52*eau+.05*a*(1-eau))
def moquette():
    a=fbm(340,.6,60,480); Y,X=np.mgrid[0:N,0:N]; t=N//8; m=(np.abs((X%t)-t/2)+np.abs((Y%t)-t/2)); c=base((.022,.034,.075))*(1+.22*a)[...,None]; c=mix(c,(.10,.078,.04),(np.abs(m-t*.34)<1.6)*.55+(m<5)*.6); sauver('moquette',c); relief('moquette',a,.35)
def tapis():
    a=fbm(350,.6,60,480); Y,X=np.mgrid[0:N,0:N]; u=2*np.pi*X/N*4; v=2*np.pi*Y/N*4; f=np.sin(u)*np.sin(v); g=np.sin(u*2+np.sin(v))*np.sin(v*2+np.sin(u)); c=base((.115,.008,.012)); c=mix(c,(.05,.004,.01),sm(.45,.5,g)*.8); c=mix(c,(.42,.27,.09),(np.abs(f)<.05)*.75+(np.abs(np.abs(f)-.78)<.03)*.8); sauver('tapis',c*(1+.18*a)[...,None]); relief('tapis',a,.4)
def laiton():
    b=fbm(360,1,3,480,.05,1); n=fbm(361,2.3,1,40); sauver('laiton',base((.60,.36,.115))*(1+.05*b+.06*n)[...,None]); rug('laiton',.20+.05*b+.06*np.maximum(n,0)+.12*sm(1.2,2.5,fbm(362,1.6,4,120)))
def pierre():
    n=fbm(370,2.0,2,80); f=fbm(371,1.0,30,420); Y,X=np.mgrid[0:N,0:N]; H=N//2; W=N; r=Y//H; x=(X+r*(W//2))%W; j=np.minimum(np.minimum(x,W-x),np.minimum(Y%H,H-Y%H)); tr=sm(1.2,2.6,fbm(372,1.2,20,200,1,3)); c=mix(base((.45,.385,.29)),(.36,.30,.22),sm(-1.4,1.7,n)); c*=(1+.05*f)[...,None]*(1-.35*tr)[...,None]*(1+.06*(r%2*2-1))[...,None]*(.4+.6*sm(2,9,j))[...,None]; sauver('pierre',c); relief('pierre',sm(0,14,j)*5+f*.25-tr*1.2,.7)
def immeuble():
    # façade de ville : 6 travées x 6 étages, fenêtres à volets, corniches, quelques lumières
    n=fbm(380,2.2,1,40); c=mix(base((.30,.265,.22)),(.24,.21,.175),sm(-1,1.5,n)); im=Image.fromarray(np.uint8(np.clip(c,0,1)**(1/2.2)*255)); d=ImageDraw.Draw(im); w=N/6; r=rng(4); lit=np.zeros((N,N))
    for j in range(6):
        y=j*w; d.rectangle([0,y+w*.94,N,y+w*.985],fill=(168,156,138)); d.rectangle([0,y+w*.985,N,y+w],fill=(70,62,54))
        for i in range(6):
            x=i*w; a,b,e,f=x+w*.30,y+w*.20,x+w*.70,y+w*.80; d.rectangle([a-9,b-14,e+9,f+8],fill=(176,164,146)); d.rectangle([a-14,f+4,e+14,f+13],fill=(150,138,120)); on=r.random()<.22; col=[(255,196,112),(255,222,160),(236,170,96)][int(r.random()*3)] if on else tuple(int(v) for v in np.array((38,46,62))*(.7+.6*r.random())); d.rectangle([a,b,e,f],fill=col)
            if on: d.rectangle([a,b,a+(e-a)*.22,f],fill=tuple(int(v*.7) for v in col)); d.rectangle([e-(e-a)*.22,b,e,f],fill=tuple(int(v*.7) for v in col))
            m=(a+e)/2; d.rectangle([m-2,b,m+2,f],fill=(92,84,74)); d.rectangle([a,b+(f-b)*.3,e,b+(f-b)*.3+3],fill=(92,84,74))
            if j%2: 
                for q in range(int(a-8),int(e+9),5): d.line([(q,f-20),(q,f+3)],fill=(24,24,28),width=1)
                d.line([(a-8,f-20),(e+8,f-20)],fill=(24,24,28),width=2)
    im.save(O+'immeuble.webp',quality=88)
def livres():
    im=Image.new('RGB',(N,N),(10,6,4)); d=ImageDraw.Draw(im); r=rng(8); pal=[(92,26,22),(28,42,70),(30,58,44),(96,72,36),(52,30,22),(118,96,66),(38,34,40),(70,18,30)]
    for j in range(4):
        x=0; y1=(j+1)*256-6
        while x<N:
            w=int(r.integers(12,34)); h=int(r.integers(165,236)); k=pal[int(r.integers(8))]; q=.8+.45*r.random(); 
            if r.random()<.05: x+=int(r.integers(10,30)); continue
            for u in range(w): s=(.55+.45*math.sin(math.pi*(u+.5)/w))*q; d.line([(x+u,y1-h),(x+u,y1)],fill=tuple(int(v*s) for v in k))
            for y in(y1-h+14,y1-h+20,y1-30): d.line([(x+2,y),(x+w-3,y)],fill=(168,130,62),width=1)
            if w>18: d.rectangle([x+5,y1-h+42,x+w-6,y1-h+76],fill=(150,116,60) if r.random()<.5 else (24,14,12))
            x+=w
        d.rectangle([0,y1,N,y1+6],fill=(26,12,7))
    im.save(O+'livres.webp',quality=88)
def tableaux():
    # 8 toiles : marines, couchants, ville, abstraits (4 x 2)
    S=Image.new('RGB',(1024,1024)); w=256;h=512
    for i in range(8):
        r=rng(500+i); Y,X=np.mgrid[0:h,0:w]/np.array([h,w]).reshape(2,1,1); z=lambda s,b=2,sx=1,sy=1: fbm(600+i*10+s,b,2,120,sx,sy)[:h,:w]
        if i in(0,3,6):
            t=[((.10,.14,.32),(.95,.48,.20)),((.04,.05,.12),(.35,.30,.42)),((.30,.40,.52),(.95,.82,.62))][i//3]; ho=.52+.06*(i//3); c=mix(np.ones((h,w,3))*np.array(t[0]),t[1],sm(0,ho,Y)+z(1,2.4,1,4)*.14); mer=sm(ho,ho+.01,Y); c=c*(1-mer)[...,None]+(np.array(t[0])*.5*(1+.5*z(2,1.2,.3,5))[...,None]+np.array(t[1])*(np.exp(-((X-.6)/.10)**2)*sm(0,1.2,z(3,.8,.3,7)+.6)*.9)[...,None])*mer[...,None]; so=np.hypot((X-.6)*.5,Y-ho+.09)<.028; c=np.where((so&(Y<ho))[...,None],np.array((1,.8,.45)),c)
        elif i in(1,5):
            c=np.ones((h,w,3))*np.array((.62,.55,.42)); im=Image.fromarray(np.uint8(c*255)); d=ImageDraw.Draw(im); pal=[(18,28,62),(170,40,28),(208,152,52),(24,24,26),(226,214,190),(64,92,96)]
            for _ in range(26): 
                x,y=r.random()*w,r.random()*h; a=r.random()*3.1; l,m=30+r.random()*120,14+r.random()*70; q=[(x+math.cos(a)*u*l-math.sin(a)*v*m,y+math.sin(a)*u*l+math.cos(a)*v*m) for u,v in((-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5))]; d.polygon(q,fill=pal[int(r.integers(6))])
                if r.random()<.35: d.ellipse([x-m/2,y-m/2,x+m/2,y+m/2],fill=pal[int(r.integers(6))])
            c=(np.asarray(im)/255.)**2.2
        elif i in(2,7):
            c=mix(np.ones((h,w,3))*np.array((.03,.035,.05)),(.30,.19,.08),np.exp(-((X-.5)/.45)**2-((Y-.42)/.4)**2)); tete=np.hypot((X-.5)/.17,(Y-.34)/.125)<1; cou=(np.abs(X-.5)<.07)&(Y>.42)&(Y<.55); ep=(np.hypot((X-.5)/.42,(Y-.98)/.46)<1); c=np.where(ep[...,None],np.array((.05,.02,.02) if i==2 else (.02,.03,.07)),c); c=np.where(cou[...,None],np.array((.36,.2,.12)),c); s=np.clip(.55+(.5-X)*2.2,0.12,1.2); c=np.where(tete[...,None],np.array((.62,.38,.25))*s[...,None],c); ch=(np.hypot((X-.5)/.20,(Y-.28)/.125)<1)&(Y<.285+.05*np.cos((X-.5)*18)); c=np.where(ch[...,None],np.array((.05,.03,.02) if i==2 else (.35,.33,.31)),c); jab=(np.abs(X-.5)<(Y-.5)*.28)&(Y>.52)&(Y<.8); c=np.where(jab[...,None],np.array((.62,.58,.5)),c)
        else:
            c=np.ones((h,w,3))*np.array((.10,.13,.20)); c=mix(c,(.75,.42,.18),sm(.2,.75,Y)*(1-sm(.75,.8,Y))); 
            for q in range(14): x0=r.random()*.95; ww=.05+r.random()*.1; hh=.25+r.random()*.42; b=(X>x0)&(X<x0+ww)&(Y>1-hh); c=np.where(b[...,None],np.array((.03,.03,.05))*(1+r.random()*2),c); c=np.where((b&((X*60).astype(int)%2>0)&((Y*70).astype(int)%3>0)&(r.random((h,w))>.6))[...,None],np.array((.8,.55,.2)),c)
        br=z(8,.9,1,1.6)*.05+z(9,.7,2,1)*.04; im=Image.fromarray(np.uint8(np.clip(c*(1+br*1.6)[...,None],0,1)**(1/2.2)*255)).filter(ImageFilter.ModeFilter(5)); S.paste(im,(i%4*w,i//4*h))
    S.save(O+'tableaux.webp',quality=88)
def police(t,g=0): 
    for p in ['/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf']:
        return ImageFont.truetype(p,t)
def cadran():
    im=Image.new('RGB',(1024,1024),(236,226,204)); d=ImageDraw.Draw(im); c=512
    for r,k in((505,(120,84,34)),(486,(236,226,204)),(470,(20,22,34)),(464,(236,226,204)),(404,(20,22,34)),(400,(236,226,204))): d.ellipse([c-r,c-r,c+r,c+r],fill=k)
    for i in range(60): a=i*math.pi/30; r0=410 if i%5 else 404; r1=458; d.line([(c+r0*math.sin(a),c-r0*math.cos(a)),(c+r1*math.sin(a),c-r1*math.cos(a))],fill=(20,22,34),width=6 if i%5 else 18)
    for i,t in enumerate(['XII','I','II','III','IIII','V','VI','VII','VIII','IX','X','XI']): a=i*math.pi/6; d.text((c+308*math.sin(a),c-308*math.cos(a)),t,font=police(80),fill=(20,22,34),anchor='mm')
    d.text((c,c+150),'VALMÈRE',font=police(40),fill=(120,84,34),anchor='mm'); im.save(O+'cadran.webp',quality=88)
def rosace():
    # grande marqueterie de marbre autour de la fontaine (1 = 7 m) ; fond transparent dehors
    S=2048; im=Image.new('RGB',(S,S)); d=ImageDraw.Draw(im); c=S/2; f=np.asarray(Image.open(O+'marbre_mur.webp').convert('RGB').resize((S,S))); n=np.asarray(Image.open(O+'marbre_noir.webp').convert('RGB').resize((S,S))); m=Image.new('L',(S,S)); q=ImageDraw.Draw(m)  # 0 clair, 1 noir, 2 rouge, 3 laiton
    ce=lambda r,k:q.ellipse([c-r,c-r,c+r,c+r],fill=k)
    for r,k in((1020,3),(1008,1),(900,3),(890,0),(800,3),(792,2),(760,3),(752,0)): ce(r,k)
    for i in range(48): a=i*math.pi/24; q.polygon([(c+r*math.cos(a+b),c+r*math.sin(a+b)) for r,b in((892,0),(800,.045),(800,-.045))],fill=1)
    for L,W,k1,k2 in((740,150,2,0),(745,190,1,3)):
        for i in range(8):
            if (i%2==0)!=(k1==1): continue
            a=i*math.pi/4; p=lambda r,b:(c+r*math.cos(b),c+r*math.sin(b)); q.polygon([p(L,a),p(W*1.55,a+math.pi/8),(c,c)],fill=k1); q.polygon([p(L,a),p(W*1.55,a-math.pi/8),(c,c)],fill=k2 if k2 else 3)
    ce(205,3); ce(195,1); M_=np.asarray(m); R=np.clip(f*np.array((.62,.22,.18)),0,255); la=np.ones_like(f)*np.array((176,132,62)); o=np.where((M_==0)[...,None],f*.93,np.where((M_==1)[...,None],n,np.where((M_==2)[...,None],R,la))); Image.fromarray(np.uint8(o)).save(O+'rosace.webp',quality=88)
def etendard():
    im=Image.new('RGB',(512,1536),(16,24,62)); a=np.asarray(im).astype(float)*(1+.05*np.sin(np.arange(512)/512*math.pi*9))[None,:,None]; im=Image.fromarray(np.uint8(np.clip(a,0,255))); d=ImageDraw.Draw(im); o=(196,150,70)
    for k in(18,34): d.rectangle([k,k,511-k,1535-k],outline=o,width=6 if k==18 else 2)
    cx,cy=256,620; d.polygon([(cx-150,cy-190),(cx+150,cy-190),(cx+150,cy+40),(cx,cy+220),(cx-150,cy+40)],outline=o,width=9); d.text((cx,cy-30),'V',font=police(270),fill=o,anchor='mm'); d.text((cx,cy-262),'❦',font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',80),fill=o,anchor='mm'); d.text((cx,cy+300),'1847',font=police(64),fill=o,anchor='mm')
    for y in(1050,1090,1130): d.line([(cx-120+abs(y-1090),y),(cx+120-abs(y-1090),y)],fill=o,width=3)
    im.save(O+'etendard.webp',quality=88)
def feuille():
    v=fbm(400,1.4,3,200,1,8); Y,X=np.mgrid[0:N,0:N]/N; c=mix(base((.030,.085,.022)),(.075,.17,.04),sm(-1.2,1.8,v)); c=mix(c,(.16,.25,.08),np.exp(-((X-.5)/.018)**2)*.8); sauver('feuille',c)
def danger():
    Y,X=np.mgrid[0:N,0:N]; s=((X+Y)//(N//8))%2; u=sm(.8,1.8,fbm(410,1.3,6,200)); c=np.where((s>0)[...,None],np.array((.72,.42,.02)),np.array((.02,.02,.022))); sauver('danger',mix(c,(.18,.17,.16),u*.8))
def ecrans():
    im=Image.new('RGB',(1024,1024),(4,10,16)); d=ImageDraw.Draw(im); r=rng(3); fo=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf',15)
    n=['HALL','GUICHETS','SALLE DES COFFRES','QUAI','TUNNEL','PARVIS','ÉTAGE','ARCHIVES','ESCALIER']
    for i in range(9):
        x,y=i%3*341+6,i//3*341+6; g=np.zeros((329,329)); yy,xx=np.mgrid[0:329,0:329]/329; g=.16+.24*yy+.05*r.standard_normal((329,329)); vp=.3+.4*r.random(); g*=1-.5*np.exp(-((xx-vp)/.12)**2-((yy-.42)/.12)**2)
        for k in range(5): px=r.random(); g=np.where((np.abs(xx-px)<.02+.02*r.random())&(yy>.2)&(yy<.55+.3*r.random()),g*.45,g)
        im.paste(Image.fromarray(np.uint8(np.clip(np.dstack([g*.55,g*.95,g*.9]),0,1)*255)),(x,y)); d.text((x+8,y+6),f'CAM {i+1:02d}  {n[i]}',font=fo,fill=(190,255,230)); d.text((x+8,y+304),'18:4%d:0%d'%(i%6,i),font=fo,fill=(190,255,230)); d.ellipse([x+306,y+9,x+317,y+20],fill=(255,50,40))
    im.save(O+'ecrans.webp',quality=86)
def un(f): globals()[f](); return f
if __name__=='__main__':
    T=sys.argv[1:] or ['marbre_noir','marbre','marbre_mur','granit','bois','boiserie','cuir','platre','plafond','coffre_sol','asphalte','moquette','tapis','laiton','pierre','immeuble','livres','tableaux','cadran','etendard','feuille','danger','ecrans']
    with ProcessPoolExecutor(4) as e:
        for f in e.map(un,T): print(f,end=' ',flush=True)
    if not sys.argv[1:]: rosace()
