// Armes « bras + arme + animations » du jeu ZMBLAND (CC BY 4.0) -> allégées
import {NodeIO} from '@gltf-transform/core'; import {ALL_EXTENSIONS} from '@gltf-transform/extensions';
import {resample,prune,dedup,quantize,textureCompress,simplify,weld} from '@gltf-transform/functions'; import {MeshoptSimplifier} from 'meshoptimizer'; import sharp from 'sharp'; import fs from 'fs';
const io=new NodeIO().registerExtensions(ALL_EXTENSIONS), [src,out,...ids]=process.argv.slice(2);
await MeshoptSimplifier.ready;
await Promise.all(ids.map(async id=>{const d=await io.read(`${src}/${id}.glb`);
  for(const a of d.getRoot().listAnimations())for(const c of a.listChannels())if(c.getTargetPath()=='scale'){const v=c.getSampler().getOutput().getArray();let k=1;for(let i=3;i<v.length;i++)if(Math.abs(v[i]-v[i%3])>1e-3){k=0;break}if(k)c.dispose()}
  await d.transform(weld(),simplify({simplifier:MeshoptSimplifier,ratio:.55,error:.0012}),resample({tolerance:4e-4}),textureCompress({encoder:sharp,targetFormat:'webp',resize:[1024,1024],quality:80}),dedup(),prune({keepLeaves:true}),quantize());
  await io.write(`${out}/${id}.glb`,d);console.log(id,fs.statSync(`${src}/${id}.glb`).size>>10,'->',fs.statSync(`${out}/${id}.glb`).size>>10)}));
