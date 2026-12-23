# Images des petits commerces : sols, murs, rayons, enseignes, tableaux -> assets/tex et godot/assets/tex     python3 tools/art/textures_commerces.py
s_=open('tools/art/textures_lieux.py').read(); exec(s_[:s_.index('# sols')])
A=lambda *c:np.array(c,float)
def carreaux(n): return np.minimum(np.minimum((X*n)%1,1-(X*n)%1),np.minimum((Y*n)%1,1-(Y*n)%1))/n
def brut(n,k,s=0): return np.random.default_rng(s).random((n,n))[np.floor(Y*n).astype(int)%n,np.floor(X*n).astype(int)%n]*k
# damier crème et noir
n=8; da=((np.floor(X*n)+np.floor(Y*n))%2)[...,None]; j=np.clip(carreaux(n)/.0022,0,1); v=noise(N,9,5,201)
c=(A(.74,.69,.58)*da+A(.075,.07,.075)*(1-da))*(.86+.22*v[...,None])*(.9+.2*brut(n,1,3)[...,None])*(.45+.55*j[...,None]); sauve('damier',tab(c)); sauve('damier_n',tab(normal(j*.4+v*.05,1.0)))
# tomettes
q=8; u=X*q; w=Y*q*2/math.sqrt(3)*.866*1.1547; # hexagones
def hexa(u,w):
    a=np.stack([u%1-.5,(w%math.sqrt(3))-math.sqrt(3)/2],-1); b=np.stack([(u+.5)%1-.5,((w+math.sqrt(3)/2)%math.sqrt(3))-math.sqrt(3)/2],-1); m=(a**2).sum(-1)<(b**2).sum(-1); g=np.where(m[...,None],a,b); i=np.stack([u,w],-1)-g; d=np.maximum(np.abs(g[...,0]),np.abs(g[...,0])*.5+np.abs(g[...,1])*math.sqrt(3)/2); return .5-d,i
ny=round(q/math.sqrt(3)); d,i=hexa(X*q,Y*ny*math.sqrt(3)); j=np.clip(d/.035,0,1); t=(np.sin(np.round(i[...,0]%q,2)*12.9+np.round(i[...,1]%(ny*math.sqrt(3)),2)*78.2)*43758.5)%1
c=mix([.44,.17,.09],[.66,.33,.19],t*.75+noise(N,9,4,203)*.35)*(.42+.58*j[...,None]); sauve('tomettes',tab(c)); sauve('tomettes_n',tab(normal(j*.5,1.1)))
# faïence de métro (blanche)
r=np.floor(Y*12); bx=(X*6+.5*(r%2))%1; by=(Y*12)%1; e=np.minimum(np.minimum(bx,1-bx)/6,np.minimum(by,1-by)/12); j=np.clip(e/.003,0,1); bo=np.clip(e/.012,0,1); t=np.random.default_rng(5).random((12,7))[r.astype(int)%12,np.floor(X*6+.5*(r%2)).astype(int)%6]
c=A(.86,.86,.83)*(.9+.13*t[...,None])*(.55+.45*j[...,None]); sauve('metro',tab(c)); sauve('metro_n',tab(normal(bo*.7,1.3)))
# lambris de bois peint (en gris clair : la couleur vient du lieu)
l=(X*10)%1; j=np.clip(np.minimum(l,1-l)/.05,0,1); f=noise(N,4,5,207); g=np.asarray(Image.fromarray(np.uint8(np.random.default_rng(29).random((5,N))*255)).resize((N,N),Image.BICUBIC))/255.
c=A(.84,.83,.80)*(.86+.12*g[...,None]+.08*f[...,None])*(.40+.60*j[...,None]); sauve('lambris',tab(c)); sauve('lambris_n',tab(normal(j*.6+g*.06,1.3)))
# papier peint à rayures (gris clair) et lino moucheté
c=A(.86,.85,.82)*(.80+.20*((X*12)%1<.5)[...,None])*(.95+.07*noise(N,60,2,209)[...,None]); im=tab(c); d=ImageDraw.Draw(im)
for a in range(12):
    for b in range(12): x=(a+.25)*N/12; y=(b+.5*(a%2)+.3)*N/12; k=N/110; d.polygon([(x,y-2*k),(x+k,y),(x,y+2*k),(x-k,y)],fill=(196,190,176))
sauve('papier_peint',im)
z=np.random.default_rng(11).random((N,N)); c=A(.62,.63,.62)*(.92+.12*noise(N,6,5,211)[...,None]); c[z>.965]=[.40,.42,.44]; c[z<.03]=[.80,.79,.76]; sauve('lino',tab(np.asarray(tab(c).filter(ImageFilter.GaussianBlur(.6))).astype(float)/255))
# boîtes de médicaments : 8 x 8 cases, blanches à bandes de couleur
W=1024; im=Image.new('RGB',(W,W)); d=ImageDraw.Draw(im); NO=['Doliflux','Vitamine C','SIROP','Calmyl','Gélules','Tisane','CRÈME','Lotion','Pansements','Zinc','Fer','Magnésium','Gouttes','Baume','Savon doux','Masque']; PA=['#1f6fb5','#2f9e6a','#d8453a','#e09a2b','#6b56a8','#1aa0a8','#c23f7c','#3c4a5c']
for i in range(64):
    x,y=(i%8)*128,(i//8)*128; a=PA[(i*5+i//8)%8]; bl=i%5!=0; d.rectangle((x,y,x+127,y+127),fill='#f1f3f2' if bl else a); d.rectangle((x,y+(88 if i%3 else 0),x+127,y+(127 if i%3 else 34)),fill=a if bl else '#f1f3f2'); (i%4==1) and d.polygon([(x+80,y),(x+127,y),(x+127,y+80)],fill=a if bl else '#ffffff')
    ecrit(d,x+64,y+60,NO[(i*3+i//8)%16],police(BA,23),a if bl else '#ffffff'); d.rectangle((x+14,y+72,x+80,y+76),fill='#9aa3a8'); d.line((x,y,x+127,y),fill='#ffffff'); d.line((x+127,y,x+127,y+127),fill='#a7adb0',width=2)
sauve('produits_pharma',im,86)
# ── enseignes : [fond, texte, police, taille, couleur, dessous]
def ens(n,f,t,p,z,c,st=None,dessin=None):
    im=Image.new('RGB',(1024,160),f); d=ImageDraw.Draw(im); 
    if dessin: dessin(d)
    ecrit(d,512,72 if not st else 60,t,police(p,z),c); st and ecrit(d,512,130,st,police(BA,30),c); sauve('ens_'+n,im,90)
rai=lambda c1,c2:lambda d:[d.rectangle((i*64,0,i*64+63,159),fill=c1 if i%2 else c2) for i in range(16)]
ens('tabac','#5a0f12','Tabac du Port',BO,100,'#ffe7b0','PRESSE  ·  LOTO  ·  TIMBRES')
ens('laverie','#0f5f86','Lavomatique',BA,112,'#ffffff','OUVERT 24 H / 24',lambda d:[d.ellipse((x,y,x+z,y+z),outline='#7fd0ee',width=4) for x,y,z in((40,30,90),(120,80,50),(880,24,100),(840,96,40),(960,110,30))])
ens('boulangerie','#e9c98c','Au Bon Levain',BI,112,'#4a2410','BOULANGERIE  ·  PÂTISSERIE')
ens('friperie','#d64a7a','Deuxième Main',BI,112,'#fff4e0','FRIPERIE  ·  COSTUMES  ·  CURIOSITÉS')
ens('station','#f0f0ea','ESSENCE DE L’EST',BA,104,'#c4171c',None,lambda d:(d.rectangle((0,0,1024,22),fill='#c4171c'),d.rectangle((0,138,1024,160),fill='#c4171c')))
ens('pharmacie','#0d6b3f','Pharmacie Royale',BO,100,'#f2fff6')
ens('bar','#0b0b10','Le Zinc',BI,124,'#ffc04a','BAR  ·  BILLARD  ·  MUSIQUE')
ens('caviste','#2c0d1a','La Cave du Palais',BO,96,'#f1cf8a','VINS RARES  ·  SPIRITUEUX')
ens('telephonie','#f4f6fa','phonéo',BA,124,'#e8562a',None,lambda d:d.rounded_rectangle((250,28,300,132),10,outline='#e8562a',width=9))
ens('preteur','#1d1a16','Crédit du Pont',BO,96,'#ffcf5a','PRÊTS SUR GAGES  ·  ACHAT D’OR')
ens('change','#0c2f5c','Change Royal',BA,108,'#ffd76a','CURRENCY EXCHANGE  ·  NO COMMISSION')
# ── tableaux : cours des devises, ardoise du menu, programme de lavage, prix de l'essence (4 images côte à côte)
im=Image.new('RGB',(2048,512),'#0a0f16'); d=ImageDraw.Draw(im)
for i,(p,a,b) in enumerate((('DOLLAR','1,06','1,11'),('LIVRE','0,82','0,87'),('YEN','161,2','168,9'),('FRANC SUISSE','0,93','0,98'),('COURONNE','11,20','11,90'),('DIRHAM','10,65','11,05'))): y=100+i*64; d.text((24,y),p,font=police(BA,38),fill='#ffd76a'); d.text((330,y),a,font=police(BA,40),fill='#6dffb0',anchor='ra' if 0 else None); d.text((424,y),b,font=police(BA,40),fill='#ff9a7a')
d.text((24,26),'DEVISES',font=police(BA,34),fill='#ffffff'); d.text((330,30),'ACHAT',font=police(BA,26),fill='#9fb4c8'); d.text((424,30),'VENTE',font=police(BA,26),fill='#9fb4c8')
d.rectangle((512,0,1023,511),fill='#1b211d'); ecrit(d,768,60,'Ce soir',police(BI,64),'#f3e6c4')
for i,(t,p) in enumerate((('Demi','3,50'),('Verre de rouge','4,00'),('Pastis','3,00'),('Croque-monsieur','7,50'),('Assiette du patron','12,00'),('Café','1,60'))): d.text((548,120+i*60),t,font=police(BI,36),fill='#e8e2d0'); d.text((985,120+i*60),p,font=police(BI,36),fill='#f0b35a',anchor='ra')
d.rectangle((1024,0,1535,511),fill='#e8f4f8'); ecrit(d,1280,56,'MODE D’EMPLOI',police(BA,46),'#0f5f86')
for i,t in enumerate(('1   Chargez le linge','2   Ajoutez la lessive','3   Payez à la centrale','4   Appuyez sur votre numéro','5   Ne laissez rien traîner')): d.text((1060,120+i*70),t,font=police(BA,36),fill='#1f3a4a')
d.rectangle((1536,0,2047,511),fill='#c4171c'); d.rectangle((1552,16,2031,495),fill='#0b0b0d')
for i,(t,p) in enumerate((('SP95','1,789'),('SP98','1,869'),('GAZOLE','1,694'),('GPL','0,979'))): d.text((1576,50+i*112),t,font=police(BA,56),fill='#ffffff'); d.text((2010,42+i*112),p,font=police(BA,70),fill='#ffb02a',anchor='ra')
sauve('panneaux',im,88)
o=Image.new('RGB',(1500,900)); 
for i,k in enumerate(('damier','tomettes','metro','lambris','papier_peint','lino','produits_pharma')): o.paste(Image.open(f'assets/tex/{k}.webp').resize((300,300)),((i%5)*300,(i//5)*300))
o.paste(Image.open('assets/tex/panneaux.webp').resize((900,225)),(600,300))
for i,k in enumerate(('tabac','laverie','boulangerie','friperie','station','pharmacie','bar','caviste','telephonie','preteur','change')): o.paste(Image.open(f'assets/tex/ens_{k}.webp').resize((375,58)),((i%4)*375,610+(i//4)*70))
o.save(sys.argv[1] if len(sys.argv)>1 and sys.argv[1].endswith('g') else '/tmp/tc.jpg')
