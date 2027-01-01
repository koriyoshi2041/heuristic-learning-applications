const {lab}=require('./lab.cjs'),fs=require('fs');
function run({first,ncases,floors}){
 const rows=[];let valid=0;
 for(let seed=first;seed<first+ncases;seed++){
  let n=new Network(seed),orig=bfs(n),old=n.live.slice(),walls=n.edges.filter(e=>!e.open),meter=cutMeter(old);
  const single=e=>{e.open=true;const l=bfs(n);e.open=false;return l};
  let solo=walls.map(single),useful=walls.filter((e,i)=>solo[i]<orig),idle=new Set(walls.filter((e,i)=>solo[i]===orig)),combos=[];
  for(let x=0;x<N;x++){
   let p=n.adj[x].filter(e=>idle.has(e));
   for(let i=0;i<p.length;i++)for(let j=i+1;j<p.length;j++){
    p[i].open=true;let length=single(p[j]);p[i].open=false;
    if(length<orig)combos.push([p[i],p[j]])
   }
  }
  const r=rng(seed*98909+739),pick=a=>a[Math.floor(r()*a.length)];
  if(combos.length)valid++;
  let cases=[];
  if(combos.length)cases.push(['twins',pick(combos)]);
  if(useful.length){
   const e=pick(useful);cases.push(['solo',[e]]);
   const rest=walls.filter(x=>x!==e).map(x=>[r(),x]).sort((a,b)=>a[0]-b[0]).slice(0,3).map(x=>x[1]);
   cases.push(['four',[e,...rest]]);
  }
  const pre=120+Math.floor(81*rng(seed*41701)());
  for(let i=0;i<pre;i++)n.step();
  const baseD=n.edges.map(e=>e.d),budget=old.reduce((a,e)=>a+e.d,0);
  for(const floor of floors){
   let sum=old.reduce((a,e)=>a+Math.max(e.d=baseD[e.id],floor),0);
   for(const e of old)e.d=floor>1?budget/old.length:Math.max(floor,e.d)*budget/sum;
   if(Math.abs(old.reduce((s,e)=>s+e.d,0)-budget)>1e-7)throw Error('budget');
   n.solve();
   const head=n.p[A]-n.p[B],before=n.path.length,q0=old.map(e=>e.q),d0=old.map(e=>e.d);
   const r0=rng(seed*811+1501),zz0=old.map(()=>r0()*2-1),zz1=old.map(()=>r0()*2-1);
   for(const [kind,holes] of cases){
    for(let j=0;j<old.length;j++)old[j].d=d0[j];
    for(const h of holes){h.open=true;h.d=.11}n.prepare();
    const q1=old.map(e=>e.q),state=n.live.map(e=>[e,e.d,e.q]),opt=bfs(n),s1=n.path.length;
    let id=holes.map(e=>e.id),active=holes.filter(e=>Math.abs(e.q)>1e-8).length,minFlow=Math.min(...holes.map(e=>Math.abs(e.q)));
    for(const eps of [0,.0001,.001]){
     let a=q0.map((v,j)=>v+eps*zz0[j]),b=q1.map((v,j)=>v+eps*zz1[j]);
     if(meter(a,eps).fired)throw Error('false alarm');
     const signal=meter(b,eps),{pairs,adj,cert,fired,ports}=signal;
     if(cert.some(i=>!id.includes(i)))throw Error('constraint failed');
     const hits=arr=>arr.filter(i=>id.includes(i)).length,delta=b.map((v,j)=>Math.abs(v-a[j])),gate=Math.max(...delta)*.02;
     const {local:touched,patch}=valves(old,a,b,signal,eps);
     for(const policy of ['keep','all','local','cert','true','patch','informed','match','wide']){
      let choose=policy==='informed'?n.live.map(e=>e.id):!fired||policy==='keep'?[]:policy==='wide'?[...touched,...id]:policy==='match'?(pairs.length?[...touched,...pairs]:[]):policy==='patch'?patch:policy==='all'?n.live.map(e=>e.id):policy==='true'?[...touched,...id]:policy==='cert'?[...touched,...cert]:touched;
      let selected=new Set(choose),steps=[s1];
      for(const [e,d,q]of state){e.d=d;e.q=q}
      if(policy==="informed")steps=[];if(choose.length){for(const e of n.live)if(selected.has(e.id))e.d=1;n.solve();steps.push(n.path.length)}
      while(steps.length<12){adapt(n,1.8,1);steps.push(n.path.length)}
      if(steps.some(v=>v<opt))throw Error('route');
      rows.push([W,H,seed,kind,id.join('|'),floor,eps,orig,before,opt,active,minFlow,+fired,hits(pairs),pairs.length,hits(adj),adj.length,hits(cert),cert.length,policy,(policy==="wide"&&fired)?(n.edges.length-old.length+touched.length):choose.length,n.live.length,steps[0],steps[1],steps[3],steps[11],steps.reduce((s,x)=>s+x-opt,0),head,hits(ports),ports.length,n.live.filter(e=>selected.has(e.id)).length,budget])
     }
    }
    for(const h of holes){h.open=false;h.d=0;h.q=0}
    n.live=old
   }
  }
 }
 console.log('maps with complementary shortcuts',valid,'/',ncases);return rows
}
const pilot=process.argv[2]!=='held',label=pilot?'pilot':'held',out=[['width','height','seed','kind','walls','floor','eps','orig','before','opt','active','minFlow','alarm','matched','matchedN','near','nearN','certified','certN','policy','edits','total','s1','s2','s4','s12','excess','head','portsHit','portsN','actual','budget']];
for(let [w,h,d,first,ncases]of pilot?[[17,11,.079,7101,30]]:[[19,13,.079,8101,100],[27,15,.14,9101,100]]){
 let rows=lab(w,h,d,run,{first,ncases,floors:pilot?[0,.002,.005,.01,.02]:[0,.01,.02,2]});
 console.log(w,h,rows.length);for(const row of rows)out.push(row);
 fs.writeFileSync(label+'.csv',out.map(x=>x.join(',')).join('\n')+'\n')
}
