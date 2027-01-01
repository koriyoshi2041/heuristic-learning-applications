'use strict';
const fs=require('node:fs');
const {Pair}=eval(fs.readFileSync('hardware.js','utf8')+fs.readFileSync('duet.js','utf8')+';({Pair})');
const recipe=JSON.parse(fs.readFileSync('recipe.json')),cfg=JSON.parse(fs.readFileSync('two.json'));
const d=new Pair(recipe),out=[];let err=0;
for(let f=0;f<16;f++){
 for(let i=0;i<4;i++){
  d.prepare(cfg[f],i>>1,i%2);
  const row=[];
  while(d.clock<318){
   d.step();
   if(d.clock>=287){
    const {mass,bit}=d.read()[0];
    if(d.clock===302)err=Math.max(err,Math.abs(mass-cfg[f].mass[i]));
    if(bit!==((f>>i)&1))throw Error('mismatch at '+[f,i,d.clock,mass]);
    row.push(mass)
   }
  }
  out.push({f,i,row});
 }
 console.log(f,out.slice(-4).map(o=>o.row[15].toFixed(3)).join(' '));
}
fs.writeFileSync('two-browser.json',JSON.stringify({err,out}));console.log(out.length,err)
