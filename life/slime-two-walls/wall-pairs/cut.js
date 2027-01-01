// All sources and old pipes are known. Location, number and timing of openings are withheld.
// For a bridge in the graph of possible new tubes, summing over one bank gives its flow.
function cutMeter(old){
 const adjacency=Array.from({length:N},()=>[]),known=new Set(old.map(e=>e.id)),candidates=[];
 for(let a=0;a<N;a++)for(let h of [1,W])if(a+h<N&&(h!==1||a%W!==W-1)){
  const b=a+h,id=address(a,b);
  if(known.has(id))continue;
  const wall={a,b,id};candidates.push(wall);adjacency[a].push(wall);adjacency[b].push(wall)
 }
 const entered=new Int32Array(N),low=new Int32Array(N),end=new Int32Array(N),order=[],components=[],bridges=[];
 function visit(x,par,comp){
   entered[x]=low[x]=order.push(x);
   for(const w of adjacency[x]){
    const y=w.a+w.b-x;if(y===par)continue;
    if(!entered[y]){
     visit(y,x,comp);low[x]=Math.min(low[x],low[y]);
     if(low[y]>entered[x])bridges.push({w,start:entered[y]-1,end:end[y],comp})
    }else low[x]=Math.min(low[x],entered[y])
   }
   end[x]=order.length
 }
 for(let x=0;x<N;x++)if(!entered[x]){let c={start:order.length};visit(x,-1,c);c.end=order.length;components.push(c)}
 const cross=(i,j,l,h)=>{
  const ids=new Set([...order.slice(i,j),...order.slice(l,h)]);
  let k=0;for(const e of old)if(ids.has(e.a)!==ids.has(e.b))k++;
  return k
 };
 // Compute outward meter counts only once. The complementary bank may have fewer meters.
 for(const b of bridges){b.left=cross(b.start,b.end,0,0);b.right=cross(b.comp.start,b.start,b.end,b.comp.end)}
 const degree=new Int16Array(N);
 for(const e of old){degree[e.a]++;degree[e.b]++}
 return function sample(measurement,eps){
  const d=new Float64Array(N),s=new Float64Array(N+1),alarm=new Uint8Array(N);
  d[A]=1;d[B]=-1;
  for(let i=0;i<old.length;i++){const {a,b}=old[i];d[a]-=measurement[i];d[b]+=measurement[i]}
  let fired=false;
  for(let i=0;i<N;i++){s[i+1]=s[i]+d[order[i]];if(Math.abs(d[i])>degree[i]*eps+1e-8){fired=true;alarm[i]=1}}
  let pairs=[],loc=[],cert=[],adj=[];
  for(const w of candidates)if(alarm[w.a]&&alarm[w.b]&&d[w.a]*d[w.b]<0) {
   adj.push(w.id);
   if(Math.abs(d[w.a]+d[w.b])<=(degree[w.a]+degree[w.b])*eps+1e-8)pairs.push(w.id)
  }
  for(const b of bridges){
   let q=s[b.end]-s[b.start],r=s[b.comp.end]-s[b.comp.start]-q;
   if(Math.abs(q)>b.left*eps+1e-8||Math.abs(r)>b.right*eps+1e-8)cert.push(b.w.id)
  }
  const ports=candidates.filter(w=>alarm[w.a]||alarm[w.b]).map(w=>w.id);
  return {fired:fired||cert.length>0,pairs,adj,cert,d,degree,ports}
 }
}
function valves(old,edgesBefore,edgesAfter,signal,eps){
 const diff=edgesAfter.map((v,j)=>Math.abs(v-edgesBefore[j])),gate=Math.max(2*eps+1e-9,Math.max(...diff)*.02);
 const local=old.filter((e,j)=>diff[j]>gate).map(e=>e.id);
 return {local,patch:signal.fired?[...local,...signal.ports]:[]}
}
