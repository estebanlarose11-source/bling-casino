// Animations Rocketbox -> assets/anims.json (quaternions 16 bits en base64, 15 images/s, 8 s au plus, sur place)
import {NodeIO} from '@gltf-transform/core'; import fs from 'fs';
const dir=process.argv[2], io=new NodeIO(), out={};
const FPS=15, MAX={walk_neutral_01:9,run_neutral_01:9};
const slerp=(a,b,t)=>{let d=a[0]*b[0]+a[1]*b[1]+a[2]*b[2]+a[3]*b[3],s=d<0?-1:1;const r=[0,1,2,3].map(i=>a[i]*(1-t)+b[i]*s*t),l=Math.hypot(...r);return r.map(x=>x/l)};
for(const f of fs.readdirSync(dir).filter(f=>f.endsWith('.glb'))){
  const doc=await io.read(dir+'/'+f), an=doc.getRoot().listAnimations().sort((a,b)=>b.listChannels().length-a.listChannels().length)[0];
  const name=f.slice(2,-4), rot={}, pos={}; let dur=0;
  for(const c of an.listChannels()){const n=c.getTargetNode()?.getName(),s=c.getSampler();if(!n)continue;
    const d={t:s.getInput().getArray(),v:s.getOutput().getArray(),st:s.getInterpolation()=='CUBICSPLINE'?3:1};dur=Math.max(dur,d.t.at(-1));
    if(c.getTargetPath()=='rotation')rot[n]=d;if(c.getTargetPath()=='translation')pos[n]=d}
  const start=Math.min(...Object.values(rot).map(d=>d.t[0]));dur=Math.min(dur-start,MAX[name]||8);
  const N=Math.max(2,Math.round(dur*FPS)+1);
  const at=(d,k,t)=>{let i=0;while(i<d.t.length-2&&d.t[i+1]<t)i++;const u=d.t.length<2?0:Math.min(1,Math.max(0,(t-d.t[i])/(d.t[i+1]-d.t[i]||1)));
    const g=j=>Array.from({length:k},(_,q)=>d.v[(j*d.st+(d.st==3?1:0))*k+q]);if(d.t.length<2)return g(0);const a=g(i),b=g(i+1);return k==4?slerp(a,b,u):a.map((x,q)=>x+(b[q]-x)*u)};
  const RX=/^Bip01( (Pelvis|Spine\d?|Neck|Head|[LR] (Clavicle|UpperArm|Forearm|Hand|Thigh|Calf|Foot|Toe0|Finger\d1?)))?$/;
  const bones=Object.keys(rot).filter(n=>RX.test(n)), q=new Int16Array(bones.length*N*4), p=[];
  for(let i=0;i<N;i++){const t=start+i*dur/(N-1);bones.forEach((b,j)=>at(rot[b],4,t).forEach((x,k)=>q[(j*N+i)*4+k]=Math.round(x*32767)));
    p.push(...at(pos['Bip01'],3,t).map(x=>+x.toFixed(4)))}
  out[name]={dur:+dur.toFixed(3),n:N,bones,q:Buffer.from(q.buffer).toString('base64'),p};
  console.log(name,dur.toFixed(2),N,bones.length,'root',p.slice(0,3),p.slice(-3));
}
fs.writeFileSync('assets/anims.json',JSON.stringify(out));console.log(fs.statSync('assets/anims.json').size>>10,'Ko');
