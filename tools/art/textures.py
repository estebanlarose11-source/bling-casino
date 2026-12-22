# Matières : dessinées ici (marbre, bois, moquette…) ou Poly Haven CC0 (reprises du projet ZMBLAND)
import numpy as np, sys, os
from PIL import Image, ImageFilter
Z=sys.argv[1]; O='assets/tex/'; N=768; rng=np.random.default_rng(7)
def noise(n,f,o=5,seed=0,p=.5):
    r=np.random.default_rng(seed); out=np.zeros((n,n)); a=1; s=0
    for k in range(o):
        m=f*2**k
        if m>n: break
        g=r.random((m,m)); im=np.asarray(Image.fromarray(np.uint8(np.tile(g,(3,3))*255)).resize((3*n,3*n),Image.BICUBIC)).astype(float)/255
        out+=a*im[n:2*n,n:2*n]; s+=a; a*=p
    return out/s
Y,X=np.mgrid[0:N,0:N]/N
def save(n,a,q=80,mode=None): Image.fromarray(np.uint8(np.clip(a,0,1)*255)).save(O+n+'.webp',quality=q); 
def normal(h,s=2.):
    dx=(np.roll(h,-1,1)-np.roll(h,1,1))*s*N/256; dy=(np.roll(h,-1,0)-np.roll(h,1,0))*s*N/256
    n=np.dstack([-dx,dy,np.ones_like(h)]); return n/np.linalg.norm(n,axis=2,keepdims=True)*.5+.5
def mix(a,b,t): t=t[...,None]; return np.array(a)*(1-t)+np.array(b)*t
def marble(base,vein,seed,sc=3):
    w=noise(N,sc,6,seed); w2=noise(N,sc*2,5,seed+1); v=np.abs(np.sin((w*5+w2*2.2)*np.pi)); v=np.clip(1-v*5,0,1)**1.6; c=mix(base,np.array(base)*.86,noise(N,4,5,seed+2)); return c*(1-v[...,None]*.55)+np.array(vein)*v[...,None]*.55
# marbre du hall : dalles crème et cabochons bleu nuit
m=marble([.83,.77,.67],[.42,.32,.22],3); d=marble([.10,.13,.22],[.75,.62,.38],9,4)
g=np.minimum(np.minimum(X,1-X),np.minimum(Y,1-Y)); u=np.abs(X-.5)+np.abs(Y-.5)
m[u>.86]=d[u>.86]; j=(np.abs(u-.86)<.004)|(g<.002); m[j]*=.45; save('marbre',m,84)
save('marbre_mur',marble([.80,.75,.67],[.55,.45,.35],21),80); save('marbre_noir',marble([.07,.08,.12],[.65,.55,.38],33,4),82)
gr=noise(N,64,4,5); g2=noise(N,8,5,6); a=mix([.17,.18,.20],[.33,.33,.34],np.clip((gr-.35)*2.4,0,1))*(.85+.3*g2[...,None]); j=(np.minimum(X%.5,.5-X%.5)<.0025)|(np.minimum(Y%.5,.5-Y%.5)<.0025); a[j]*=.4; save('granit',a,82)
def wood(c1,c2,seed,panel=True):
    gx=noise(N,6,5,seed); r=np.sin((X*26+noise(N,3,3,seed+1)*5+gx*1.2)*np.pi)*.5+.5; f=np.asarray(Image.fromarray(np.uint8(np.random.default_rng(seed).random((8,N))*255)).resize((N,N),Image.BICUBIC))/255.
    c=mix(c1,c2,np.clip(r*.6+f*.45,0,1)); h=np.ones((N,N))
    if panel:
        e=np.minimum(np.minimum(X,1-X),np.minimum(Y,1-Y)); h=np.where(e<.09,1,np.clip(np.abs(e-.105)/.015,.0,1)); h=np.where(e>.12,.8,h); c*=(.35+.65*np.clip(h,0,1))[...,None]
    return c,h
c,h=wood([.19,.085,.04],[.36,.18,.085],11); save('boiserie',c,82); save('boiserie_n',normal(h,1.6))
c,h=wood([.22,.11,.055],[.40,.22,.11],15,False); save('bois',c,82)
w=(np.sin(X*N*.8)*np.sin(Y*N*.8)); c=mix([.10,.12,.18],[.16,.18,.25],noise(N,96,3,4))*(1+.12*w[...,None]); save('moquette',c,70)
q=np.abs(((X*4)%1)-.5)+np.abs(((Y*4)%1)-.5); c=mix([.20,.045,.06],[.27,.07,.08],noise(N,96,3,8)); c[np.abs(q-.42)<.035]=[.50,.36,.16]; c[q<.07]=[.50,.36,.16]; c*=(1+.1*w[...,None]); save('tapis',c,72)
p=noise(N,5,7,12); save('platre',mix([.70,.665,.60],[.77,.735,.67],p),76); save('plafond',mix([.80,.79,.76],[.86,.85,.82],p),70)
e=np.minimum(X%.5,.5-X%.5); f=np.minimum(Y,1-Y); st=np.clip(np.minimum(e,f)/.008,0,1); c=mix([.56,.51,.43],[.70,.65,.56],noise(N,6,7,17))*(.45+.55*st[...,None]); save('pierre',c,80); save('pierre_n',normal(st*.6+p*.25,1.4))
# parois blindées de la salle des coffres
e=np.minimum(np.minimum(X,1-X),np.minimum(Y,1-Y)); br=np.random.default_rng(3).random((N,1)); c=mix([.40,.43,.47],[.52,.55,.59],np.repeat(br,N,1)*.35+noise(N,5,6,31)*.65); h=np.clip(e/.012,0,1)
for cx in (.06,.5,.94):
    for cy in (.06,.5,.94):
        if cx==.5 and cy==.5: continue
        r=np.hypot(X-cx,Y-cy); h=np.where(r<.016,1.5-r*20,h); c[r<.016]*=1.2; c[(r>=.016)&(r<.022)]*=.5
c*=(.35+.65*np.clip(h,0,1))[...,None]; save('blinde',c,82); save('blinde_n',normal(h*.5,2.2))
c=mix([.23,.24,.26],[.34,.35,.37],noise(N,7,7,41)); t=((X*8+Y*8)%1<.5); b=(Y>.94); c[b&t]=[.78,.58,.08]; c[b&~t]=[.07,.07,.07]; save('coffre_sol',mix([.25,.26,.28],[.36,.37,.39],noise(N,7,7,41)),78)
# cuir et tissu, asphalte, briques
save('cuir',mix([.10,.045,.03],[.17,.08,.05],noise(N,40,4,51)),76); save('asphalte',mix([.075,.078,.085],[.15,.15,.155],noise(N,90,4,61)*.7+noise(N,5,4,62)*.3),80)
row=np.floor(Y*12); bx=((X*5+(row%2)*.5)%1); by=(Y*12)%1; mo=(bx<.035)|(by<.09); idx=(np.floor(X*5+(row%2)*.5)%5+row*7).astype(int); tone=np.random.default_rng(5).random(400)[idx]; c=mix([.25,.12,.085],[.42,.21,.14],tone*.7+noise(N,30,4,71)*.3); c[mo]=[.30,.28,.26]; save('brique',c,82); save('brique_n',normal(np.where(mo,.2,.9)+noise(N,40,3,72)*.3,1.2))
# façades d'immeubles au loin
c=np.zeros((N,N,3))+np.array([.20,.20,.24]); wx=(X*6)%1; wy=(Y*6)%1; win=(np.abs(wx-.5)<.27)&(np.abs(wy-.5)<.36); lit=np.random.default_rng(8).random((6,6))[np.floor(Y*6).astype(int),np.floor(X*6).astype(int)]; c[win]=[.08,.10,.15]; c[win&(lit>.8)]=[.95,.72,.38]; c[(np.abs(wx-.5)<.02)&win]*=.4; save('immeuble',c,82)
for s,d in [('concrete_wall_006','beton'),('hangar_concrete_floor','beton_sol'),('metal_plate','metal'),('painted_metal_shutter','rideau')]:
    for k,kk in (('diff',''),('nor','_n')):
        f=f'{Z}/assets/tex/{s}_{k}.webp'
        if os.path.exists(f): Image.open(f).convert('RGB').resize((N,N),Image.LANCZOS).save(O+d+kk+'.webp',quality=80)
print(sum(os.path.getsize(O+f) for f in os.listdir(O))>>10,'Ko',sorted(os.listdir(O)))
im=Image.new('RGB',(256*7,256*4))
for i,f in enumerate(x for x in sorted(os.listdir(O))): im.paste(Image.open(O+f).convert('RGB').resize((256,256)),(i%7*256,i//7*256))
im.save('/tmp/tex.jpg')
