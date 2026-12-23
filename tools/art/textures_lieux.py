# Images des lieux de la campagne : emballages, affiches, enseignes, tableaux de la planque, sols -> assets/tex et godot/assets/tex
import numpy as np, math, os, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
src=open('tools/art/textures.py').read(); exec(src.split("# marbre du hall")[0].replace("Z=sys.argv[1]","Z=''"))
import io
from fontTools.ttLib import TTFont
def police(n,z,c={}):
    f='/tmp/pol_%s.ttf'%n
    if not os.path.exists(f): t=TTFont('godot/assets/polices/%s.woff2'%n); t.flavor=None; t.save(f)
    return ImageFont.truetype(f,z)
BO='bodoni-moda-latin-500-normal'; BI='bodoni-moda-latin-500-italic'; BA='barlow-semi-condensed-latin-600-normal'
def ecrit(d,x,y,t,f,c,a='mm'): d.text((x,y),t,font=f,fill=c,anchor=a)
def sauve(n,im,q=84):
    for o in('assets/tex/','godot/assets/tex/'): im.convert('RGB').save(o+n+'.webp',quality=q)
def tab(a): return Image.fromarray(np.uint8(np.clip(a,0,1)*255))
R=random.Random(4)
# sols
g=np.minimum(np.minimum(X%.25,.25-X%.25),np.minimum(Y%.25,.25-Y%.25)); ton=np.random.default_rng(2).random((4,4))[np.floor(Y*4).astype(int)%4,np.floor(X*4).astype(int)%4]
c=mix([.60,.60,.57],[.72,.71,.67],noise(N,8,6,81)*.7+ton*.3); c*=(1-.16*noise(N,3,5,83))[...,None]; h=np.clip(g/.004,0,1); c*=(.5+.5*h)[...,None]; sauve('carrelage',tab(c)); sauve('carrelage_n',tab(normal(h*.5,1.2)))
row=np.floor(X*8); de=np.random.default_rng(6).random(8)[row.astype(int)]; bx=(X*8)%1; by=(Y+de)%1; t0=np.random.default_rng(7).random((8,3))[row.astype(int),np.minimum(2,np.floor(by*3)).astype(int)]; c1,_=wood([.16,.085,.045],[.36,.205,.11],91,False) if 'wood' in globals() else (None,None)
if c1 is None:
    exec(src[src.index('def wood('):src.index("c,h=wood([.19")]); c1,_=wood([.16,.085,.045],[.36,.205,.11],91,False)
jo=np.clip(np.minimum(np.minimum(bx,1-bx)/.03,np.minimum((by*3)%1,1-(by*3)%1)/.008),0,1); bo=np.asarray(Image.open('assets/tex/bois.webp').convert('RGB').resize((N,N))).astype(float)/255; bo=bo/bo.mean((0,1)); lat=np.zeros((N,N,3)); rr=np.random.default_rng(17)
for i in range(8):          # huit lames par carreau, chacune coupée dans une autre partie du bois
    for k in range(3): sel=(row==i)&(np.minimum(2,np.floor(by*3))==k); a,b=rr.integers(0,N,2); lat[sel]=np.roll(np.roll(bo,a,0),b,1)[sel]*(.82+.36*t0[i,k][...] if t0.ndim==2 else .82+.36*rr.random())
fibre=noise(N,3,3,97)[:, :]; g1=np.asarray(Image.fromarray(np.uint8(np.random.default_rng(23).random((6,N))*255)).resize((N,N),Image.BICUBIC))/255.
sauve('parquet',tab(np.array([.40,.255,.155])*np.clip(lat,.35,1.6)*(.86+.24*g1[...,None])*(.38+.62*jo[...,None]))); sauve('parquet_n',tab(normal(jo*.35+g1*.05,1.2)))
q=np.asarray(Image.open('assets/tex/brique.webp').convert('RGB')).astype(float)/255; gris=q.mean(2,keepdims=True); sauve('brique_claire',tab((gris+(q-gris)*.72)*1.55+.03)); im=Image.open('assets/tex/brique_n.webp'); sauve('brique_claire_n',im)
li=noise(N,110,3,101); c=mix([.42,.27,.15],[.66,.47,.29],np.clip((li-.3)*2.2,0,1)); c[noise(N,150,2,103)>.78]=[.27,.16,.09]; liege=tab(c); sauve('liege',liege)
on=np.sin(Y*2*np.pi*12)*.5+.5; c=mix([.30,.33,.36],[.46,.49,.52],on*.8+noise(N,4,6,111)*.5); sauve('rideau_fer',tab(c*(1-.25*noise(N,3,6,113))[...,None])); sauve('rideau_fer_n',tab(normal(on*.8,1.6)))
# ── emballages : 8 x 8 cases
W=1024; im=Image.new('RGB',(W,W)); d=ImageDraw.Draw(im); NO=['BISCOTTES','Farine','CAFÉ','Riz long','Pâtes','SUCRE','Lentilles','Chocolat','Thé noir','LESSIVE','Savon','Céréales','Sel fin','Soupe','Purée','Sardines','THON','Confiture','Miel','Biscuits','Chips','Huile','Vinaigre','Moutarde','Cacao','Levure','Semoule','Maïs','Tomates','Cornichons','Olives','Croquettes']
PA=['#b3261e','#1f4f8f','#e3a72f','#2f6b3b','#e8e0cf','#7a3b1e','#26303f','#c9582a','#5d8aa8','#8a2f4f','#dfd3a8','#3b7a74']
for i in range(64):
    x,y=(i%8)*128,(i//8)*128; a=PA[(i*5+i//8)%12]; b=PA[(i*7+3)%12]; b=b if b!=a else '#f1e7d0'; d.rectangle((x,y,x+127,y+127),fill=a); k=i%4
    if k==0: d.rectangle((x,y+38,x+127,y+88),fill=b)
    elif k==1: d.ellipse((x+14,y+20,x+114,y+104),fill=b)
    elif k==2: d.polygon([(x,y+127),(x+127,y+60),(x+127,y+127)],fill=b)
    else: d.rectangle((x+8,y+8,x+119,y+60),fill=b)
    f=police(BA if i%3 else BO,24); lum=lambda h:sum(int(h[q:q+2],16) for q in(1,3,5)); cible=b if k!=2 else a; ecrit(d,x+64,y+(63 if k<2 else 34),NO[(i*3+i//8)%32],f,'#1b1713' if lum(cible)>380 else '#f6efe0'); d.rectangle((x+90,y+106,x+118,y+120),fill='#f3eee2'); [d.line((x+92+q*3,y+107,x+92+q*3,y+119),fill='#111',width=1+q%2) for q in range(9)]; d.line((x,y,x+127,y),fill='#ffffff'); d.line((x+127,y,x+127,y+127),fill='#00000055')
sauve('produits',im,86)
# ── affiches de théâtre (4 côte à côte)
im=Image.new('RGB',(1024,384)); d=ImageDraw.Draw(im)
for i,(f0,f1,t,s) in enumerate((('#1a2140','#d9a653','La Nuit\ndes Masques','Théâtre du Rideau Bleu'),('#7c1620','#f0e2c4','Le Grand\nCasse','Comédie en cinq actes'),('#e6d9bd','#8a1a1f','L’Entrée\ndes Artistes','Dernière saison'),('#0f2f2c','#e7c98a','Valmère\nla Nuit','Revue, tous les soirs'))):
    x=i*256; d.rectangle((x,0,x+255,383),fill=f0); d.rectangle((x+12,12,x+243,371),outline=f1,width=2)
    if i==0: d.ellipse((x+78,150,x+178,290),fill=f1); d.ellipse((x+98,196,x+120,212),fill=f0); d.ellipse((x+136,196,x+158,212),fill=f0); d.arc((x+100,225,x+156,265),20,160,fill=f0,width=5)
    if i==1: d.ellipse((x+58,150,x+198,290),outline=f1,width=12); d.ellipse((x+110,202,x+146,238),fill=f1); [d.line((x+128,220,x+128+66*math.cos(a),220+66*math.sin(a)),fill=f1,width=6) for a in [q*math.pi/4 for q in range(8)]]
    if i==2: d.polygon([(x+70,300),(x+128,140),(x+186,300)],fill=f1); d.ellipse((x+104,130,x+152,178),fill=f1)
    if i==3: d.ellipse((x+140,140,x+200,200),fill=f1); [d.rectangle((x+20+q*31,300-R.randint(30,110),x+46+q*31,300),fill='#1d4a45') for q in range(7)]
    d.multiline_text((x+128,78),t,font=police(BO,36),fill=f1,anchor='mm',align='center',spacing=2); ecrit(d,x+128,340,s,police(BA,19),f1)
im=Image.blend(im,tab(np.tile(noise(N,6,6,120)[:384,:,None],(1,2,3))[:, :1024]),.10); sauve('affiches',im,86)
# ── enseignes
def enseigne(n,w,h,f,t,p,c,st=None):
    im=Image.new('RGB',(w,h),f); d=ImageDraw.Draw(im); ecrit(d,w/2,h*(.46 if not st else .38),t,p,c); 
    if st: ecrit(d,w/2,h*.80,st,police(BA,int(h*.18)),c)
    sauve(n,im,90)
enseigne('ens_epicerie',1024,160,'#14512f','Épicerie des Halles',police(BO,104),'#fff2cf')
enseigne('ens_bijou',1024,160,'#0a0d18','AURÈLE & FILS',police(BO,92),'#ffdf9e','JOAILLIERS DEPUIS 1911')
# ── le plan de Valmère (pour le tableau de la planque et l’écran de choix)
w,h=1600,900; im=Image.new('RGB',(w,h),'#d8ccb0'); d=ImageDraw.Draw(im,'RGBA'); 
riv=[(x,560+80*math.sin(x/260)+30*math.sin(x/97)) for x in range(-20,w+40,20)]; r2=[]
for k in range(-6,24):
    for j in range(-4,16):
        x=k*92+j*14; y=j*78-k*9; q=[(x+5,y+5),(x+86,y-3),(x+98,y+68),(x+17,y+76)]
        if R.random()<.10: d.polygon(q,fill=(150,170,120,255)); continue
        d.polygon(q,fill=(196,182,150,255),outline=(120,104,78,160))
        for z in range(R.randint(2,5)): a=x+12+R.random()*50; b=y+10+R.random()*36; d.rectangle((a,b,a+R.randint(12,30),b+R.randint(10,24)),fill=(168,150,116,255),outline=(110,94,70,200))
d.line(riv,fill=(120,148,160,255),width=78); d.line([(x,y-41) for x,y in riv],fill=(92,110,116,255),width=4); d.line([(x,y+41) for x,y in riv],fill=(92,110,116,255),width=4)
for a,b in(((180,-10),(420,920)),((760,-10),(820,920)),((1240,-10),(1150,920)),((-10,250),(1620,140)),((-10,820),(1620,760))): d.line((*a,*b),fill=(236,226,200,255),width=20)
for x,y in((205,560+80*math.sin(330/260)),): pass
f=police(BI,30)
for x,y,t,a in((300,70,'Quartier des Halles',0),(1010,70,'Le Vieux Théâtre',0),(1420,300,'Place Royale',0),(560,850,'Le Port',0),(1330,850,'La Gare',0),(940,560,'La Valme',0)): ecrit(d,x,y,t,f,(70,52,34,230))
pl=np.asarray(im).astype(float)/255; pp=np.asarray(tab(noise(N,5,7,131)).resize((w,h),Image.BICUBIC)).astype(float)/255; pl*=(.82+.3*pp)[...,None]
for x in(400,800,1200): pl[:,x-2:x+2]*=.88
for y in(450,): pl[y-2:y+2]*=.88
plan=tab(pl); sauve('plan_ville',plan,84)
# ── le grand tableau : liège, plan, fiches, photos, ficelles rouges
def papier(w,h,c='#efe6d2'): return Image.new('RGB',(w,h),c)
def colle(B,im,x,y,a,pun=True):
    m=Image.new('L',im.size,255); r=im.convert('RGBA'); r.putalpha(m); r=r.rotate(a,expand=True,resample=Image.BICUBIC); o=Image.new('RGBA',r.size,(0,0,0,0)); o.putalpha(r.split()[3].point(lambda v:v*110//255)); B.paste(o.filter(ImageFilter.GaussianBlur(5)),(x-r.width//2+6,y-r.height//2+9),o.filter(ImageFilter.GaussianBlur(5))); B.paste(r,(x-r.width//2,y-r.height//2),r)
    if pun: d=ImageDraw.Draw(B); d.ellipse((x-7,y-im.height//2+4,x+7,y-im.height//2+18),fill='#c0281e'); d.ellipse((x-3,y-im.height//2+6,x+2,y-im.height//2+11),fill='#f0978c')
def photo(k):
    s=np.zeros((170,230,3))+np.array([.30,.31,.33]); I=tab(s); d=ImageDraw.Draw(I); r=random.Random(k); d.rectangle((0,0,230,60),fill=(120,124,130)); x=0
    while x<230: q=r.randint(30,64); t=r.randint(30,110); g=r.randint(40,92); d.rectangle((x,t,x+q,170),fill=(g,g,g+3)); [d.rectangle((x+6+a*13,t+8+b*17,x+13+a*13,t+18+b*17),fill=(200,196,180) if r.random()<.35 else (30,30,34)) for a in range((q-8)//13) for b in range((150-t)//17)]; x+=q
    d.rectangle((0,140,230,170),fill=(48,48,50)); p=papier(250,206,'#f4f0e6'); p.paste(I,(10,10)); return p
def fiche(w,h,t,L,c='#f3ead2'):
    p=papier(w,h,c); d=ImageDraw.Draw(p); d.text((16,12),t,font=police(BA,26),fill='#8a1a1f'); [d.line((14,58+i*28,w-14,58+i*28),fill='#c9bd9f') for i in range(int((h-66)/28))]; [d.text((16,32+(i+1)*28-28+8),l,font=police(BI,21),fill='#27303f') for i,l in enumerate(L)]; return p
B=liege.resize((1024,1024)); G=Image.new('RGB',(2048,1024)); G.paste(B,(0,0)); G.paste(B.transpose(Image.FLIP_LEFT_RIGHT),(1024,0)); colle(G,plan.resize((1000,562),Image.LANCZOS),900,470,-1.2)
colle(G,photo(1),200,170,4); colle(G,photo(2),215,420,-5); colle(G,photo(3),1700,180,-3); colle(G,photo(4),1820,430,6); colle(G,photo(5),1640,660,-2)
colle(G,fiche(330,230,'1. ON ARRIVE',['Par l’entrée ?','Par l’arrière ?','Ou d’un seul coup ?']),260,800,2); colle(G,fiche(330,230,'2. ON AGIT',['En douceur.','Sous la menace.','Très, très vite.'],'#e6efe9'),760,880,-2); colle(G,fiche(330,230,'3. ON REPART',['À pied, par la ruelle.','Voiture garée.','Conducteur prêt.'],'#f0e0d6'),1250,880,1.5); colle(G,fiche(250,190,'HORAIRES',['Relève : 18 h 40','Fermeture : 19 h']),1860,850,-4)
d=ImageDraw.Draw(G); P=[(200,82),(560,330),(215,330),(780,520),(1090,360),(1700,92),(1090,360),(1820,345),(1240,600),(1640,574)]
for a,b in((0,1),(2,1),(1,3),(3,4),(4,5),(4,7),(3,8),(8,9)): d.line((P[a][0]+3,P[a][1]+5,P[b][0]+3,P[b][1]+5),fill='#4a3220',width=3); d.line((*P[a],*P[b]),fill='#b3201c',width=4)
for x,y in((560,330),(780,520),(1090,360),(1240,600)): d.ellipse((x-46,y-34,x+46,y+34),outline='#b3201c',width=6); d.ellipse((x-8,y-8,x+8,y+8),fill='#c0281e')
sauve('tableau_plan',G,86)
# ── tableau de l'équipe : ardoise verte, places vides pour les photos (collées par le jeu)
G=Image.new('RGB',(1024,768)); G.paste(liege.resize((1024,1024)),(0,0)); d=ImageDraw.Draw(G)
for i,t in enumerate(('PERCEUR','CONDUCTEUR','TIREUR')): p=papier(270,46,'#26303f'); ecrit(ImageDraw.Draw(p),135,23,t,police(BA,30),'#f0e2c4'); colle(G,p,190+i*322,70,[-1.5,1,-.6][i])
colle(G,fiche(560,96,'LA PART DE CHACUN',['Meilleurs ils sont, plus ils coûtent.']),512,690,.6); sauve('tableau_equipe',G,86)
# ── écrans de Pixel (2 x 2) : caméras, carte des alarmes, code, ondes
G=Image.new('RGB',(1024,576),'#03070c'); d=ImageDraw.Draw(G)
for i in range(4): x,y=(i%2)*256,(i//2)*144; ph=np.asarray(photo(11+i).crop((10,10,240,180)).resize((254,142)).convert('L')); G.paste(Image.merge('RGB',[Image.fromarray(np.uint8(ph*k)) for k in(.35,.75,.62)]),(x+1,y+1)); d.text((x+8,y+6),'CAM %02d'%(i+3),font=police(BA,18),fill='#d9ffe9'); d.ellipse((x+234,y+10,x+244,y+20),fill='#ff4030')
r=random.Random(9)
for i in range(60): a=(r.randint(530,1010),r.randint(10,270)); b=(a[0]+r.choice((-60,60,0)),a[1]+r.choice((-40,40,0))); d.line((*a,*b),fill='#1c6f8f',width=2); d.ellipse((a[0]-3,a[1]-3,a[0]+3,a[1]+3),fill='#59d0ff')
d.ellipse((720,90,820,190),outline='#ffb03a',width=4); d.text((730,196),'ALARME : LIGNE 2',font=police(BA,20),fill='#ffb03a')
for i in range(17): d.text((14,300+i*16),''.join(r.choice('0123456789ABCDEF') for _ in range(r.randint(14,44))),font=police(BA,16),fill='#3fe08a' if i%4 else '#d9ffe9')
for k,co in((0,'#ff5a4a'),(1,'#59d0ff'),(2,'#ffd06a')): d.line([(520+q*4,360+k*70+28*math.sin(q/6+k)*math.sin(q/21+k*2)) for q in range(125)],fill=co,width=3)
sauve('ecrans_pixel',G,88)
for n in('affiches','tableau_plan','tableau_equipe','ecrans_pixel','produits','carrelage','parquet'): pass
a=Image.new('RGB',(1600,1000)); a.paste(Image.open('assets/tex/tableau_plan.webp').resize((1000,500)),(0,0)); a.paste(Image.open('assets/tex/tableau_equipe.webp').resize((600,450)),(1000,0)); a.paste(Image.open('assets/tex/affiches.webp').resize((800,300)),(0,500)); a.paste(Image.open('assets/tex/produits.webp').resize((400,400)),(800,460)); a.paste(Image.open('assets/tex/ecrans_pixel.webp').resize((400,225)),(1200,460)); a.paste(Image.open('assets/tex/parquet.webp').resize((200,200)),(1200,700)); a.paste(Image.open('assets/tex/carrelage.webp').resize((200,200)),(1400,700)); a.paste(Image.open('assets/tex/ens_epicerie.webp').resize((800,125)),(0,810)); a.save('/tmp/texl.jpg')
