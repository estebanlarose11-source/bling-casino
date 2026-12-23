#!/usr/bin/env python3
# Voix du jeu (synthèse Piper) : siwis (CC BY 4.0), upmc pierre / jessica (CC BY-SA 4.0).
# Lit tous les textes dits dans godot/scripts → godot/assets/voix/<empreinte>.ogg. Usage : python3 tools/art/voix.py [k n] (part k sur n)
import re,sys,os,hashlib,subprocess; sys.path.insert(0,'tools/voix/modeles/lib'); import numpy as np, sherpa_onnx as so
from scipy.signal import butter,sosfilt,resample_poly
D='tools/voix/modeles/vits-piper-fr_FR-'; T={}
def modele(n):
    if n not in T:
        d=D+n; f=[x for x in os.listdir(d) if x.endswith('.onnx')][0]; T[n]=so.OfflineTts(so.OfflineTtsConfig(model=so.OfflineTtsModelConfig(vits=so.OfflineTtsVitsModelConfig(model=f'{d}/{f}',lexicon='',data_dir=d+'/espeak-ng-data',tokens=d+'/tokens.txt',noise_scale=.7,noise_scale_w=.85),num_threads=1)))
    return T[n]
# qui : modèle, voix, demi-tons, vitesse, radio
R={'Le Metteur en scène':('upmc-medium',1,-.8,1.02,0),'Le caissier':('gilles-low',0,1.0,1.18,0),'Le joaillier':('gilles-low',0,-1.0,1.08,0),'Monsieur Anselme':('gilles-low',0,-2.4,.95,.5),'Odette':('siwis-medium',0,-2.6,.95,.5),'Commissaire Varga':('siwis-medium',0,-1.5,.98,.55),'Velours':('upmc-medium',0,0,1.02,0),'Pixel':('upmc-medium',0,2.2,1.12,.35),'Le Balcon':('siwis-medium',0,1.5,1.12,1),'Radio':('siwis-medium',0,2,1.15,1),'Marteau':('upmc-medium',1,-2.5,1.05,0),'Enclume':('upmc-medium',1,-4.2,1.0,0),'Ferraille':('upmc-medium',1,-1,1.12,0),'Le Ténor':('upmc-medium',1,.4,.96,0),'Le Machiniste':('upmc-medium',1,1.2,1.12,.4),'Un vigile':('upmc-medium',1,2.4,1.0,0),'moi':('upmc-medium',1,-.5,1.18,0),'police':('upmc-medium',1,-1.6,1.2,.9),'civil':('upmc-medium',0,1,1.25,0),'recit':('upmc-medium',1,-1.6,.88,0)}
# les commerçants : cinq voix d'hommes et trois de femmes, réglées différemment
R.update({'Le buraliste':('gilles-low',0,-1.8,1.02,0),'Le pompiste':('upmc-medium',1,.6,1.1,0),'Le barman':('gilles-low',0,-3.0,1.0,0),'Le caviste':('upmc-medium',1,1.6,.98,0),'Le vendeur':('gilles-low',0,2.2,1.2,0),'Le prêteur':('upmc-medium',1,-2.0,.94,0),'Le guichetier':('gilles-low',0,.2,1.1,0),'La gérante':('siwis-medium',0,-1.2,1.04,0),'La boulangère':('upmc-medium',0,-1.4,1.06,0),'La vendeuse':('siwis-medium',0,1.0,1.12,0),'La pharmacienne':('upmc-medium',0,1.0,1.08,0)})
PATRONS=['Le caissier','Le joaillier']+[k for k in R if k in('Le buraliste','Le pompiste','Le barman','Le caviste','Le vendeur','Le prêteur','Le guichetier','La gérante','La boulangère','La vendeuse','La pharmacienne')]
CRIS={'Monsieur Anselme':['Monsieur Anselme, bijoutier. J’aurais bien racheté ces bijoux… Qu’est-ce que tu me proposes ?','Monsieur Anselme, bijoutier. Rappelle-moi quand tu auras quelque chose qui brille.','Bon… Tu as l’œil. Je monte un peu.','Tu exagères. Pour la peine, je baisse.','Marché conclu. Mon coursier passe dans l’heure.'],'Odette':['Bon… Tu as l’œil. Je monte un peu.','Tu exagères. Pour la peine, je baisse.','Marché conclu. Mon coursier passe dans l’heure.'],'moi':['À terre ! Tout le monde à terre !','Personne ne bouge !','Les mains en l’air, maintenant !','Assis ! Et on reste calme !','Personne ne joue les héros !'],'police':['Police ! Lâchez vos armes !','Contact ! Contact dans le hall !','On avance ! Couvrez-moi !','Homme à terre ! Homme à terre !'],'civil':['Ne tirez pas, je vous en supplie !','Oh mon dieu…','Laissez-nous partir !'],'recit':['Un seul braquage. Neuf masques. Quarante-cinq minutes.','Une banque, trente-deux otages, soixante coffres. Et personne ne doit mourir.']}
def textes():
    b=open('godot/scripts/braquage.gd').read(); d=open('godot/scripts/donnees.gd').read(); L=set()
    for m in re.finditer(r'dit\(((?:"[^"]*"|[^,"])*?), (.*)',b):
        q=re.findall(r'"([^"]+)"',m[1]); q=[x for x in q if x in R]; r=m[2]; r=r[:r.find(')')] if False else r
        t=[x for x in re.findall(r'"([^"]{12,})"',r)]
        if not q: continue
        fin=re.match(r'\[|"',r); t=t if r.startswith('"Recon') or 'if' in r[:220] and len(t)>1 and ('if force' in r or r.startswith('"Reconn')) else t[:1]
        for w in q:
            for x in t:
                if '%d' in x: L|={(w,x.replace('%d',str(n))) for n in(45,22)}
                else: L.add((w,x))
    for m in re.finditer(r'"who": ?"([^"]+)", ?"txt": ?"([^"]+)"',d+b): L.add((m[1],m[2]))
    v=d[d.index('const RECO'):]; v=v[:v.index(']')]; L|={('Commissaire Varga',x) for x in re.findall(r'"([^"]+)"',v)}
    v=d[d.index('const VARGA'):]; v=v[:v.index(']')]; L|={('Commissaire Varga',x) for x in re.findall(r'"([^"]+)"',v)}
    for f in ('casse','repaire','jeu','bureau'):   # la planque et les petits lieux : toutes les phrases entre les parenthèses
        t=open(f'godot/scripts/{f}.gd').read()
        for m in re.finditer(r'\b(?:dit|dire)\((L\.patron|"[^"]+"), ',t):
            i=m.end(); n=1; j=i; g=False
            while n and j<len(t):
                c=t[j]; g=g!=(c=='"'); n+=0 if g else (c in '([')-(c in ')]'); j+=1
            for w in (PATRONS if m[1][0]=='L' else [m[1].strip('"')]): L|={(w,x) for x in re.findall(r'"([^"]{8,})"',t[i:j]) if '%' not in x and w in R}
    L|={('Pixel',x) for x in re.findall(r'_pixel_dit\([\d.]+, "([^"]+)"',open('godot/scripts/jeu.gd').read())}
    for w in CRIS: L|={(w,x) for x in CRIS[w]}
    return sorted(L)
nom=lambda w,x:hashlib.md5((w+'|'+x).encode()).hexdigest()[:12]
if __name__=='__main__':
    k,n=(int(sys.argv[1]),int(sys.argv[2])) if len(sys.argv)>2 else (0,1); r=np.random.default_rng(1)
    for i,(w,x) in enumerate(textes()):
        f=f'godot/assets/voix/{nom(w,x)}.ogg'
        if i%n!=k or os.path.exists(f): continue
        m,sid,st,v,rad=R.get(w,R['Marteau']); y=x.replace('…',', ').replace('’',"'"); q=2**(st/12); a=modele(m).generate(y,sid=sid,speed=v/q); s=np.array(a.samples,np.float32); sr=int(a.sample_rate*q)
        s=np.interp(np.arange(0,len(s),sr/32000),np.arange(len(s)),s); s/=np.abs(s).max()+1e-6; o=lambda b,t:sosfilt(butter(3,b,t,fs=32000,output='sos'),s)
        s=o(90,'high'); s=s+.35*sosfilt(butter(2,[2500,6000],'band',fs=32000,output='sos'),s)
        if rad: z=sosfilt(butter(4,[380,3300],'band',fs=32000,output='sos'),s); z=np.tanh(z*4)*.45+r.normal(0,.010,len(z)); s=s*(1-rad)+z*rad*1.2
        s=np.tanh(s/np.sqrt((s**2).mean())*.17*1.15)/1.0; s=np.concatenate([np.zeros(600),s,np.zeros(2500)])
        subprocess.run(['ffmpeg','-y','-loglevel','error','-f','f32le','-ar','32000','-ac','1','-i','-','-c:a','libvorbis','-q:a','3',f],input=s.astype(np.float32).tobytes(),check=True)
    if k==0: print(len(textes()),'phrases')
