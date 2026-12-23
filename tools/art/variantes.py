# Combinaisons d'autres couleurs : le corps du modèle repeint, plis gardés -> godot/assets/persos/var/<modèle>_<couleur>.webp
import json,struct,io,os
import numpy as np
from PIL import Image,ImageFilter
D='godot/assets/persos/'; os.makedirs(D+'var',exist_ok=True)
COUL={'rouge':(.46,.035,.040),'noir':(.050,.050,.056),'orange':(.66,.24,.03),'gris':(.30,.31,.33),'vert':(.13,.20,.10)}
for n in ('Construction_Male_02','Construction_Female_01'):
    b=open(D+n+'.glb','rb').read(); k=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+k]); bn=b[28+k:]; i=next(i for i,x in enumerate(j['images']) if x['name'].endswith('_c')); v=j['bufferViews'][j['images'][i]['bufferView']]; o=v.get('byteOffset',0)
    a=np.asarray(Image.open(io.BytesIO(bn[o:o+v['byteLength']])).convert('RGB')).astype(np.float32)/255; H,W=a.shape[:2]; Y,X=np.mgrid[0:H,0:W]; corps=(X/W<.5)&(Y/H<=.83); base=np.array([.105,.150,.300],np.float32); d=(a/base).mean(2,keepdims=True)      # le bleu nuit n'est qu'une couleur fois les plis
    for c,q in COUL.items(): t=np.array(q,np.float32)*d; Image.fromarray(np.uint8(np.clip(np.where(corps[...,None],t,a),0,1)*255+.5)).save(f'{D}var/{n}_{c}.webp',quality=84)
print(sorted(os.listdir(D+'var')))
