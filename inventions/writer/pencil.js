/* Inverse design for a two-roller plotter. Clockwise drive, counterclockwise material indexing.
 * Coordinates in the drawing plane are Cartesian mm. Each input stroke is a polyline.
 * Compare against machine.py with check_pencil.py. */
'use strict';
const Pencil=(()=>{
const N=1440, S=8, M=N*S, tau=Math.PI*2, d=tau/N, R=4, H=90;
const gap=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1]);
const dry=lines=>lines.reduce((u,p,i)=>u+gap(p.at(-1),lines[(i+1)%lines.length][0]),0);
// The order of strokes is fixed. Dynamic programming picks either end as start of each stroke.
function route(lines) {
 let best=lines,score=dry(lines);
 for(let f=0;f<2;f++){
  let last=[{sum:0,flags:[f],tail:lines[0].at(f?0:-1)}];
  const first=lines[0].at(f?-1:0);
  for(let i=1;i<lines.length;i++){
   let p=lines[i];
   last=[0,1].map(a=>last.map(z=>({sum:z.sum+gap(z.tail,p.at(a?-1:0)),flags:[...z.flags,a],tail:p.at(a?0:-1)})).sort((x,y)=>x.sum-y.sum)[0]);
  }
  for(let z of last)if(z.sum+gap(z.tail,first)<score-1e-9){
    best=lines.map((p,i)=>z.flags[i]?[...p].reverse():p);score=dry(best);
  }
 }
 return best;
}
function gaussian(arr,sd) {
 const k=Math.min(Math.round(4*sd),M/2),w=new Float64Array(2*k+1);let z=0;
 for(let i=-k;i<=k;i++)z+=w[k+i]=Math.exp(-.5*i*i/sd**2);
 const out=new Float64Array(M);
 for(let j=0;j<M;j++)if(arr[j]!==0)for(let i=-k;i<=k;i++)out[(j+i+M)%M]+=arr[j]*w[i+k]/z;
 return out;
}
function makeClock(lines,slow){
 const parts=[];let L=0;
 function add(a,b,ink){
  const r=gap(a,b);if(r<1e-8)return;
  parts.push({a,ink,u:(b[0]-a[0])/r,v:(b[1]-a[1])/r,start:L,end:L+r});L+=r;
 }
 lines.forEach((p,j)=>{for(let i=1;i<p.length;i++)add(p[i-1],p[i],1);add(p.at(-1),lines[(j+1)%lines.length][0],0)});
 if(L<1e-5)throw Error('再画长一点就可以计算。');
 const ds=L/M,w=new Float64Array(M+1);
 if(slow){
  let a=new Float64Array(M);
  parts.forEach(({u,v,start},i)=>{let q=parts.at(i-1);a[Math.round(start/ds)%M]+=Math.max(0,Math.hypot(u-q.u,v-q.v)-.075)});
  let g=gaussian(a,.85/ds);
  for(let i=0;i<M;i++)w[i+1]=w[i]+1+Math.min(2,2.4*g[i]/ds);
 }
 let pos=0,j=0;
 const x=new Float64Array(M),y=new Float64Array(M),down=new Uint8Array(N);
 for(let i=0;i<M;i++){
  let s=i*ds;
  if(slow){let t=i*w[M]/M;while(w[pos+1]<=t)pos++;s=(pos+(t-w[pos])/(w[pos+1]-w[pos]))*ds}
  while(j<parts.length-1&&s>=parts[j].end)j++;
  const {a,u,v,start,ink}=parts[j];
  x[i]=a[0]+u*(s-start);y[i]=a[1]+v*(s-start);
  if(i%S===0)down[i/S]=ink;
 }
 return {x,y,down,L};
}
function profile(y,correct,filter){
 const p=filter?gaussian(y,1.9*S):y;
 const a=new Float64Array(N);
 let k=correct?Math.ceil(Math.asin(R/(H+Math.min(...p)))*M/tau):0;
 for(let j=-k;j<=k;j++){
  let c=Math.cos(j*tau/M),s=Math.sin(j*tau/M);
  for(let i=0;i<N;i++){
   let pitch=H+p[(i*S+j+M)%M],q=R*R-(pitch*s)**2;
   if(q>=0){let t=pitch*c-Math.sqrt(q);if(!a[i]||t<a[i])a[i]=t}
  }
 }
 return a.map(t=>Math.round(t*1e5)/1e5)
}
function roller(a,sub=1,offset=0) {
 const k=Math.ceil(Math.asin(R/(Math.min(...a)*Math.cos(d/2)))/d)+2;
 let v=new Float64Array(N*sub);
 for(let i=0;i<sub;i++){
  let frac=i/sub+offset;
  for(let j=-k;j<=k;j++){
   const h=(j-frac)*d,C=Math.cos(h),B=Math.sin(h),C1=Math.cos(h+d),B1=Math.sin(h+d);
   for(let t=0;t<N;t++){
    let m=(t+j+N)%N,x=a[m]*C,y=a[m]*B,dx=a[(m+1)%N]*C1-x,dy=a[(m+1)%N]*B1-y;
    let high=v[t*sub+i];
    if(Math.abs(y)<=R)high=Math.max(high,x+Math.sqrt(R*R-y*y));
    if(dy>0){
     let len=Math.sqrt(dx*dx+dy*dy),u=(R*dx/len-y)/dy;
     if(u>=0&&u<=1)high=Math.max(high,x+u*dx+R*dy/len);
    }
    v[t*sub+i]=high;
   }
  }
 }
 return v.map(v=>v-H)
}
function solve(lines,correct=true,shorten=true,slow=correct,filter=correct) {
 const pp=shorten?route(lines):lines, {x,y,down,L}=makeClock(pp,slow);
 const rx=profile(x,correct,filter),ry=profile(y,correct,filter),X=roller(rx),Y=roller(ry);
 let peak=0,sum=0,count=0,angle=0;
 const err=Array.from(down,(b,j)=>{
  for(let p of [X,Y])angle=Math.max(angle,Math.atan2(Math.abs(p[(j+1)%N]-p[(j+N-1)%N]),2*d*(H+p[j]))*360/tau);
  const e=Math.hypot(x[j*S]-X[j],y[j*S]-Y[j]);
  if(b){peak=Math.max(peak,e);sum+=e*e;count++}
  return e
 });
 if(!count)throw Error('这次的落笔段太短，请再多画一笔。');
 return {x,y,rx,ry,X,Y,L,peak,err,down,rms:Math.sqrt(sum/count),angle,old:dry(lines),dry:dry(pp),lines:pp};
}
function plan(z){
 let svg='<svg xmlns="http://www.w3.org/2000/svg" width="470mm" height="260mm" viewBox="0 0 470 260"><g font-family="Arial" font-size="4" fill="#122c3c"><text x="10" y="15" font-size="6">XY  /  Cam profiles at 1:1   ·   4 mm roller radius   ·   90 mm nominal centre distance</text>';
 for(let [x,r,u] of [[117,z.rx,'X'],[350,z.ry,'Y']]){
  svg+='<g transform="translate('+x+',132)"><polygon fill="none" stroke="#155f8c" stroke-width=".10" points="'+Array.from(r,(v,i)=>(v*Math.cos(-d*i)).toFixed(5)+','+(v*Math.sin(-d*i)).toFixed(5)).join(' ')+'"/><circle r="3" fill="none" stroke="#122c3c" stroke-width=".12"/><path d="M0 0h27" stroke="#bc4c1f" stroke-width=".15"/><text x="3" y="8">'+u+'   0°</text></g>';
 }
 return svg+'<text x="10" y="252">Clockwise rotation. Followers on right. Registration holes only. Pen lift angles in CSV.</text><path d="M400 245v4h50v-4" fill="none" stroke="#122c3c" stroke-width=".2"/><text x="419" y="246">50 mm</text></g></svg>'
}
function table(z){
 return 'degree,down,rX_mm,rY_mm,targetX_mm,targetY_mm,rollerX_mm,rollerY_mm,error_mm\n'+Array.from(z.down,(v,i)=>[i*360/N,v,z.rx[i],z.ry[i],z.x[S*i],z.y[S*i],z.X[i],z.Y[i],z.err[i]].join(',')).join('\n')
}
return {solve,roller,plan,table,N,S,route};
})();
if(typeof module!=='undefined')module.exports=Pencil;
