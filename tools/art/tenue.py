# Combinaison de la Troupe : un seul bleu nuit, gants et chaussures noirs (change l'image rangée dans le modèle). Une seule fois par fichier.
import json,struct,io,sys
import numpy as np
from PIL import Image
for f in sys.argv[1:]:
    b=open(f,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+n]); bn=b[20+n+8:]
    if j['asset'].get('extras',{}).get('tenue'): print('déjà fait',f); continue
    k=next(i for i,x in enumerate(j['images']) if x.get('name','').endswith('_c')); v=j['images'][k]['bufferView']; bv=j['bufferViews'][v]; o=bv.get('byteOffset',0)
    a=np.asarray(Image.open(io.BytesIO(bn[o:o+bv['byteLength']])).convert('RGB')).astype(np.float32)/255; H,W=a.shape[:2]; c=a.copy()
    L=a@np.array([.3,.55,.15],np.float32); Y,X=np.mgrid[0:H,0:W]; x=X/W; y=Y/H; corps=x<.5
    bas=L.copy()
    from PIL import ImageFilter
    fl=np.asarray(Image.fromarray(np.uint8(L*255)).filter(ImageFilter.GaussianBlur(H/22))).astype(np.float32)/255
    det=np.clip((L+.03)/(fl+.03),.45,1.8)                                   # plis et coutures gardés, grandes différences de clarté enlevées
    nuit=np.array([.105,.150,.300],np.float32); t=nuit[None,None]*(det[...,None]**1.15)
    main=(y>.83); noir=np.array([.050,.050,.056],np.float32)*(det[...,None]**1.1)
    t=np.where(main[...,None],noir,t); vide=(L<.012)[...,None]; c=np.where(corps[...,None],np.where(vide,a*0+.03,t),a)
    s=io.BytesIO(); Image.fromarray(np.uint8(np.clip(c,0,1)*255+.5)).save(s,'WEBP',quality=88); d=s.getvalue()
    # nouveau bloc à la fin du binaire
    while len(bn)%4: bn+=b'\0'
    j['bufferViews'][v]={'buffer':0,'byteOffset':len(bn),'byteLength':len(d)}; bn+=d
    while len(bn)%4: bn+=b'\0'
    j['images'][k]['mimeType']='image/webp'; j['buffers'][0]['byteLength']=len(bn); j['asset'].setdefault('extras',{})['tenue']=1
    q=json.dumps(j,separators=(',',':')).encode(); q+=b' '*(-len(q)%4)
    open(f,'wb').write(struct.pack('<III',0x46546C67,2,12+8+len(q)+8+len(bn))+struct.pack('<II',len(q),0x4E4F534A)+q+struct.pack('<II',len(bn),0x004E4942)+bn); print('ok',f,len(bn)>>10)
