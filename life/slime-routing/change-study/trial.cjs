const {lab}=require('./common.cjs'),fs=require('fs'),path=require('path');
function trial({first,end,policies,unknowns}){
 const rows=[];
 for(let seed=first;seed<end;seed++){
  let n=new Network(seed),detector=sensed(n),detector2=sensed(n);
  for(let e of n.edges)if(address(e.a,e.b)!==e.id)throw Error('Grid address error');
  const pre=120+Math.floor(81*rng(seed*41701)());
  let falseAlarms=0;
  for(let j=0;j<pre;j++){n.step();const d1=detector(),d2=detector2();if(d1||d2)falseAlarms++}
  const basis=n.edges.map(e=>e.d),preQ=n.edges.map(e=>e.q),before=bfs(n),initial=n.path.length;
  // Only the environment selects the opening. Its answer is withheld from every policy.
  let walls=n.edges.filter(e=>!e.open);
  const pick=(arr,z)=>arr[Math.floor(rng(seed*z+381)()*arr.length)];
  const novel=pick(walls,5341);
  const useful=walls.filter(e=>{e.open=true;const found=bfs(n)<before;e.open=false;return found});
  if(!useful.length){console.log('no shortcut',seed);continue}
  for(let kind of unknowns){
   let wall=kind==='shortcut'?pick(useful,538831):novel;
   if(kind==='random'&&wall.open)throw Error('stale map');
   const sensor=kind==="shortcut"?detector:detector2;
   n.change(wall,true);
   const estimate=sensor(),postQ=n.edges.map(e=>e.q);
   if(estimate&&address(estimate.a,estimate.b)!==wall.id)throw Error('bad inference');
   let detected=+Boolean(estimate);
   const selected=new Set(estimate?[...estimate.affected,address(estimate.a,estimate.b)]:[]);
   const best=bfs(n),dStart=n.edges.map(e=>e.d);
   const alter=Math.max(...postQ.map((q,i)=>Math.abs(preQ[i]-q)));
   const truth=new Set(n.live.filter(e=>Math.abs(preQ[e.id]-e.q)>Math.max(1e-9,alter*.02)).map(e=>e.id));
   const equal=+(truth.size===selected.size&&[...truth].every(i=>selected.has(i)));
   let rnd=rng(seed*87);
   const rand=new Set(n.live.map(e=>[rnd(),e.id]).sort((x,y)=>x[0]-y[0]).slice(0,selected.size).map(s=>s[1]));
   for(let method of policies){
     let [mode,power,rate]=method.split('_');power=+power||1;rate=+rate||.26;
     let blind=['probe','even','random','dormant','wide'].includes(mode)&&detected,gate=mode==='oracle'?truth:mode==='random'?rand:selected;
     let count=0;
     for(let e of n.live){
      e.d=dStart[e.id];
      if(mode==='full'||(mode==='oracle'||mode==='probe'||mode==='random')&&gate.has(e.id))e.d=e.d0;
      if(mode==='white'||mode==='wide'&&detected||mode==='even'&&gate.has(e.id))e.d=1;
      if(mode==='dormant'&&gate.has(e.id)&&e.d<.11)e.d=.74;
      if(e.d!==dStart[e.id])count++;
     }
     // A direct restart with external notification gets all twelve pressure calls.
     // Measured resets use one for the observation and one to solve after adjustment.
     let steps=[];
     if(blind||mode==='oracle'){
       for(let e of n.live)e.q=postQ[e.id];
       let i=A,c=0;
       while(i!==B&&c<N){let out=0,f=null;for(let e of n.adj[i])if(e.open){let q=e.a===i?e.q:-e.q;if(q>out){out=q;f=e}}if(!f)break;i=f.a+f.b-i;c++}
       if(i!==B)throw Error('bad path');steps.push(c)
     }
     n.solve();steps.push(n.path.length);
     while(steps.length<12){adapt(n,power,rate);steps.push(n.path.length)}
     if(steps.some(x=>x<best)||!n.live.every(e=>Number.isFinite(e.d)&&Number.isFinite(e.q)))throw Error('invalid route');
     rows.push([W,H,seed,pre,falseAlarms,kind,wall.id,before,initial,best,detected,equal,method,count,n.live.length,
      ...steps,Math.min(...steps),steps.reduce((a,b)=>a+b-best,0)])
   }
   for(let e of n.edges)e.d=basis[e.id];n.change(wall,false)
  }
 }
 return rows;
}
const tests={
 held:{sizes:[[17,11,.079,5101,5201],[31,17,.14,6101,6201]],policies:['keep','full','oracle','probe','keep_1.8_1','white_1.8_1','wide_1.8_1','even_1.8_1','random_1.8_1']},
 
 pilot:{sizes:[[23,13,.079,4101,4141]],policies:['keep','full','oracle','probe','even','dormant','keep_1_1','white_1_1','full_1_1','even_1_1','probe_1_1','even_1.5_1','probe_1.5_1','white_1.5_1','full_1.5_1','even_1.8_1','white_1.8_1']},
};
const label=process.argv[2]||'pilot',config=tests[label];
const lines=[['width','height','seed','changeAt','falseAlarms','kind','edge','before','oldRoute','bfs','detected','gateEqual','method','touched','live',...Array.from({length:12},(_,i)=>'s'+(i+1)),'minRoute','sumExcess']];
for(const [w,h,z,first,end]of config.sizes){
 let r=lab(w,h,z,trial,{first,end,policies:config.policies,unknowns:['shortcut','random']});
 lines.push(...r);
 fs.writeFileSync(path.join(__dirname,label+'.csv'),lines.map(r=>r.join(',')).join('\n')+'\n');
 console.log(w,h,r.length)
}
