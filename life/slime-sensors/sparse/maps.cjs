// The layout is known ahead of time. Calibrate from steady, simulated old-pipe flows.
// All zero-, one-, and adjacent two-wall openings are considered, including controls.
const {lab}=require('../wall-pairs/lab.cjs'),fs=require('fs'),path=require('path');
function generate({seed,lift}){
 const n=new Network(seed),wait=120+Math.floor(81*rng(seed*41701)());
 for(let i=0;i<wait;i++)n.step();
 const old=n.live.slice(),original=bfs(n);
 const total=old.reduce((v,e)=>v+e.d,0),raised=old.reduce((v,e)=>v+Math.max(lift,e.d),0);
 for(let e of old)e.d=Math.max(e.d,lift)*total/raised;
 n.solve();
 const flow=()=>old.map(e=>e.q),walls=n.edges.filter(e=>!e.open);
 const id=old.map(e=>e.id),q=flow(),head=n.p[A]-n.p[B];
 const cases=[{doors:[],gain:0,q,twins:false,head}];
 const single={};
 function read(list){
  for(let e of list){e.open=true;e.d=.11}
  n.prepare();const gain=original-bfs(n);
  const doors=list.map(e=>e.id);
  const twins=list.length===2&&gain>0&&doors.every(h=>single[h]===0);
  cases.push({doors,gain,twins,q:flow(),head:n.p[A]-n.p[B]});
  for(let e of list){e.open=false;e.d=0;e.q=0}
  return gain;
 }
 for(let e of walls)single[e.id]=read([e]);
 for(const a of n.adj){
  const t=a.filter(e=>!e.open);
  for(let j=0;j<t.length;j++)for(let k=j+1;k<t.length;k++)read([t[j],t[k]])
 }
 return {W,H,seed,lift,id,original,cases}
}
const demo=process.argv[2]==='pilot';
for(let [W,H,d,first,N] of demo?[[17,11,.079,10101,3]]:[[15,9,.08,11101,32],[23,13,.14,12101,32]]){
 for(let seed=first;seed<first+N;seed++)for(const lift of [0,.02]){
  const map=lab(W,H,d,generate,{seed,lift});process.stdout.write(JSON.stringify(map)+'\n')
 }
}
