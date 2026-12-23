#!/usr/bin/env python3
# Fabrique CREDITS.md et godot/data/credits.txt à partir des informations rangées dans chaque modèle. python3 tools/credits.py
import json,struct,glob,os,re
R={'xd':'Springfield XD (pistolet : raimeiyonke, bras : DJMaesen)','ak74':'AK-74M (fusil : creationwasteland, bras : DJMaesen)','m4a1':'Colt M4A1','spas12':'Franchi SPAS-12','scorpion':'CZ Scorpion Evo 3 (arme : AlexFinsher, bras : Blue-Spirit)','police':'voiture de police','ambulance':'ambulance','suv':'4x4','baie':'baies de serveurs','pc':'ordinateurs','chaise':'chaises de bureau','armoire':'armoires','casiers':'casiers','caisse':'caisses enregistreuses'}
S={'xd':('FPS pistol animations','Cransh','https://sketchfab.com/models/0d7a343dcb6f401197a73c91aee93f6d'),'ak74':('FPS AK-74m animations','Cransh','https://sketchfab.com/models/94be8385c402474cacd39bc096c6ca14'),'m4a1':('M4 - FPS Weapon Animations Pack (v.1)','barcodegames','https://sketchfab.com/models/662fc74dda2646cfb48fc610705768ef'),'spas12':('FPS Character Animation Pack Saps-12','Cristian David Duque Camacho (DuqueCD7)','https://sketchfab.com/models/3e5ebbd4ace24f2e92eadb7252927b31'),'scorpion':('Scorpion | First Person Animations (2026 Remake)','1Matzh','https://sketchfab.com/models/f2bdfac775344004ad38d0318f0664a4')}
L=[]
for f in sorted(glob.glob('assets/armes/*.glb'))+sorted(glob.glob('assets/meubles/*.glb')):
    k=os.path.basename(f)[:-4]; b=open(f,'rb').read(); j=json.loads(b[20:20+struct.unpack('<I',b[12:16])[0]]); x=j['asset'].get('extras',{})
    if k in S: t,a,u=S[k]; lic='CC BY 4.0'
    elif x: t,a,u=x['title'],re.sub(r' \(http.*','',x['author']),x['source']; lic=re.sub(r' \(http.*','',x['license']).replace('CC-BY-','CC BY ')
    else: print('SANS CRÉDIT :',f); continue
    L.append((R.get(k,k),t,a,u,lic))
K='https://sketchfab.com/models/'; L+=[
 ('Desert Eagle (pistolet : ELIZION, bras : Blue-Spirit)','Desert Eagle | First Person Animations','1Matzh',K+'09a213d8510a42d1b747135e85712eff','CC BY 4.0'),
 ('MPA 30 SST (arme : eNse7en, bras : DJMaesen)','SMG FPS Animations','Cransh',K+'ca37ea9148dc4fcc9cc632175d311b23','CC BY 4.0'),
 ('Saiga-9 (arme : rwroclav, bras : DJMaesen)','FPS Saiga animations','Cransh',K+'8c911e4dbe9145dfaf7b269bb351f6b4','CC BY 4.0'),
 ('Saiga-9, course','FPS Arms saiga animations remake','Cransh',K+'74e30b71e4a049b2a82b9d18f58e623c','CC BY 4.0'),
 ('Carabine à lunette (fusil : Oleg Anufriev « Naches », bras : DJMaesen)','FPS animations sniper rifle','Cransh',K+'c15ae8393d824f5b929e3f69691cdd31','CC BY 4.0'),
 ('Walther P38','Service Pistol','Poly Haven','https://polyhaven.com/a/service_pistol','CC0')]
A=[('Personnages et animations','Microsoft Rocketbox Avatar Library, Microsoft (licence MIT), https://github.com/microsoft/Microsoft-Rocketbox'),('Matières','béton, brique, métal, tôle et rideau de fer : Poly Haven (CC0), https://polyhaven.com. Les autres (marbre, bois, cuir, tapis, tableaux…) sont dessinées par le jeu.'),('Voix','synthèse vocale Piper avec sherpa-onnx. Voix « siwis » (corpus SIWIS, CC BY 4.0) et « upmc » Jessica et Pierre (CC BY-SA 4.0), retravaillées. Les répliques enregistrées avec « upmc » sont partagées sous CC BY-SA 4.0.'),('Polices','Bodoni Moda et Barlow Semi Condensed (SIL Open Font License)'),('Moteur','Godot Engine 4.8 (licence MIT), https://godotengine.org'),('Outils','Blender, Intel Open Image Denoise'),('Musique, bruitages, décor, éclairage, scénario','originaux, faits pour ce jeu')]
T='Une fiction. Valmère, sa banque et ses habitants n’existent pas.\n\nMODÈLES 3D (allégés pour le jeu)\n'+'\n'.join(f'•  {t}, par {a} : {r}. {lic}' for r,t,a,u,lic in L)+'\n\n'+'\n\n'.join(f'{k.upper()}\n{v}' for k,v in A)+'\n'
open('godot/data/credits.txt','w').write(T)
open('CREDITS.md','w').write('# Crédits\n\nModèles repris de Sketchfab (allégés, textures réduites) :\n\n| Dans le jeu | Œuvre | Auteur | Licence |\n|---|---|---|---|\n'+'\n'.join(f'| {r} | [{t}]({u}) | {a} | [{lic}](https://creativecommons.org/licenses/by/4.0/) |' for r,t,a,u,lic in L)+'\n\n'+'\n\n'.join(f'**{k}** : {v}' for k,v in A)+'\n')
