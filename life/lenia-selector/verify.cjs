"use strict";
const fs=require('fs');
const {Circuit,instructions,active,carry,parity}=eval(fs.readFileSync('hardware.js','utf-8')+'; ({Circuit,instructions,active,carry,parity})');
const data=JSON.parse(fs.readFileSync('recipe.json')),d=new Circuit(data);
const tri=n=>[(n>>2)&1,(n>>1)&1,n&1];
const results=[],seen=new Map(),start=Date.now();
for(let n=0;n<8;n++){
 d.load(tri(n));
 while(d.clock<302)d.step();
 const q=d.read();if(q[0].bit*2+q[1].bit!==tri(n).reduce((x,y)=>x+y,0))throw Error('sum');
 results.push([tri(n),q]);console.log(n,q[0].mass.toFixed(5),q[1].mass.toFixed(5))
}
let compare=0,err=0;
const ref=new Map(JSON.parse(fs.readFileSync('selector.json')).map(q=>[q.key,q.powers[62]]));
for(let code=0;code<256;code++)for(let n=0;n<8;n++){
 const key=active(instructions(code),...tri(n)).join('');
 if(!seen.has(key)){
   d.load(tri(n),[code]);while(d.clock<302)d.step();
   const q=d.read()[0];err=Math.max(err,Math.abs(q.mass-ref.get(key)));seen.set(key,q)
 }
 if(seen.get(key).bit!==((code>>n)&1))throw Error('rule');
 compare++
}
console.log({compare,states:seen.size,err,time:(Date.now()-start)/1000});if(seen.size!==64||!(err<.001))throw Error('reference');
fs.writeFileSync('independent.json',JSON.stringify({results,compare,states:Object.fromEntries(seen),err},null,1));
