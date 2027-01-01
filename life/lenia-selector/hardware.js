// Two independent Lenia readers. TV is an eight-bit truth table, with 000 in the low bit.
// A four-position multiplexer uses two transverse tracks per arm. No answer enters the update.
const order=[0,1,2,3,4,5,6,7];
const carry=232,parity=150;
function instructions(tv){
 let code='';
 for(let i=0;i<4;i++){
   const data=((tv>>i)&1)+2*((tv>>(i+4))&1);
   code+='0aA1'[data]+(i<2?'B':'b')+(i%2===0?'C':'c');
 }
 return code;
}
function active(code,A,B,C){
 const rail={0:0,1:1,A,B,C,a:1-A,b:1-B,c:1-C};
 return Array.from(code,pin=>rail[pin]);
}
class Circuit{
 constructor(recipe){
  this.cfg=recipe; this.k=new Float64Array(recipe.kernel);
  this.a=new Float64Array(1024*512);this.u=new Float64Array(this.a.length);
  this.live=new Int32Array(this.a.length);this.lo=new Int32Array(512);this.hi=new Int32Array(512);
 }
 load(inputs,functions=[carry,parity],displacements={}){
  this.a.fill(0);this.u.fill(0);this.clock=1;this.count=0;
  this.ports=functions.length===1?[[512,256]]:this.cfg.ports;
  this.codes=functions.map(instructions);this.masks=this.codes.map(c=>active(c,...inputs));
  for(let j=0;j<this.ports.length;j++){
   const [cx,cy]=this.ports[j];
   for(let i=0;i<12;i++)if(this.masks[j][i]){
    let [dx,dy]=displacements[12*j+i]||[0,0];
    for(let [x,y,f] of this.cfg.seeds[i]){
     let index=(cy+y+dy)*1024+cx+x+dx;
     if(this.a[index])throw Error('overlapping sources');
     this.a[index]=f;
    }
   }
  }
  for(let i=0;i<this.a.length;i++)if(this.a[i])this.live[this.count++]=i;
 }
 step(){
  const {k,a,u,live,lo,hi}=this;
  lo.fill(1024);hi.fill(-1);
  for(let j=0;j<this.count;j++){
   const i=live[j],m=a[i],x=i&1023,y=i>>10;
   if(x<13||x>1010||y<13||y>498)throw Error('outside test region');
   for(let t=y-12,h=0;t<=y+12;t++,h+=25){
    if(x-12<lo[t])lo[t]=x-12;if(x+12>hi[t])hi[t]=x+12;
    const ii=(t<<10)+x-12;for(let q=0;q<25;q++)u[ii+q]+=k[h+q]*m;
   }
  }
  let next=0;
  for(let y=0;y<512;y++)for(let i=(y<<10)+lo[y],end=(y<<10)+hi[y];i<=end;i++){
   const p=u[i];u[i]=0;
   if(a[i]===0&&p<.107)continue;
   const x=p-.15;let g=Math.max(0,1-x*x/(9*.014*.014));g*=g;
   const v=Math.min(1,Math.max(0,a[i]+.1*(2*g*g-1)));
   a[i]=v;if(v>0)live[next++]=i;
  }
  this.clock++;this.count=next;
 }
 read(){
  return this.ports.map(([x,y])=>{
   let mass=0;for(let j=0;j<this.count;j++){
    const p=this.live[j];if(((p&1023)-x)**2+((p>>10)-y)**2<=400)mass+=this.a[p]
   }
   return {mass,bit:+(mass>=this.cfg.mass*.6)};
  })
 }
}
