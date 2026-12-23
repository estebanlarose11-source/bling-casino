// Meubles des lieux de la campagne (planque, commerces), repris du jeu ZMBLAND (CC BY / CC0, voir CREDITS.md) -> godot/assets/meubles
// Chaque modèle est recentré : pied au sol, milieu à l'origine. node tools/art/meubles2.mjs <dossier zmbdlnd>
import {NodeIO} from '@gltf-transform/core'; import {ALL_EXTENSIONS} from '@gltf-transform/extensions'; import {prune,dedup,quantize,textureCompress,simplify,weld,flatten,join,getBounds,clearNodeTransform,transformMesh} from '@gltf-transform/functions'; import {MeshoptSimplifier} from 'meshoptimizer'; import sharp from 'sharp'; import fs from 'fs';
const io=new NodeIO().registerExtensions(ALL_EXTENSIONS),src=process.argv[2]+'/godot/assets/',O='assets/meubles/'; await MeshoptSimplifier.ready;
// nom : [fichier, part des triangles gardée, taille des textures, longueur voulue (m) sur l'axe le plus long, 0 = telle quelle]
const L={frigo:['magasin/frigo',.7,1024,0],congelateur:['magasin/congelateur',.6,512,0],conserves:['magasin/conserves',.3,256,.32],vitrine_frais:['magasin/vitrine_frais',.7,512,0],terminal:['magasin/terminal',.5,256,0],etabli:['bricole/etabli',.25,1024,2.4],
 coupe:['ville/coupe',.7,1024,0],berline:['ville/berline',.6,512,0],pickup:['ville/pickup',.6,512,0],poubelle:['rue/poubelle_roulettes',.3,512,1.15],caisse_armes:['butin/caisse_mystere',.5,512,1.3],papiers:['recit/pile_papiers',.3,256,.34],trousse:['bureau/trousse_murale',.4,256,.42],extincteur:['labo/extincteur',.4,256,.55],vestiaire:['bureau/vestiaire',.5,512,1.85],gaz:['craft/gaz',.4,512,1.5],cle:['craft/masse_t',.3,256,.42]};
const only=process.argv[3]?.split(',');
await Promise.all(Object.entries(L).filter(([n])=>!only||only.includes(n)).map(async([n,[f,r,s,t]])=>{const d=await io.read(src+f+'.glb'),R=d.getRoot();
 for(const m of R.listMaterials()){m.setNormalTexture(null);m.setOcclusionTexture(null)}
 await d.transform(flatten(),weld(),simplify({simplifier:MeshoptSimplifier,ratio:r,error:.004}),join());
 const sc=R.listScenes()[0]; let b=getBounds(sc); const k=t?t/Math.max(b.max[0]-b.min[0],b.max[1]-b.min[1],b.max[2]-b.min[2]):1; const T=[k,0,0,0,0,k,0,0,0,0,k,0,-k*(b.min[0]+b.max[0])/2,-k*b.min[1],-k*(b.min[2]+b.max[2])/2,1];
 for(const q of R.listNodes()) if(q.getMesh()){const m=q.getWorldMatrix();transformMesh(q.getMesh(),mul(T,m));q.setMatrix([1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1]);}
 await d.transform(textureCompress({encoder:sharp,targetFormat:'webp',resize:[s,s],quality:78}),dedup(),prune(),quantize()); await io.write(O+n+'.glb',d); b=getBounds(sc);
 console.log(n.padEnd(14),fs.statSync(O+n+'.glb').size>>10,'Ko',b.min.map(x=>x.toFixed(2)).join(),b.max.map(x=>x.toFixed(2)).join(),R.listNodes().filter(q=>q.getMesh()).length,JSON.stringify(R.getAsset().extras?.title||''))}));
function mul(a,b){const o=[];for(let c=0;c<4;c++)for(let r=0;r<4;r++)o[c*4+r]=a[r]*b[c*4]+a[4+r]*b[c*4+1]+a[8+r]*b[c*4+2]+a[12+r]*b[c*4+3];return o}
