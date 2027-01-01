// Four independent fields. All have the same detector and the same two samples of Orbium.
class Pair extends Circuit{
 prepare(offset,a,b){
  this.a.fill(0);this.u.fill(0);this.count=0;this.clock=1;this.ports=[[512,256]];
  for(let [slot,dx,dy] of [[0,0,a],[2,offset.dx+b,offset.dy]]){
   for(const [x,y,v] of this.cfg.seeds[slot]){
    let i=(256+y+dy)*1024+512+x+dx;
    if(this.a[i]!==0)throw Error('Overlap');
    this.a[i]=v
   }
  }
  for(let i=0;i<this.a.length;i++)if(this.a[i]>0)this.live[this.count++]=i
 }
}
