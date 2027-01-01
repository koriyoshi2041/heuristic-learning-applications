// Sensor interface: one float per old tube, signed from a to b. Endpoints from old sensors only.
// Physical valve actuators accept *candidate* edge indices, even if a valve is shut.
// This function receives no newly opened tube, clock, lengths or global graph.
function watch(pipes,count,span){
 const balance=new Float64Array(count),delta=new Float64Array(pipes.length);
 let previous=Float64Array.from(pipes,e=>e.q);
 const base=new Float64Array(count);
 for(let i=0;i<pipes.length;i++){
  const {a,b}=pipes[i];base[a]+=previous[i];base[b]-=previous[i]
 }
 const known=new Set();
 return function sample(){
  balance.set(base);
  for(let i=0;i<pipes.length;i++){
   const {a,b,q}=pipes[i];balance[a]-=q;balance[b]+=q;
   delta[i]=Math.abs(q-previous[i]);previous[i]=q;
  }
  let a=-1,b=-1;
  for(let i=0;i<count;i++){
   if(Math.abs(balance[i])<1e-9)continue;
   if(a<0)a=i;else if(b<0)b=i;else return null
  }
  if(a<0||b<0||(b-a!==1&&b-a!==span)||Math.abs(balance[a]+balance[b])>1e-8)return null;
  let key=a*count+b;
  if(known.has(key))return null;
  known.add(key);
  const peak=Math.max(Math.abs(balance[a]),...delta);
  const affected=pipes.filter((_,i)=>delta[i]>Math.max(peak*.02,1e-9)).map(e=>e.id);
  return {a,b,affected,peak,flux:balance[a]}
 }
}
function sensed(net){
 // Copy immutable coordinates, then expose signed current via getters only.
 return watch(net.live.map(e=>({a:e.a,b:e.b,id:e.id,get q(){return e.q}})),N,W)
}
function address(a,b){
 // The environment numbers all possible grid crossings in row-major order, horizontal first.
 let i=2*a-Math.floor(a/W);if(a>=N-W)i-=a-(N-W);
 if(b-a===W&&a%W!==W-1)i++;
 return i
}
function adapt(net,k=1,rate=.26){
 for(let e of net.live){
  const target=k===1?Math.abs(e.q):e.d*Math.pow(Math.abs(e.q)/e.d,k);
  e.d=Math.max(MIN,(1-rate)*e.d+rate*target);
 }
 net.solve()
}
