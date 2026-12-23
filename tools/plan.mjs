import * as M from '../src/map.js'; import fs from 'fs';
fs.writeFileSync('/tmp/map.json',JSON.stringify({boxes:M.boxes,floors:M.floors,ceils:M.ceils,ramps:M.ramps,props:M.props,lamps:M.lamps,doors:M.doorsV,coffres:M.COFFRES,deco:M.deco}));
for(const k in M.LV){const L=M.LV[k];console.log(k);for(let j=0;j<L.h;j+=2){let s='';for(let i=0;i<L.w;i++)s+=L.g[j*L.w+i]?(L.g[j*L.w+i]>1?'·':' '):'#';if(/[ ·]/.test(s))console.log(s)}}
for(const k in M.gateState)M.setGate(k,false);
const P={rue:[0,0,40],hall:[0,0,14],secu:[18,0,14],salon:[-17,0,12],direct:[18,4.6,-16.5],coffre:[-15,-5,1],or:[-29.8,-5,-2],quai:[12,-5,-12],tunnel:[8,-5,57],archives:[0,0,-15],tech:[-18,0,-12],conseil:[19,4.6,8],nord:[-8,0,-24],rampe:[12,-5,-40]};
for(const a in P){let s=a.padEnd(9);for(const b in P){const f=([x,y,z])=>({x,y,z}),p=M.path(f(P[a]),f(P[b]));let l=0;if(p)for(let i=1;i<p.length;i++)l+=Math.hypot(p[i][0]-p[i-1][0],p[i][1]-p[i-1][1]);s+=(p?l.toFixed(0):'XX').padStart(5)}console.log(s)}
