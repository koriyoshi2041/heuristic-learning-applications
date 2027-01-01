// This file takes one static set of six Orbium seeds, a normalized kernel and two readout circles.
// No data from the input switches enter the clock or measurement.
class Dish {
 constructor(recipe) {
  this.n=1024; this.m=512; this.recipe=recipe;
  this.a=new Float64Array(this.n*this.m); this.u=new Float64Array(this.a.length);
  this.k=new Float64Array(recipe.kernel);
  this.t=1; this.ids=new Int32Array(this.a.length);
 }
 init(A,B){
  this.a.fill(0); this.u.fill(0); this.t=1; this.count=0;
  for(let letter of 'CD'+(A?(this.recipe.seeds.U?'AXU':'AX'):'')+(B?(this.recipe.seeds.V?'BYV':'BY'):'')){
   for(let [x,y,f] of this.recipe.seeds[letter])this.a[this.n*y+x]+=f;
  }
  for(let i=0;i<this.a.length;i++)if(this.a[i])this.ids[this.count++]=i;
 }
 erase(cx,cy,r){
  let kept=0;for(let j=0;j<this.count;j++){
   const i=this.ids[j], x=i%1024,y=i>>10;
   if((cx-x)**2+(cy-y)**2<=r*r)this.a[i]=0;
   else this.ids[kept++]=i;
  } this.count=kept;
 }
 tick(){
  const {a,u,k,ids}=this;
  for(let l=0;l<this.count;l++){
   const i=ids[l],f=a[i];
   if((i&1023)<13||(i&1023)>1010||i<13312||i>=510976){
    // Interactive edits can send a remnant off the normal paths. Wrap periodically.
    for(let dy=-12;dy<=12;dy++)for(let dx=-12;dx<=12;dx++){
     const j=(((i>>10)+dy)&511)*1024+(((i&1023)+dx)&1023);
     u[j]+=f*k[(dy+12)*25+dx+12];
    }
    continue;
   }
   for(let top=i-12300,r=0;r<625;r+=25,top+=1024){
    for(let x=0;x<25;x++)u[top+x]+=f*k[r+x];
   }
  }
  let cnt=0;
  for(let i=0;i<a.length;i++){
   if(u[i]===0&&a[i]===0)continue;
   const d=u[i]-.15;u[i]=0;
   let g=Math.max(0,1-d*d/(9*.014*.014));g*=g;
   const val=Math.min(1,Math.max(0,a[i]+.1*(2*g*g-1)));
   a[i]=val;if(val>0)ids[cnt++]=i;
  }
  this.count=cnt;this.t++;
 }
 read(){
  return this.recipe.ports.map(([cx,cy])=>{
   let mass=0;
   for(let l=0;l<this.count;l++){
    const i=this.ids[l],x=i&1023,y=i>>10;
    if((x-cx)**2+(y-cy)**2<=400)mass+=this.a[i];
   }
   return {mass,value:+(mass>=.6*this.recipe.mass)};
  })
 }
}
