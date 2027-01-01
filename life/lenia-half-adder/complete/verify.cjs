const fs=require('fs'),Dish=eval(fs.readFileSync('../live.js','utf-8')+'; Dish');
const rec=JSON.parse(fs.readFileSync('calibrated.json')), read=p=>fs.readFileSync(p+'.jsonl','utf-8').trim().split('\n').map(JSON.parse);
const baseline=JSON.parse(fs.readFileSync('../output/twin.json'));
const choose=(rows,ab)=>rows.filter(r=>r.initial.slice(0,2).map(x=>+(x>=0)).join('')===ab).sort((x,y)=>Math.abs(x.powers[20]-42.7048)-Math.abs(y.powers[20]-42.7048))[0];
function measure(src,inputs,offset){
 const copy=structuredClone(src),delta=[[0,0],[1,0],[-1,0],[0,1],[0,-1]];
 'ABCDXYUV'.split('').forEach((s,j)=>{if(offset[j]>=0){const [dx,dy]=delta[offset[j]];copy.seeds[s]=src.seeds[s].map(([x,y,v])=>[x+dx,y+dy,v])}});
 let d=new Dish(copy);d.init(...inputs.split('').map(Number));while(d.t<390)d.tick();
 const vals=d.read();d.tick();return [...vals,...d.read()];
}
let results=[];
for(let ab of ['00','01','10','11']){
 const a=choose(read('redesign'),ab),b=choose(read('twin'),ab);
 const shift=[...a.initial,...b.initial],raw=measure(rec,ab,shift),target=[a.powers[20],b.powers[20],a.powers[21],b.powers[21]];
 const diff=Math.max(...target.map((v,i)=>Math.abs(raw[i].mass-v)));console.log(ab,diff);
 if(diff>.0001)throw Error('mass mismatch');
 results.push({ab,shift,raw,target})
}
for(let r of read('../output/simul_holdout').filter(d=>[112,304].includes(d.i))){
 let old=measure(baseline,'11',r.shift),fresh=measure(rec,'11',r.shift);console.log(r.i,old.map(d=>d.value),fresh.map(d=>d.value));
 if(old[0].value||!(fresh[0].value&&!fresh[1].value))throw Error('holdout');results.push({id:r.i,old,fresh})
}
fs.writeFileSync('single-field.json',JSON.stringify(results,null,1))
